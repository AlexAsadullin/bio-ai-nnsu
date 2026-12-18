<template>
  <div class="workspace-page container">
    <!-- Top Workspace Navigation Bar -->
    <div class="workspace-topbar">
      <div class="topbar-left">
        <RouterLink to="/" class="btn-glass-sm">
          ← Назад
        </RouterLink>

        <button
          type="button"
          class="btn-glass-sm mobile-chats-toggle"
          @click="mobileSidebarOpen = !mobileSidebarOpen"
        >
          <MessageSquare :size="16" />
          <span>Чаты ИИ ({{ chats.length }})</span>
        </button>
      </div>

      <div class="topbar-right">
        <button
          v-if="activeChat"
          type="button"
          class="btn-close-chat"
          @click="closeChat"
        >
          <X :size="16" />
          <span>Закрыть чат · К темам</span>
        </button>
      </div>
    </div>

    <div v-if="loading" class="state-box">Загрузка дисциплины...</div>
    <div v-else-if="error" class="state-box">{{ error }}</div>

    <!-- Split Workspace: Left AI Chats Sidebar + Right Content (Topics OR Active AI Chat) -->
    <div v-else-if="discipline" class="workspace-grid">
      <!-- Mobile backdrop for sidebar -->
      <div
        v-if="mobileSidebarOpen"
        class="sidebar-backdrop"
        @click="mobileSidebarOpen = false"
      ></div>

      <!-- LEFT SIDEBAR: AI Chats -->
      <aside class="chats-sidebar glass-card" :class="{ open: mobileSidebarOpen }">
        <div class="sidebar-head">
          <span class="sidebar-label">Чаты с ИИ</span>
          <button
            type="button"
            class="sidebar-close-mobile"
            @click="mobileSidebarOpen = false"
          >
            ✕
          </button>
        </div>

        <button
          type="button"
          class="btn-new-chat"
          :disabled="creatingChat"
          @click="startNewChat"
        >
          + Создать новый чат
        </button>

        <div class="chats-list">
          <div v-if="!chats.length" class="chats-empty">
            Пока нет чатов по этой дисциплине. Нажмите «Создать новый чат», чтобы задать вопрос ИИ.
          </div>

          <div
            v-for="chat in chats"
            :key="chat.id"
            class="chat-list-item"
            :class="{ active: activeChat && activeChat.id === chat.id }"
            @click="openExistingChat(chat.id)"
          >
            <div class="chat-item-info">
              <div class="chat-item-title">{{ chat.title }}</div>
              <div class="chat-item-meta">{{ chat.messages_count }} сообщ.</div>
            </div>
            <button
              type="button"
              class="chat-del-btn"
              title="В корзину (на 30 дней)"
              @click.stop="removeChat(chat.id)"
            >
              <Trash2 :size="15" />
            </button>
          </div>
        </div>
      </aside>

      <!-- RIGHT MAIN SPACE -->
      <section class="workspace-main">
        <!-- MODE A: ACTIVE AI CHAT (replaces topics/conspectus area) -->
        <div v-if="activeChat" class="chat-panel glass-card">
          <div class="chat-panel-header">
            <div>
              <h2 class="chat-panel-title">{{ activeChat.title }}</h2>
              <p class="chat-panel-sub">Дисциплина: {{ discipline.title }}</p>
            </div>

            <div class="chat-panel-controls">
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
            </div>
          </div>

          <div class="chat-messages" ref="messagesBox">
            <div v-if="!activeChat.messages.length" class="chat-welcome">
              <img :src="discipline.image_asset" :alt="discipline.title" class="welcome-plant" />
              <h3>Чем помочь по дисциплине «{{ discipline.title }}»?</h3>
              <p>Задайте вопрос — ИИ подберёт нужные параграфы учебников ННГУ и даст точный ответ.</p>
            </div>

            <div
              v-for="msg in activeChat.messages"
              :key="msg.id"
              :class="['msg-row', msg.role]"
            >
              <div class="msg-bubble">
                <div v-if="msg.role === 'assistant'" class="msg-badges">
                  <span class="bio-badge-neutral">
                    {{ msg.mode === 'thinking' ? 'Thinking' : 'Fast' }}
                  </span>
                  <span v-if="msg.detected_discipline" class="bio-badge">
                    {{ msg.detected_discipline }}
                  </span>
                </div>

                <div
                  v-if="msg.role === 'assistant'"
                  class="msg-body md-content"
                  :class="{ 'typing-active': typingMessageId === msg.id }"
                  v-html="renderMarkdown(typingMessageId === msg.id ? typingText : msg.content)"
                ></div>
                <div v-else class="msg-body">{{ msg.content }}</div>

                <div v-if="msg.notice" class="msg-notice">{{ msg.notice }}</div>

                <div
                  v-if="msg.role === 'assistant' && typingMessageId !== msg.id && msg.sources && msg.sources.length"
                  class="msg-citations"
                >
                  <div class="citations-label">Источники (откроется в новой вкладке):</div>
                  <a
                    v-for="s in msg.sources"
                    :key="s.paragraph_id"
                    :href="`/library?discipline=${encodeURIComponent(s.discipline_slug)}`"
                    target="_blank"
                    rel="noopener noreferrer"
                    class="citation-link"
                  >
                    <BookMarked :size="15" class="citation-icon" />
                    <span>
                      <strong>{{ s.source_ref }}</strong> — {{ s.topic_title }} · {{ s.heading }}
                    </span>
                    <ArrowUpRight :size="15" class="citation-ext" />
                  </a>
                </div>
              </div>
            </div>

            <!-- Animated Reasoning / Thinking Bubble -->
            <div v-if="sending" class="msg-row assistant">
              <div class="msg-bubble reasoning-bubble">
                <div class="reasoning-row">
                  <span class="reasoning-orb" :class="{ thinking: mode === 'thinking' }"></span>
                  <div class="reasoning-copy">
                    <div class="reasoning-title">
                      {{ mode === 'thinking' ? 'Рассуждаю (Thinking)' : 'Готовлю ответ (Fast)' }}
                    </div>
                    <div class="reasoning-stage">{{ currentReasoningStage }}</div>
                  </div>
                </div>
                <div class="typing-dots" aria-hidden="true">
                  <span></span><span></span><span></span>
                </div>
              </div>
            </div>
          </div>

          <form class="chat-input-bar" @submit.prevent="sendMessage">
            <input
              v-model="chatInput"
              type="text"
              placeholder="Напишите вопрос по дисциплине..."
              :disabled="sending"
            />
            <button type="submit" class="btn-solid" :disabled="sending || chatInput.trim().length < 2">
              {{ sending ? '...' : 'Отправить' }}
            </button>
          </form>
        </div>

        <!-- MODE B: SUBTOPIC CONSPECTUS PLACEHOLDER -->
        <div v-else-if="selectedSubtopic" class="conspectus-panel glass-card">
          <div class="conspectus-top">
            <button type="button" class="btn-glass-sm" @click="selectedSubtopic = null">
              ← К списку тем
            </button>
            <span class="bio-badge-neutral">{{ selectedSubtopic.topicCode }}</span>
          </div>

          <h2 class="conspectus-title">{{ selectedSubtopic.heading }}</h2>
          <p class="conspectus-parent">Раздел: {{ selectedSubtopic.topicTitle }}</p>

          <div class="conspectus-placeholder">
            <div class="placeholder-icon"><FileText :size="36" /></div>
            <h3>Конспект в разработке</h3>
            <p>
              Здесь будет подробный конспект и схемы по подтеме «{{ selectedSubtopic.heading }}».
              А пока вы можете сразу разобрать эту подтему с ИИ-ассистентом на основе учебников ННГУ.
            </p>
            <button type="button" class="btn-solid" @click="askAiAboutSubtopic(selectedSubtopic)">
              Разобрать с ИИ-ассистентом
            </button>
          </div>
        </div>

        <!-- MODE C: TOPICS ACCORDION + DOWNLOAD TEXTBOOKS BUTTON -->
        <div v-else class="topics-panel">
          <div class="discipline-banner glass-card">
            <div class="banner-text">
              <span class="bio-badge">1 курс · {{ discipline.credits }}</span>
              <h1>{{ discipline.title }}</h1>
              <p>{{ discipline.department }}</p>
            </div>

            <!-- Textbooks Official Sources Button (always opens in a new tab/window) -->
            <a
              :href="`/library?discipline=${encodeURIComponent(discipline.slug)}`"
              target="_blank"
              rel="noopener noreferrer"
              class="btn-solid download-btn"
            >
              <BookOpen :size="17" />
              <span>Учебники и источники ННГУ</span>
              <ArrowUpRight :size="16" />
            </a>
          </div>

          <div class="accordion-list">
            <div
              v-for="topic in discipline.topics"
              :key="topic.id"
              class="accordion-item glass-card"
            >
              <button
                type="button"
                class="accordion-trigger"
                @click="toggleTopic(topic.id)"
              >
                <div class="trigger-left">
                  <span class="topic-code">{{ topic.code }}</span>
                  <span class="topic-name">{{ topic.title }}</span>
                </div>
                <ChevronRight
                  :size="20"
                  class="topic-chevron"
                  :class="{ open: expandedTopics[topic.id] }"
                />
              </button>

              <div v-if="expandedTopics[topic.id]" class="subtopics-dropdown">
                <p class="topic-summary">{{ topic.summary }}</p>

                <button
                  v-for="sub in topic.subtopics"
                  :key="sub.id"
                  type="button"
                  class="subtopic-row"
                  @click="openSubtopic(topic, sub)"
                >
                  <span class="subtopic-bullet">•</span>
                  <span class="subtopic-title">{{ sub.heading }}</span>
                  <span class="subtopic-go">Конспект →</span>
                </button>
              </div>
            </div>
          </div>
        </div>
      </section>
    </div>
  </div>
</template>

<script setup>
import { computed, nextTick, onBeforeUnmount, onMounted, reactive, ref, watch } from 'vue'
import { useRoute } from 'vue-router'
import { ArrowUpRight, BookMarked, BookOpen, ChevronRight, FileText, MessageSquare, Trash2, X } from 'lucide-vue-next'
import { api } from '../api/client'
import { renderMarkdown } from '../utils/renderMarkdown'

const route = useRoute()

const discipline = ref(null)
const loading = ref(true)
const error = ref('')

const expandedTopics = reactive({})
const selectedSubtopic = ref(null)

// AI Chats sidebar & state
const chats = ref([])
const activeChat = ref(null)
const creatingChat = ref(false)
const sending = ref(false)
const chatInput = ref('')
const mode = ref('fast')
const messagesBox = ref(null)
const mobileSidebarOpen = ref(false)

// Reasoning & typing animation state
const reasoningStageIdx = ref(0)
let reasoningTimer = null
const typingMessageId = ref(null)
const typingText = ref('')
let typingTimer = null

const reasoningStages = [
  'Анализирую формулировку вопроса...',
  'Ищу релевантные параграфы учебников ННГУ...',
  'Проверяю термины и структуру ответа...',
  'Формулирую точный ответ для экзамена...',
]

const currentReasoningStage = computed(
  () => reasoningStages[reasoningStageIdx.value % reasoningStages.length]
)

function startReasoningAnimation() {
  stopReasoningAnimation()
  reasoningStageIdx.value = 0
  reasoningTimer = setInterval(() => {
    reasoningStageIdx.value = (reasoningStageIdx.value + 1) % reasoningStages.length
  }, 1500)
}

function stopReasoningAnimation() {
  if (reasoningTimer) {
    clearInterval(reasoningTimer)
    reasoningTimer = null
  }
}

function stopTypingAnimation() {
  if (typingTimer) {
    clearInterval(typingTimer)
    typingTimer = null
  }
  typingMessageId.value = null
  typingText.value = ''
}

function animateAssistantReply(msg) {
  stopTypingAnimation()
  if (!msg || !msg.content) return
  const full = msg.content
  typingMessageId.value = msg.id
  typingText.value = ''
  let cursor = 0
  const step = Math.max(6, Math.ceil(full.length / 75))
  typingTimer = setInterval(async () => {
    cursor = Math.min(full.length, cursor + step)
    typingText.value = full.slice(0, cursor)
    await scrollMessagesBottom()
    if (cursor >= full.length) {
      stopTypingAnimation()
    }
  }, 18)
}

onBeforeUnmount(() => {
  stopReasoningAnimation()
  stopTypingAnimation()
})

async function loadDisciplineAndChats(slug) {
  loading.value = true
  error.value = ''
  activeChat.value = null
  selectedSubtopic.value = null
  try {
    const [discData, chatList] = await Promise.all([
      api.getDiscipline(slug),
      api.listChats(slug).catch(() => []),
    ])
    discipline.value = discData
    chats.value = chatList
    // Auto-open chat if navigated from "Мои чаты" (?chat=ID)
    const qChatId = Number(route.query.chat)
    if (qChatId) {
      await openExistingChat(qChatId)
    }
    // Auto-expand first topic for immediate discoverability
    if (discData.topics?.length) {
      expandedTopics[discData.topics[0].id] = true
    }
  } catch (err) {
    error.value = err.message
  } finally {
    loading.value = false
  }
}

function toggleTopic(topicId) {
  expandedTopics[topicId] = !expandedTopics[topicId]
}

function openSubtopic(topic, sub) {
  selectedSubtopic.value = {
    id: sub.id,
    heading: sub.heading,
    topicId: topic.id,
    topicCode: topic.code,
    topicTitle: topic.title,
  }
}

async function startNewChat() {
  if (!discipline.value || creatingChat.value) return
  creatingChat.value = true
  try {
    const created = await api.createChat(discipline.value.slug, 'Новый чат')
    chats.value.unshift({
      id: created.id,
      discipline_slug: created.discipline_slug,
      title: created.title,
      created_at: created.created_at,
      updated_at: created.updated_at,
      messages_count: 0,
    })
    activeChat.value = created
    selectedSubtopic.value = null
    mobileSidebarOpen.value = false
  } finally {
    creatingChat.value = false
  }
}

async function openExistingChat(chatId) {
  try {
    activeChat.value = await api.getChat(chatId)
    selectedSubtopic.value = null
    mobileSidebarOpen.value = false
    await scrollMessagesBottom()
  } catch (_) {}
}

function closeChat() {
  activeChat.value = null
}

async function removeChat(chatId) {
  try {
    await api.deleteChat(chatId)
    chats.value = chats.value.filter((c) => c.id !== chatId)
    if (activeChat.value && activeChat.value.id === chatId) {
      activeChat.value = null
    }
  } catch (_) {}
}

async function sendMessage() {
  const q = chatInput.value.trim()
  if (!activeChat.value || q.length < 2 || sending.value) return
  chatInput.value = ''
  stopTypingAnimation()
  sending.value = true
  startReasoningAnimation()

  // Optimistic user bubble
  activeChat.value.messages.push({
    id: Date.now(),
    role: 'user',
    content: q,
    mode: mode.value,
  })
  await scrollMessagesBottom()

  try {
    const updated = await api.sendChatMessage(activeChat.value.id, {
      query: q,
      mode: mode.value,
    })
    activeChat.value = updated
    // Sync AI-generated 2-6 word title & count in sidebar list
    const idx = chats.value.findIndex((c) => c.id === updated.id)
    if (idx !== -1) {
      chats.value[idx].title = updated.title
      chats.value[idx].messages_count = updated.messages_count
    }
    const lastMsg = updated.messages[updated.messages.length - 1]
    if (lastMsg && lastMsg.role === 'assistant') {
      animateAssistantReply(lastMsg)
    }
  } catch (err) {
    activeChat.value.messages.push({
      id: Date.now() + 1,
      role: 'assistant',
      content: `Ошибка: ${err.message}`,
      mode: mode.value,
    })
  } finally {
    stopReasoningAnimation()
    sending.value = false
    await scrollMessagesBottom()
  }
}

async function askAiAboutSubtopic(sub) {
  await startNewChat()
  chatInput.value = `Объясни кратко для экзамена тему: ${sub.heading}`
  await sendMessage()
}

async function scrollMessagesBottom() {
  await nextTick()
  if (messagesBox.value) {
    messagesBox.value.scrollTop = messagesBox.value.scrollHeight
  }
}

onMounted(() => loadDisciplineAndChats(route.params.slug))
watch(() => route.params.slug, (s) => s && loadDisciplineAndChats(s))
</script>

<style scoped>
.workspace-page {
  padding-top: 20px;
  max-width: 100%;
  overflow-x: hidden;
}

.workspace-topbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
  margin-bottom: 18px;
  flex-wrap: wrap;
}

.topbar-left,
.topbar-right {
  display: flex;
  align-items: center;
  gap: 10px;
}

.btn-glass-sm {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  padding: 10px 16px;
  border-radius: 14px;
  background: rgba(255, 255, 255, 0.06);
  border: 1.5px solid rgba(255, 255, 255, 0.22);
  color: #FFFFFF;
  font-size: 14px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.2s ease;
}

.btn-glass-sm:hover {
  background: rgba(255, 255, 255, 0.13);
}

.btn-close-chat {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  padding: 10px 18px;
  border-radius: 14px;
  background: rgba(85, 176, 0, 0.22);
  border: 1.5px solid rgba(137, 212, 60, 0.6);
  color: #FFFFFF;
  font-size: 14px;
  font-weight: 600;
  cursor: pointer;
}

.mobile-chats-toggle {
  display: none;
}

/* Split Layout */
.workspace-grid {
  display: grid;
  grid-template-columns: 295px minmax(0, 1fr);
  gap: 24px;
  align-items: start;
  width: 100%;
  min-width: 0;
}

.workspace-main,
.topics-panel,
.accordion-list,
.accordion-item,
.conspectus-panel,
.chat-panel {
  min-width: 0;
  max-width: 100%;
}

/* Left Sidebar: AI Chats */
.chats-sidebar {
  border-radius: 30px;
  padding: 20px;
  position: sticky;
  top: 96px;
  min-height: 540px;
  max-height: calc(100vh - 120px);
  display: flex;
  flex-direction: column;
  gap: 14px;
}

.sidebar-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.sidebar-label {
  font-size: 13px;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.06em;
  color: var(--text-muted);
}

.sidebar-close-mobile {
  display: none;
  background: none;
  border: none;
  color: #FFFFFF;
  font-size: 18px;
  cursor: pointer;
}

.btn-new-chat {
  width: 100%;
  padding: 13px 16px;
  border-radius: 16px;
  border: 1.5px solid rgba(137, 212, 60, 0.65);
  background: rgba(85, 176, 0, 0.22);
  color: #FFFFFF;
  font-size: 14.5px;
  font-weight: 700;
  cursor: pointer;
  transition: all 0.2s ease;
}

.btn-new-chat:hover {
  background: rgba(85, 176, 0, 0.35);
}

.chats-list {
  flex: 1;
  overflow-y: auto;
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.chats-empty {
  font-size: 13.5px;
  color: var(--text-muted);
  text-align: center;
  padding: 28px 10px;
}

.chat-list-item {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  padding: 12px 14px;
  border-radius: 16px;
  background: rgba(255, 255, 255, 0.04);
  border: 1px solid rgba(255, 255, 255, 0.08);
  cursor: pointer;
  transition: all 0.18s ease;
}

.chat-list-item:hover {
  background: rgba(255, 255, 255, 0.09);
}

.chat-list-item.active {
  background: rgba(85, 176, 0, 0.2);
  border-color: rgba(137, 212, 60, 0.55);
}

.chat-item-info {
  min-width: 0;
  flex: 1;
}

.chat-item-title {
  font-size: 14px;
  font-weight: 600;
  color: #FFFFFF;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.chat-item-meta {
  font-size: 12px;
  color: var(--text-muted);
}

.chat-del-btn {
  background: none;
  border: none;
  color: var(--text-muted);
  cursor: pointer;
  padding: 4px 6px;
  border-radius: 8px;
}

.chat-del-btn:hover {
  color: #FF8A8A;
  background: rgba(255, 100, 100, 0.12);
}

/* Right Main Area: Topics Accordion */
.discipline-banner {
  border-radius: 32px;
  padding: 28px 32px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 20px;
  flex-wrap: wrap;
  margin-bottom: 22px;
}

.banner-text h1 {
  font-size: clamp(24px, 3vw, 36px);
  font-weight: 700;
  margin: 10px 0 6px;
}

.banner-text p {
  font-size: 14px;
  color: var(--text-secondary);
}

.download-btn {
  padding: 14px 24px;
}

.accordion-list {
  display: flex;
  flex-direction: column;
  gap: 14px;
}

.accordion-item {
  border-radius: 26px;
  overflow: hidden;
}

.accordion-trigger {
  width: 100%;
  background: transparent;
  border: none;
  padding: 22px 26px;
  color: #FFFFFF;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  cursor: pointer;
  text-align: left;
}

.trigger-left {
  display: flex;
  align-items: center;
  gap: 14px;
  flex-wrap: wrap;
}

.topic-code {
  padding: 4px 11px;
  border-radius: 999px;
  background: rgba(85, 176, 0, 0.18);
  border: 1px solid rgba(137, 212, 60, 0.35);
  color: #C7F299;
  font-size: 12.5px;
  font-weight: 600;
}

.topic-name {
  font-size: 18px;
  font-weight: 600;
}

.topic-chevron {
  color: var(--text-secondary);
  transform: rotate(0deg);
  transition: transform 0.22s ease, color 0.22s ease;
  flex-shrink: 0;
}

.topic-chevron.open {
  transform: rotate(90deg);
  color: #C7F299;
}

.subtopics-dropdown {
  padding: 0 26px 22px;
  border-top: 1px solid var(--border-glass-soft);
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.topic-summary {
  font-size: 14px;
  color: var(--text-muted);
  padding: 14px 0 6px;
}

.subtopic-row {
  width: 100%;
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 13px 14px;
  border-radius: 16px;
  background: rgba(255, 255, 255, 0.04);
  border: 1px solid rgba(255, 255, 255, 0.1);
  color: #FFFFFF;
  text-align: left;
  cursor: pointer;
  transition: all 0.2s ease;
  min-width: 0;
}

.subtopic-row:hover {
  background: rgba(85, 176, 0, 0.14);
  border-color: rgba(137, 212, 60, 0.45);
}

.subtopic-bullet {
  color: #89D43C;
  font-size: 18px;
  flex-shrink: 0;
}

.subtopic-title {
  flex: 1;
  min-width: 0;
  font-size: 14.5px;
  font-weight: 500;
  overflow-wrap: break-word;
}

.subtopic-go {
  font-size: 12.5px;
  color: #C7F299;
  font-weight: 600;
  white-space: nowrap;
  flex-shrink: 0;
}

/* Conspectus Placeholder */
.conspectus-panel {
  border-radius: 32px;
  padding: 30px;
}

.conspectus-top {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 18px;
}

.conspectus-title {
  font-size: clamp(22px, 2.8vw, 30px);
  margin-bottom: 6px;
}

.conspectus-parent {
  color: var(--text-secondary);
  font-size: 14px;
  margin-bottom: 24px;
}

.conspectus-placeholder {
  border-radius: 24px;
  padding: 44px 28px;
  background: rgba(14, 20, 11, 0.55);
  border: 1.5px dashed rgba(255, 255, 255, 0.22);
  text-align: center;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 14px;
}

.placeholder-icon {
  font-size: 40px;
}

.conspectus-placeholder p {
  max-width: 480px;
  color: var(--text-secondary);
  font-size: 15px;
}

/* Active AI Chat Panel */
.chat-panel {
  border-radius: 32px;
  padding: 24px;
  display: flex;
  flex-direction: column;
  gap: 16px;
  min-height: 620px;
}

.chat-panel-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 14px;
  flex-wrap: wrap;
  padding-bottom: 14px;
  border-bottom: 1px solid var(--border-glass-soft);
}

.chat-panel-title {
  font-size: 20px;
  font-weight: 600;
}

.chat-panel-sub {
  font-size: 13px;
  color: var(--text-muted);
}

.chat-panel-controls {
  display: flex;
  align-items: center;
  gap: 10px;
  flex-wrap: wrap;
}

.mode-toggle {
  display: inline-flex;
  padding: 4px;
  border-radius: 12px;
  background: rgba(255, 255, 255, 0.06);
  border: 1.5px solid var(--border-glass);
}

.mode-btn {
  padding: 7px 14px;
  border-radius: 9px;
  border: none;
  background: transparent;
  color: var(--text-secondary);
  font-size: 13px;
  font-weight: 600;
  cursor: pointer;
}

.mode-btn.active {
  background: rgba(85, 176, 0, 0.32);
  color: #FFFFFF;
}

.chat-messages {
  flex: 1;
  min-height: 360px;
  max-height: 56vh;
  overflow-y: auto;
  display: flex;
  flex-direction: column;
  gap: 14px;
  padding: 16px;
  border-radius: 22px;
  background: rgba(14, 20, 11, 0.55);
  border: 1px solid var(--border-glass-soft);
}

.chat-welcome {
  margin: auto;
  text-align: center;
  max-width: 440px;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 10px;
}

.welcome-plant {
  width: 110px;
  height: 110px;
  object-fit: contain;
}

.chat-welcome p {
  font-size: 14px;
  color: var(--text-secondary);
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
  max-width: 90%;
  min-width: 0;
  padding: 14px 16px;
  border-radius: 20px;
  background: rgba(255, 255, 255, 0.06);
  border: 1px solid var(--border-glass-soft);
  overflow-wrap: anywhere;
}

.msg-row.user .msg-bubble {
  background: rgba(85, 176, 0, 0.22);
  border-color: rgba(137, 212, 60, 0.45);
}

.msg-badges {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
  margin-bottom: 8px;
}

.msg-body {
  white-space: pre-wrap;
  font-size: 15px;
  line-height: 1.6;
}

.msg-notice {
  margin-top: 10px;
  padding: 9px 12px;
  border-radius: 12px;
  background: rgba(255, 248, 78, 0.08);
  border: 1px solid rgba(255, 248, 78, 0.28);
  color: #FFF6A5;
  font-size: 12.5px;
}

.msg-citations {
  margin-top: 14px;
  padding-top: 12px;
  border-top: 1px solid rgba(255, 255, 255, 0.14);
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.citations-label {
  font-size: 12px;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.04em;
  color: var(--text-muted);
}

.citation-link {
  display: flex;
  align-items: flex-start;
  gap: 8px;
  padding: 9px 12px;
  border-radius: 12px;
  background: rgba(85, 176, 0, 0.12);
  border: 1px solid rgba(137, 212, 60, 0.32);
  color: #DDF8BF;
  font-size: 13px;
  line-height: 1.45;
  transition: all 0.2s ease;
}

.citation-link:hover {
  background: rgba(85, 176, 0, 0.24);
  border-color: rgba(137, 212, 60, 0.65);
  color: #FFFFFF;
}

.citation-icon {
  flex-shrink: 0;
}

.citation-ext {
  margin-left: auto;
  font-weight: 700;
  flex-shrink: 0;
}

/* Reasoning & Typing Animations */
.reasoning-bubble {
  display: flex;
  flex-direction: column;
  gap: 12px;
  min-width: 0;
  max-width: 100%;
  background: linear-gradient(135deg, rgba(85, 176, 0, 0.14), rgba(255, 255, 255, 0.05));
  border-color: rgba(137, 212, 60, 0.4);
}

.reasoning-row {
  display: flex;
  align-items: center;
  gap: 12px;
}

.reasoning-orb {
  width: 14px;
  height: 14px;
  border-radius: 50%;
  background: #89D43C;
  box-shadow: 0 0 12px rgba(137, 212, 60, 0.85);
  animation: orbPulse 1.3s ease-in-out infinite;
  flex-shrink: 0;
}

.reasoning-orb.thinking {
  background: #FFF84E;
  box-shadow: 0 0 16px rgba(255, 248, 78, 0.9);
}

.reasoning-title {
  font-size: 13.5px;
  font-weight: 700;
  color: #FFFFFF;
}

.reasoning-stage {
  font-size: 12.5px;
  color: var(--text-secondary);
}

.typing-dots {
  display: inline-flex;
  gap: 6px;
  padding-left: 26px;
}

.typing-dots span {
  width: 7px;
  height: 7px;
  border-radius: 50%;
  background: #C7F299;
  animation: dotBounce 1.2s ease-in-out infinite;
}

.typing-dots span:nth-child(2) {
  animation-delay: 0.18s;
}

.typing-dots span:nth-child(3) {
  animation-delay: 0.36s;
}

.typing-active::after {
  content: '▍';
  display: inline-block;
  margin-left: 3px;
  color: #89D43C;
  animation: cursorBlink 0.75s step-end infinite;
}

@keyframes orbPulse {
  0%, 100% {
    transform: scale(0.92);
    opacity: 0.7;
  }
  50% {
    transform: scale(1.22);
    opacity: 1;
  }
}

@keyframes dotBounce {
  0%, 80%, 100% {
    transform: translateY(0);
    opacity: 0.35;
  }
  40% {
    transform: translateY(-5px);
    opacity: 1;
  }
}

@keyframes cursorBlink {
  0%, 100% {
    opacity: 1;
  }
  50% {
    opacity: 0;
  }
}

.chat-input-bar {
  display: flex;
  gap: 10px;
}

.chat-input-bar input {
  flex: 1;
  background: rgba(255, 255, 255, 0.05);
  border: 1.5px solid var(--border-glass);
  border-radius: 14px;
  padding: 13px 16px;
  color: #FFFFFF;
  font-size: 15px;
  outline: none;
}

.chat-input-bar input:focus {
  border-color: #FFFFFF;
}

.state-box {
  padding: 80px 0;
  text-align: center;
  color: var(--text-secondary);
}

/* Mobile-First Adaptive Drawer (< 920px) */
@media (max-width: 920px) {
  .mobile-chats-toggle {
    display: inline-flex;
  }

  .workspace-grid {
    grid-template-columns: minmax(0, 1fr);
  }

  .sidebar-backdrop {
    position: fixed;
    top: 64px;
    left: 0;
    right: 0;
    bottom: 0;
    z-index: 80;
    background: rgba(0, 0, 0, 0.65);
    backdrop-filter: blur(4px);
  }

  .chats-sidebar {
    position: fixed;
    top: 64px;
    left: 0;
    bottom: 0;
    height: calc(100dvh - 64px);
    min-height: 0;
    max-height: calc(100dvh - 64px);
    width: min(86vw, 320px);
    z-index: 90;
    border-radius: 0 24px 24px 0;
    background: rgba(23, 31, 18, 0.98);
    padding: 18px 16px;
    transform: translateX(-108%);
    transition: transform 0.25s ease;
  }

  .chats-sidebar.open {
    transform: translateX(0);
  }

  .sidebar-close-mobile {
    display: inline-block;
  }

  .discipline-banner {
    padding: 18px 16px;
    border-radius: 22px;
  }

  .download-btn {
    width: 100%;
    text-align: center;
    white-space: normal;
  }

  .accordion-trigger {
    padding: 15px 14px;
  }

  .topic-name {
    font-size: 15.5px;
    line-height: 1.3;
  }

  .subtopics-dropdown {
    padding: 0 14px 14px;
  }

  .subtopic-row {
    flex-wrap: wrap;
    padding: 11px 12px;
  }

  .conspectus-panel {
    padding: 18px 14px;
    border-radius: 22px;
  }

  .conspectus-placeholder {
    padding: 28px 16px;
  }

  .chat-panel {
    padding: 14px 12px;
    border-radius: 22px;
    min-height: 68dvh;
  }

  .chat-messages {
    padding: 12px 10px;
  }

  .msg-bubble {
    max-width: 96%;
    padding: 12px 13px;
  }

  .citation-link {
    padding: 8px 10px;
    font-size: 12px;
  }

  .chat-input-bar {
    flex-direction: column;
  }

  .chat-input-bar input,
  .chat-input-bar button {
    width: 100%;
  }
}
</style>
