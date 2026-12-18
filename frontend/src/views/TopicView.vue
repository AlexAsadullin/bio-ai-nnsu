<template>
  <div class="topic-page container">
    <div v-if="loading" class="state-box">Загрузка конспекта темы...</div>
    <div v-else-if="error" class="state-box">{{ error }}</div>

    <template v-else-if="topic">
      <nav class="breadcrumbs">
        <RouterLink to="/">Главная</RouterLink>
        <span>/</span>
        <RouterLink :to="`/disciplines/${topic.discipline_slug}`">{{ topic.discipline_title }}</RouterLink>
        <span>/</span>
        <span>{{ topic.code }}</span>
      </nav>

      <header class="topic-header glass-card">
        <div class="topic-meta">
          <span class="bio-badge">{{ topic.discipline_title }}</span>
          <span class="bio-badge-neutral">{{ topic.code }}</span>
          <span v-if="topic.hours" class="bio-badge-neutral">{{ topic.hours }}</span>
        </div>
        <h1>{{ topic.title }}</h1>
        <p>{{ topic.summary }}</p>
      </header>

      <div class="topic-layout">
        <!-- Main Textbook Paragraphs -->
        <div class="paragraphs-col">
          <article
            v-for="p in topic.paragraphs"
            :key="p.id"
            class="paragraph-card glass-card"
          >
            <h2>{{ p.heading }}</h2>
            <p class="paragraph-body">{{ p.content }}</p>
            <div class="paragraph-source">Источник: {{ p.source_ref }}</div>
          </article>
        </div>

        <!-- Sidebar: Exam Questions + Quick AI -->
        <aside class="sidebar-col">
          <div class="exam-box glass-card">
            <h3>Вопросы к экзамену / коллоквиуму</h3>
            <p class="exam-hint">Нажмите на вопрос, чтобы проверить эталонный ответ и отметить готовность.</p>

            <div v-for="q in topic.exam_questions" :key="q.id" class="exam-item">
              <div class="exam-q-head">
                <label class="check-wrap">
                  <input
                    type="checkbox"
                    :checked="isLearned(q.id)"
                    @change="toggleLearned(q.id)"
                  />
                  <span>{{ q.question }}</span>
                </label>
              </div>

              <button type="button" class="reveal-btn" @click="toggleAnswer(q.id)">
                {{ openAnswers[q.id] ? 'Скрыть ответ' : 'Показать ответ' }}
              </button>

              <p v-if="openAnswers[q.id]" class="exam-answer">{{ q.short_answer }}</p>
            </div>
          </div>

          <div class="back-box">
            <RouterLink :to="`/disciplines/${topic.discipline_slug}`" class="btn-outline full-w">
              ← Все темы дисциплины
            </RouterLink>
          </div>
        </aside>
      </div>

      <section class="topic-ai-section">
        <SectionHeading
          title="Задать вопрос по этой теме"
          subtitle="GigaChat получит параграфы именно из этого раздела"
        />
        <AiAssistantWidget
          :disciplines="disciplines"
          :locked-discipline="topic.discipline_slug"
          :topic-id="topic.id"
        />
      </section>
    </template>
  </div>
</template>

<script setup>
import { onMounted, reactive, ref, watch } from 'vue'
import { useRoute } from 'vue-router'
import { api } from '../api/client'
import SectionHeading from '../components/SectionHeading.vue'
import AiAssistantWidget from '../components/AiAssistantWidget.vue'

defineProps({
  disciplines: { type: Array, default: () => [] },
})

const route = useRoute()
const topic = ref(null)
const loading = ref(true)
const error = ref('')
const openAnswers = reactive({})
const learnedSet = ref(new Set(JSON.parse(localStorage.getItem('bio_unn_learned') || '[]')))

function isLearned(id) {
  return learnedSet.value.has(id)
}

function toggleLearned(id) {
  const next = new Set(learnedSet.value)
  if (next.has(id)) next.delete(id)
  else next.add(id)
  learnedSet.value = next
  localStorage.setItem('bio_unn_learned', JSON.stringify([...next]))
}

function toggleAnswer(id) {
  openAnswers[id] = !openAnswers[id]
}

async function load(id) {
  loading.value = true
  error.value = ''
  try {
    topic.value = await api.getTopic(id)
  } catch (err) {
    error.value = err.message
  } finally {
    loading.value = false
  }
}

onMounted(() => load(route.params.id))
watch(() => route.params.id, (id) => id && load(id))
</script>

<style scoped>
.topic-page {
  padding-top: 32px;
}

.breadcrumbs {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 10px;
  font-size: 14px;
  color: var(--text-muted);
  margin-bottom: 22px;
}

.breadcrumbs a:hover {
  color: #FFFFFF;
}

.topic-header {
  border-radius: 44px;
  padding: 36px 42px;
  margin-bottom: 36px;
}

.topic-meta {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  margin-bottom: 14px;
}

.topic-header h1 {
  font-size: clamp(26px, 3.2vw, 40px);
  margin-bottom: 12px;
}

.topic-header p {
  color: var(--text-secondary);
  font-size: 16px;
}

.topic-layout {
  display: grid;
  grid-template-columns: 1.45fr 0.75fr;
  gap: 28px;
  align-items: start;
  margin-bottom: 72px;
}

.paragraphs-col {
  display: flex;
  flex-direction: column;
  gap: 22px;
}

.paragraph-card {
  border-radius: 34px;
  padding: 30px 34px;
}

.paragraph-card h2 {
  font-size: 21px;
  margin-bottom: 14px;
  color: #FFFFFF;
}

.paragraph-body {
  white-space: pre-wrap;
  font-size: 15.5px;
  line-height: 1.72;
  color: rgba(255, 255, 255, 0.86);
  margin-bottom: 18px;
}

.paragraph-source {
  font-size: 13px;
  color: #A7DC74;
  padding-top: 12px;
  border-top: 1px solid var(--border-glass-soft);
}

.sidebar-col {
  display: flex;
  flex-direction: column;
  gap: 18px;
  position: sticky;
  top: 102px;
}

.exam-box {
  border-radius: 34px;
  padding: 26px;
}

.exam-box h3 {
  font-size: 20px;
  margin-bottom: 8px;
}

.exam-hint {
  font-size: 13px;
  color: var(--text-muted);
  margin-bottom: 18px;
}

.exam-item {
  padding: 14px 0;
  border-top: 1px solid var(--border-glass-soft);
}

.check-wrap {
  display: flex;
  align-items: flex-start;
  gap: 10px;
  font-size: 14.5px;
  font-weight: 500;
  cursor: pointer;
}

.check-wrap input {
  margin-top: 4px;
  accent-color: #55B000;
}

.reveal-btn {
  margin-top: 10px;
  background: none;
  border: none;
  color: #C7F299;
  font-size: 13px;
  font-weight: 600;
  cursor: pointer;
}

.exam-answer {
  margin-top: 10px;
  padding: 12px 14px;
  border-radius: 14px;
  background: rgba(255, 255, 255, 0.05);
  font-size: 14px;
  color: var(--text-secondary);
}

.full-w {
  width: 100%;
}

.state-box {
  padding: 80px 0;
  text-align: center;
  color: var(--text-secondary);
}

@media (max-width: 960px) {
  .topic-layout {
    grid-template-columns: 1fr;
  }
  .sidebar-col {
    position: static;
  }
}
</style>
