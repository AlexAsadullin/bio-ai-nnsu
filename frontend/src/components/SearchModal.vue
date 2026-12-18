<template>
  <div v-if="open" class="modal-backdrop" @click.self="$emit('close')">
    <div class="modal-card glass-card">
      <div class="modal-header">
        <div class="search-input-wrap">
          <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <circle cx="11" cy="11" r="7.5" />
            <path d="M20 20L16.65 16.65" stroke-linecap="round" />
          </svg>
          <input
            ref="inputRef"
            v-model="query"
            type="text"
            placeholder="Поиск по 5 дисциплинам ННГУ (например: нефрон, пояски Каспари, гибридизация)..."
            @input="debouncedSearch"
            @keydown.enter="runSearch"
          />
        </div>
        <button type="button" class="close-btn" @click="$emit('close')">✕</button>
      </div>

      <div v-if="detectedTitle" class="detected-bar">
        <span class="bio-badge">Определена дисциплина: {{ detectedTitle }}</span>
        <RouterLink
          :to="{ path: '/assistant', query: { q: query } }"
          class="ask-ai-link"
          @click="$emit('close')"
        >
          Спросить GigaChat по этому запросу →
        </RouterLink>
      </div>

      <div class="results-list">
        <p v-if="loading" class="status-msg">Ищу релевантные параграфы учебников...</p>
        <p v-else-if="query.length >= 2 && !results.length" class="status-msg">
          Ничего не найдено. Попробуйте другой термин или спросите ИИ-ассистента.
        </p>
        <p v-else-if="query.length < 2" class="status-msg">
          Введите минимум 2 символа — система определит дисциплину и найдёт нужные параграфы учебников.
        </p>

        <RouterLink
          v-for="item in results"
          :key="item.paragraph_id"
          :to="`/topics/${item.topic_id}`"
          class="result-item"
          @click="$emit('close')"
        >
          <div class="result-top">
            <span class="bio-badge-neutral">{{ item.discipline_title }}</span>
            <span class="result-score">релевантность: {{ item.score }}</span>
          </div>
          <h4>{{ item.heading }}</h4>
          <p>{{ item.snippet }}</p>
          <span class="result-source">{{ item.source_ref }}</span>
        </RouterLink>
      </div>
    </div>
  </div>
</template>

<script setup>
import { nextTick, ref, watch } from 'vue'
import { api } from '../api/client'

const props = defineProps({
  open: { type: Boolean, default: false },
})
defineEmits(['close'])

const inputRef = ref(null)
const query = ref('')
const loading = ref(false)
const results = ref([])
const detectedTitle = ref('')
let timer = null

watch(
  () => props.open,
  async (val) => {
    if (val) {
      await nextTick()
      inputRef.value?.focus()
    }
  }
)

function debouncedSearch() {
  clearTimeout(timer)
  if (query.value.trim().length < 2) {
    results.value = []
    detectedTitle.value = ''
    return
  }
  timer = setTimeout(runSearch, 260)
}

async function runSearch() {
  const q = query.value.trim()
  if (q.length < 2) return
  loading.value = true
  try {
    const res = await api.search(q)
    results.value = res.results
    detectedTitle.value = res.detected_discipline_title || ''
  } catch (_) {
    results.value = []
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.modal-backdrop {
  position: fixed;
  inset: 0;
  z-index: 100;
  background: rgba(10, 15, 8, 0.78);
  backdrop-filter: blur(8px);
  display: flex;
  align-items: flex-start;
  justify-content: center;
  padding: 72px 20px 24px;
}

.modal-card {
  width: 100%;
  max-width: 780px;
  max-height: 80vh;
  border-radius: 30px;
  background: rgba(24, 33, 19, 0.96);
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

.modal-header {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 18px 22px;
  border-bottom: 1px solid var(--border-glass-soft);
}

.search-input-wrap {
  flex: 1;
  display: flex;
  align-items: center;
  gap: 12px;
  color: var(--text-secondary);
}

.search-input-wrap input {
  flex: 1;
  background: none;
  border: none;
  outline: none;
  color: #FFFFFF;
  font-size: 16px;
}

.close-btn {
  width: 36px;
  height: 36px;
  border-radius: 10px;
  border: 1px solid var(--border-glass-soft);
  background: transparent;
  color: var(--text-secondary);
  cursor: pointer;
}

.detected-bar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: 12px;
  padding: 12px 22px;
  background: rgba(255, 255, 255, 0.03);
  border-bottom: 1px solid var(--border-glass-soft);
}

.ask-ai-link {
  font-size: 14px;
  font-weight: 600;
  color: #C7F299;
}

.results-list {
  padding: 16px 22px 22px;
  overflow-y: auto;
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.status-msg {
  color: var(--text-muted);
  font-size: 14px;
  padding: 16px 0;
  text-align: center;
}

.result-item {
  display: block;
  padding: 16px 18px;
  border-radius: 18px;
  background: rgba(255, 255, 255, 0.04);
  border: 1px solid var(--border-glass-soft);
  transition: all 0.2s ease;
}

.result-item:hover {
  background: rgba(255, 255, 255, 0.08);
  border-color: rgba(255, 255, 255, 0.28);
}

.result-top {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 8px;
}

.result-score {
  font-size: 12px;
  color: var(--text-muted);
}

.result-item h4 {
  font-size: 16px;
  margin-bottom: 6px;
  color: #FFFFFF;
}

.result-item p {
  font-size: 14px;
  color: var(--text-secondary);
  margin-bottom: 8px;
}

.result-source {
  font-size: 12px;
  color: #A7DC74;
}
</style>
