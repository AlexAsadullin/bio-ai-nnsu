<template>
  <div class="ai-widget glass-card">
    <div class="ai-header">
      <div>
        <div class="ai-title-row">
          <h3>ИИ-Ассистент</h3>
          <span :class="status.configured ? 'bio-badge' : 'bio-badge-neutral'">
            {{ status.configured ? 'Онлайн' : 'Локальный RAG' }}
          </span>
        </div>
        <p class="ai-sub">
          Определяем дисциплину → отбираем релевантные параграфы учебников ННГУ (до {{ status.context_chars_limit }} симв.) → формируем точный ответ.
        </p>
      </div>

      <div class="ai-controls">
        <div class="mode-toggle" role="group" aria-label="Режим ответа">
          <button
            type="button"
            class="mode-btn"
            :class="{ active: mode === 'fast' }"
            @click="mode = 'fast'"
          >
            Fast
          </button>
          <button
            type="button"
            class="mode-btn"
            :class="{ active: mode === 'thinking' }"
            @click="mode = 'thinking'"
          >
            Thinking
          </button>
        </div>

        <select v-if="!lockedDiscipline" v-model="selectedDiscipline" class="discipline-select">
          <option value="">Автоопределение дисциплины</option>
          <option v-for="d in disciplines" :key="d.slug" :value="d.slug">{{ d.title }}</option>
        </select>
      </div>
    </div>

    <div class="quick-prompts">
      <button
        v-for="sample in sampleQuestions"
        :key="sample"
        type="button"
        class="prompt-chip"
        @click="useSample(sample)"
      >
        {{ sample }}
      </button>
    </div>

    <div class="messages-box" ref="messagesBox">
      <div v-if="!messages.length" class="empty-chat">
        <p>Задайте любой экзаменационный вопрос по 5 дисциплинам 1 курса ИББМ ННГУ.</p>
        <span>Ассистент сам найдёт нужные параграфы учебника, чтобы уложиться в контекст бесплатного API GigaChat.</span>
      </div>

      <div v-for="(msg, i) in messages" :key="i" :class="['msg-row', msg.role]">
        <div class="msg-bubble">
          <div v-if="msg.role === 'assistant'" class="msg-meta-row">
            <span class="bio-badge-neutral">
              {{ msg.mode === 'thinking' ? 'Thinking' : 'Fast' }}
            </span>
            <span v-if="msg.detected_discipline_title" class="bio-badge">
              {{ msg.detected_discipline_title }}
            </span>
            <span class="bio-badge-neutral">
              Контекст: {{ msg.context_chars_used }} / {{ msg.context_chars_limit }} симв.
            </span>
          </div>

          <div
            v-if="msg.role === 'assistant'"
            class="msg-text md-content"
            v-html="renderMarkdown(msg.text)"
          ></div>
          <div v-else class="msg-text">{{ msg.text }}</div>

          <div v-if="msg.notice" class="msg-notice">
            {{ msg.notice }}
          </div>

          <div v-if="msg.role === 'assistant' && msg.sources && msg.sources.length" class="sources-citations">
            <div class="sources-label">Источники (откроется в новой вкладке):</div>
            <a
              v-for="src in msg.sources"
              :key="src.paragraph_id"
              :href="`/library?discipline=${encodeURIComponent(src.discipline_slug)}`"
              target="_blank"
              rel="noopener noreferrer"
              class="source-cite-link"
            >
              <span>📖 <strong>{{ src.source_ref }}</strong> — {{ src.topic_title }} · {{ src.heading }}</span>
              <span>↗</span>
            </a>
          </div>
        </div>
      </div>

      <div v-if="loading" class="msg-row assistant">
        <div class="msg-bubble loading-bubble">
          Определяю дисциплину, ищу параграфы в PostgreSQL и формирую ответ...
        </div>
      </div>
    </div>

    <form class="ai-form" @submit.prevent="submitQuestion">
      <input
        v-model="inputText"
        type="text"
        placeholder="Например: Чем колленхима отличается от склеренхимы? Или: Ветви дуги аорты?"
        :disabled="loading"
      />
      <button type="submit" class="btn-solid" :disabled="loading || inputText.trim().length < 2">
        {{ loading ? 'Думаю...' : 'Спросить' }}
      </button>
    </form>
  </div>
</template>

<script setup>
import { nextTick, onMounted, ref, watch } from 'vue'
import { api } from '../api/client'
import { renderMarkdown } from '../utils/renderMarkdown'

const props = defineProps({
  disciplines: { type: Array, default: () => [] },
  lockedDiscipline: { type: String, default: '' },
  topicId: { type: Number, default: null },
  initialQuery: { type: String, default: '' },
})

const selectedDiscipline = ref(props.lockedDiscipline || '')
const mode = ref('fast')
const inputText = ref(props.initialQuery || '')
const loading = ref(false)
const messages = ref([])
const messagesBox = ref(null)
const status = ref({
  configured: false,
  modes: ['fast', 'thinking'],
  context_chars_limit: 3800,
})

const sampleQuestions = [
  'Какие ветви отходят от дуги аорты?',
  'Зачем нужны пояски Каспари в эндодерме корня?',
  'Объясни правило Клечковского и принцип Паули',
  'Жизненный цикл малярийного плазмодия',
  'Разница между Past Simple и Present Perfect в научных текстах',
]

watch(
  () => props.lockedDiscipline,
  (val) => {
    selectedDiscipline.value = val || ''
  }
)

onMounted(async () => {
  try {
    status.value = await api.getAssistantStatus()
  } catch (_) {}
  if (props.initialQuery && props.initialQuery.trim().length >= 2) {
    submitQuestion()
  }
})

function useSample(q) {
  inputText.value = q
  submitQuestion()
}

async function submitQuestion() {
  const q = inputText.value.trim()
  if (q.length < 2 || loading.value) return

  messages.value.push({ role: 'user', text: q })
  inputText.value = ''
  loading.value = true
  await scrollBottom()

  try {
    const res = await api.askAssistant({
      query: q,
      discipline_slug: selectedDiscipline.value || null,
      topic_id: props.topicId || null,
      mode: mode.value,
    })
    messages.value.push({
      role: 'assistant',
      mode: res.mode,
      text: res.answer,
      detected_discipline_title: res.detected_discipline_title,
      context_chars_used: res.context_chars_used,
      context_chars_limit: res.context_chars_limit,
      sources: res.sources,
      notice: res.notice,
    })
  } catch (err) {
    messages.value.push({
      role: 'assistant',
      text: `Ошибка при обращении к серверу: ${err.message}`,
      context_chars_used: 0,
      context_chars_limit: status.value.context_chars_limit,
      sources: [],
    })
  } finally {
    loading.value = false
    await scrollBottom()
  }
}

async function scrollBottom() {
  await nextTick()
  if (messagesBox.value) {
    messagesBox.value.scrollTop = messagesBox.value.scrollHeight
  }
}
</script>

<style scoped>
.ai-widget {
  border-radius: 38px;
  padding: 28px;
  display: flex;
  flex-direction: column;
  gap: 18px;
}

.ai-header {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 16px;
  flex-wrap: wrap;
}

.ai-title-row {
  display: flex;
  align-items: center;
  gap: 12px;
  flex-wrap: wrap;
  margin-bottom: 6px;
}

.ai-title-row h3 {
  font-size: 24px;
  font-weight: 600;
}

.ai-sub {
  font-size: 14px;
  color: var(--text-secondary);
}

.ai-controls {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 10px;
}

.mode-toggle {
  display: inline-flex;
  padding: 4px;
  border-radius: 12px;
  background: rgba(255, 255, 255, 0.06);
  border: 1.5px solid var(--border-glass);
}

.mode-btn {
  padding: 7px 16px;
  border-radius: 9px;
  border: none;
  background: transparent;
  color: var(--text-secondary);
  font-size: 13.5px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.2s ease;
}

.mode-btn:hover {
  color: #FFFFFF;
}

.mode-btn.active {
  background: rgba(85, 176, 0, 0.3);
  color: #FFFFFF;
  box-shadow: inset 0 0 0 1px rgba(137, 212, 60, 0.55);
}

.discipline-select {
  background: rgba(255, 255, 255, 0.08);
  color: #FFFFFF;
  border: 1.5px solid var(--border-glass);
  border-radius: 12px;
  padding: 10px 14px;
  font-size: 14px;
  outline: none;
}

.discipline-select option {
  background: #1B2515;
  color: #FFFFFF;
}

.quick-prompts {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.prompt-chip {
  padding: 8px 14px;
  border-radius: 999px;
  background: rgba(255, 255, 255, 0.06);
  border: 1px solid var(--border-glass-soft);
  color: var(--text-secondary);
  font-size: 13px;
  cursor: pointer;
  transition: all 0.2s ease;
}

.prompt-chip:hover {
  background: rgba(85, 176, 0, 0.18);
  border-color: rgba(137, 212, 60, 0.45);
  color: #FFFFFF;
}

.messages-box {
  min-height: 290px;
  max-height: 520px;
  overflow-y: auto;
  display: flex;
  flex-direction: column;
  gap: 14px;
  padding: 16px;
  border-radius: 24px;
  background: rgba(14, 20, 11, 0.55);
  border: 1px solid var(--border-glass-soft);
}

.empty-chat {
  margin: auto;
  text-align: center;
  max-width: 520px;
  color: var(--text-secondary);
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.empty-chat span {
  font-size: 13px;
  color: var(--text-muted);
}

.msg-row {
  display: flex;
}

.msg-row.user {
  justify-content: flex-end;
}

.msg-row.assistant {
  justify-content: flex-start;
}

.msg-bubble {
  max-width: 88%;
  padding: 16px 20px;
  border-radius: 22px;
  background: rgba(255, 255, 255, 0.06);
  border: 1px solid var(--border-glass-soft);
}

.msg-row.user .msg-bubble {
  background: rgba(85, 176, 0, 0.2);
  border-color: rgba(137, 212, 60, 0.4);
}

.msg-meta-row {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin-bottom: 10px;
}

.msg-text {
  white-space: pre-wrap;
  font-size: 15px;
  line-height: 1.6;
  color: #FFFFFF;
}

.msg-notice {
  margin-top: 12px;
  padding: 10px 14px;
  border-radius: 12px;
  background: rgba(255, 248, 78, 0.08);
  border: 1px solid rgba(255, 248, 78, 0.28);
  color: #FFF6A5;
  font-size: 13px;
}

.sources-citations {
  margin-top: 12px;
  padding-top: 10px;
  border-top: 1px solid rgba(255, 255, 255, 0.14);
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.sources-label {
  font-size: 12px;
  font-weight: 600;
  color: var(--text-muted);
}

.source-cite-link {
  display: flex;
  justify-content: space-between;
  gap: 10px;
  padding: 9px 12px;
  border-radius: 12px;
  background: rgba(85, 176, 0, 0.12);
  border: 1px solid rgba(137, 212, 60, 0.34);
  color: #DDF8BF;
  font-size: 13px;
}

.source-cite-link:hover {
  background: rgba(85, 176, 0, 0.24);
  color: #FFFFFF;
}

.loading-bubble {
  color: var(--text-secondary);
  font-style: italic;
}

.ai-form {
  display: flex;
  gap: 12px;
}

.ai-form input {
  flex: 1;
  background: rgba(255, 255, 255, 0.05);
  border: 1.5px solid var(--border-glass);
  border-radius: 12px;
  padding: 14px 18px;
  color: #FFFFFF;
  font-size: 15px;
  outline: none;
}

.ai-form input:focus {
  border-color: #FFFFFF;
}

@media (max-width: 640px) {
  .ai-form {
    flex-direction: column;
  }
}
</style>
