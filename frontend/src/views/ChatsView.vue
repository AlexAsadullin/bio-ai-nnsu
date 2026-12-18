<template>
  <div class="chats-page container">
    <div class="chats-topbar">
      <RouterLink to="/" class="btn-glass-sm">← На главную</RouterLink>
      <span class="bio-badge">1 курс · 06.03.01 Биология</span>
    </div>

    <header class="chats-header">
      <h1>Мои чаты с ИИ</h1>
      <p>Все ваши диалоги по дисциплинам 1 курса, сгруппированные по предметам.</p>
    </header>

    <div v-if="loading" class="state-box">Загрузка чатов...</div>

    <div v-else-if="!chats.length" class="empty-card glass-card">
      <div class="empty-icon">💬</div>
      <h2>Пока нет сохранённых чатов</h2>
      <p>Выберите любую дисциплину на главном экране и нажмите «Создать новый чат».</p>
      <RouterLink to="/" class="btn-solid">Выбрать дисциплину</RouterLink>
    </div>

    <div v-else class="groups-list">
      <section
        v-for="group in groupedChats"
        :key="group.slug"
        class="group-card glass-card"
      >
        <div class="group-head">
          <div class="group-title-wrap">
            <img
              v-if="group.image_asset"
              :src="group.image_asset"
              :alt="group.title"
              class="group-icon"
            />
            <div>
              <h2>{{ group.title }}</h2>
              <span class="group-count">{{ group.items.length }} чат(ов)</span>
            </div>
          </div>

          <button
            type="button"
            class="btn-new-sm"
            @click="createAndOpen(group.slug)"
          >
            + Новый чат
          </button>
        </div>

        <div class="group-items">
          <div
            v-for="chat in group.items"
            :key="chat.id"
            class="chat-row"
            @click="openChat(group.slug, chat.id)"
          >
            <div class="chat-row-info">
              <div class="chat-row-title">{{ chat.title }}</div>
              <div class="chat-row-meta">{{ chat.messages_count }} сообщ.</div>
            </div>

            <div class="chat-row-actions">
              <span class="open-hint">Открыть →</span>
              <button
                type="button"
                class="del-btn"
                title="Удалить чат"
                @click.stop="deleteChat(chat.id)"
              >
                🗑
              </button>
            </div>
          </div>
        </div>
      </section>
    </div>
  </div>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { api } from '../api/client'

const props = defineProps({
  disciplines: { type: Array, default: () => [] },
})

const router = useRouter()
const chats = ref([])
const loading = ref(true)

const groupedChats = computed(() => {
  const discMap = new Map(props.disciplines.map((d) => [d.slug, d]))
  const buckets = new Map()

  for (const c of chats.value) {
    const slug = c.discipline_slug || 'general'
    if (!buckets.has(slug)) {
      const disc = discMap.get(slug)
      buckets.set(slug, {
        slug,
        title: disc ? disc.title : 'Общие чаты',
        image_asset: disc ? disc.image_asset : '/assets/logo-plant.png',
        items: [],
      })
    }
    buckets.get(slug).items.push(c)
  }

  return Array.from(buckets.values())
})

async function loadChats() {
  loading.value = true
  try {
    chats.value = await api.listChats()
  } finally {
    loading.value = false
  }
}

function openChat(slug, chatId) {
  const targetSlug = slug === 'general' ? (props.disciplines[0]?.slug || 'human-anatomy') : slug
  router.push({ path: `/disciplines/${targetSlug}`, query: { chat: String(chatId) } })
}

async function createAndOpen(slug) {
  const targetSlug = slug === 'general' ? (props.disciplines[0]?.slug || 'human-anatomy') : slug
  const created = await api.createChat(targetSlug, 'Новый чат')
  router.push({ path: `/disciplines/${targetSlug}`, query: { chat: String(created.id) } })
}

async function deleteChat(chatId) {
  try {
    await api.deleteChat(chatId)
    chats.value = chats.value.filter((c) => c.id !== chatId)
  } catch (_) {}
}

onMounted(loadChats)
</script>

<style scoped>
.chats-page {
  max-width: 960px;
  padding-top: 24px;
}

.chats-topbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  margin-bottom: 22px;
  flex-wrap: wrap;
}

.btn-glass-sm {
  display: inline-flex;
  align-items: center;
  padding: 10px 16px;
  border-radius: 14px;
  background: rgba(255, 255, 255, 0.06);
  border: 1.5px solid rgba(255, 255, 255, 0.22);
  color: #FFFFFF;
  font-size: 14px;
  font-weight: 600;
}

.chats-header {
  margin-bottom: 28px;
}

.chats-header h1 {
  font-size: clamp(26px, 4vw, 42px);
  margin-bottom: 8px;
}

.chats-header p {
  color: var(--text-secondary);
  font-size: 15px;
}

.empty-card {
  border-radius: 32px;
  padding: 46px 24px;
  text-align: center;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 14px;
}

.empty-icon {
  font-size: 40px;
}

.empty-card p {
  color: var(--text-secondary);
  max-width: 420px;
}

.groups-list {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.group-card {
  border-radius: 28px;
  padding: 22px;
  min-width: 0;
  max-width: 100%;
}

.group-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  flex-wrap: wrap;
  margin-bottom: 16px;
  padding-bottom: 14px;
  border-bottom: 1px solid var(--border-glass-soft);
}

.group-title-wrap {
  display: flex;
  align-items: center;
  gap: 12px;
  min-width: 0;
}

.group-icon {
  width: 44px;
  height: 44px;
  border-radius: 12px;
  object-fit: cover;
  flex-shrink: 0;
}

.group-title-wrap h2 {
  font-size: clamp(16px, 2.2vw, 20px);
  line-height: 1.25;
}

.group-count {
  font-size: 12.5px;
  color: var(--text-muted);
}

.btn-new-sm {
  padding: 9px 14px;
  border-radius: 12px;
  border: 1px solid rgba(137, 212, 60, 0.55);
  background: rgba(85, 176, 0, 0.2);
  color: #FFFFFF;
  font-size: 13px;
  font-weight: 600;
  cursor: pointer;
}

.group-items {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.chat-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  padding: 13px 15px;
  border-radius: 16px;
  background: rgba(255, 255, 255, 0.04);
  border: 1px solid rgba(255, 255, 255, 0.1);
  cursor: pointer;
  transition: all 0.2s ease;
  min-width: 0;
}

.chat-row:hover {
  background: rgba(85, 176, 0, 0.14);
  border-color: rgba(137, 212, 60, 0.45);
}

.chat-row-info {
  min-width: 0;
  flex: 1;
}

.chat-row-title {
  font-size: 15px;
  font-weight: 600;
  color: #FFFFFF;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.chat-row-meta {
  font-size: 12.5px;
  color: var(--text-muted);
}

.chat-row-actions {
  display: flex;
  align-items: center;
  gap: 10px;
  flex-shrink: 0;
}

.open-hint {
  font-size: 13px;
  font-weight: 600;
  color: #C7F299;
}

.del-btn {
  width: 34px;
  height: 34px;
  border-radius: 10px;
  border: 1px solid rgba(255, 120, 120, 0.35);
  background: rgba(255, 90, 90, 0.12);
  color: #FFC4C4;
  cursor: pointer;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  font-size: 15px;
}

.del-btn:hover {
  background: rgba(255, 90, 90, 0.28);
}

.state-box {
  padding: 60px 0;
  text-align: center;
  color: var(--text-secondary);
}

@media (max-width: 640px) {
  .group-card {
    padding: 16px 14px;
    border-radius: 22px;
  }
  .open-hint {
    display: none;
  }
}
</style>
