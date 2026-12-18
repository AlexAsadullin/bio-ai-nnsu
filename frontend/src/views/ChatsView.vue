<template>
  <div class="chats-page container">
    <div class="chats-topbar">
      <RouterLink to="/" class="btn-glass-sm">← На главную</RouterLink>
      <span class="bio-badge">1 курс · 06.03.01 Биология</span>
    </div>

    <header class="chats-header">
      <h1>Мои чаты с ИИ</h1>
      <p>Все ваши диалоги сгруппированы по дисциплинам. Удалённые чаты хранятся в корзине 30 дней.</p>
    </header>

    <!-- Tabs: Active Chats / Trash Bin -->
    <div class="tabs-bar glass-card">
      <button
        type="button"
        class="tab-btn"
        :class="{ active: activeTab === 'active' }"
        @click="activeTab = 'active'"
      >
        <MessageSquare :size="16" />
        <span>Активные ({{ chats.length }})</span>
      </button>

      <button
        type="button"
        class="tab-btn"
        :class="{ active: activeTab === 'trash' }"
        @click="activeTab = 'trash'"
      >
        <Trash2 :size="16" />
        <span>Корзина ({{ trashChats.length }})</span>
      </button>
    </div>

    <div v-if="loading" class="state-box">Загрузка чатов...</div>

    <!-- ACTIVE CHATS TAB -->
    <template v-else-if="activeTab === 'active'">
      <div v-if="!chats.length" class="empty-card glass-card">
        <div class="empty-icon"><MessageSquare :size="36" /></div>
        <h2>Пока нет активных чатов</h2>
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
              <Plus :size="15" />
              <span>Новый чат</span>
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
                  title="Переместить в корзину на 30 дней"
                  @click.stop="moveToTrash(chat.id)"
                >
                  <Trash2 :size="16" />
                </button>
              </div>
            </div>
          </div>
        </section>
      </div>
    </template>

    <!-- TRASH TAB (30-day retention) -->
    <template v-else>
      <div v-if="!trashChats.length" class="empty-card glass-card">
        <div class="empty-icon"><Trash2 :size="36" /></div>
        <h2>Корзина пуста</h2>
        <p>Удалённые чаты попадают сюда и хранятся 30 дней — в любой момент их можно восстановить.</p>
      </div>

      <div v-else class="trash-list glass-card">
        <div class="trash-banner">
          Восстановленный чат автоматически поднимается в самый верх списка, чтобы его было легко найти.
        </div>

        <div v-for="chat in trashChats" :key="chat.id" class="chat-row trash-row">
          <div class="chat-row-info">
            <div class="chat-row-title">{{ chat.title }}</div>
            <div class="chat-row-meta">
              {{ disciplineName(chat.discipline_slug) }} · {{ chat.messages_count }} сообщ. ·
              <span class="days-left">осталось {{ chat.days_left }} дн.</span>
            </div>
          </div>

          <div class="chat-row-actions">
            <button
              type="button"
              class="restore-btn"
              title="Восстановить чат"
              @click="restoreFromTrash(chat.id)"
            >
              <RotateCcw :size="15" />
              <span>Восстановить</span>
            </button>

            <button
              type="button"
              class="del-btn"
              title="Удалить навсегда"
              @click="deleteForever(chat.id)"
            >
              <Trash2 :size="15" />
            </button>
          </div>
        </div>
      </div>
    </template>
  </div>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { MessageSquare, Plus, RotateCcw, Trash2 } from 'lucide-vue-next'
import { api } from '../api/client'

const props = defineProps({
  disciplines: { type: Array, default: () => [] },
})

const router = useRouter()
const activeTab = ref('active')
const chats = ref([])
const trashChats = ref([])
const loading = ref(true)

const discMap = computed(() => new Map(props.disciplines.map((d) => [d.slug, d])))

function disciplineName(slug) {
  return discMap.value.get(slug)?.title || 'Общие чаты'
}

const groupedChats = computed(() => {
  const buckets = new Map()

  for (const c of chats.value) {
    const slug = c.discipline_slug || 'general'
    if (!buckets.has(slug)) {
      const disc = discMap.value.get(slug)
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

async function loadAll() {
  loading.value = true
  try {
    const [activeList, trashList] = await Promise.all([
      api.listChats(),
      api.listTrashChats(),
    ])
    chats.value = activeList
    trashChats.value = trashList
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

async function moveToTrash(chatId) {
  try {
    await api.deleteChat(chatId)
    await loadAll()
  } catch (_) {}
}

async function restoreFromTrash(chatId) {
  try {
    await api.restoreChat(chatId)
    await loadAll()
    activeTab.value = 'active'
  } catch (_) {}
}

async function deleteForever(chatId) {
  try {
    await api.permanentlyDeleteChat(chatId)
    trashChats.value = trashChats.value.filter((c) => c.id !== chatId)
  } catch (_) {}
}

onMounted(loadAll)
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
  margin-bottom: 22px;
}

.chats-header h1 {
  font-size: clamp(26px, 4vw, 42px);
  margin-bottom: 8px;
}

.chats-header p {
  color: var(--text-secondary);
  font-size: 15px;
}

.tabs-bar {
  display: inline-flex;
  gap: 6px;
  padding: 6px;
  border-radius: 18px;
  margin-bottom: 24px;
  max-width: 100%;
}

.tab-btn {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  padding: 10px 18px;
  border-radius: 13px;
  border: none;
  background: transparent;
  color: var(--text-secondary);
  font-size: 14px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.2s ease;
}

.tab-btn.active {
  background: rgba(85, 176, 0, 0.28);
  color: #FFFFFF;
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
  color: #C7F299;
}

.empty-card p {
  color: var(--text-secondary);
  max-width: 440px;
}

.groups-list {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.group-card,
.trash-list {
  border-radius: 28px;
  padding: 22px;
  min-width: 0;
  max-width: 100%;
}

.trash-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.trash-banner {
  padding: 11px 14px;
  border-radius: 14px;
  background: rgba(85, 176, 0, 0.12);
  border: 1px solid rgba(137, 212, 60, 0.3);
  color: #DDF8BF;
  font-size: 13.5px;
  margin-bottom: 4px;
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
  display: inline-flex;
  align-items: center;
  gap: 6px;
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

.trash-row {
  cursor: default;
}

.chat-row:not(.trash-row):hover {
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

.days-left {
  color: #FFF6A5;
}

.chat-row-actions {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-shrink: 0;
}

.open-hint {
  font-size: 13px;
  font-weight: 600;
  color: #C7F299;
}

.restore-btn {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 8px 13px;
  border-radius: 10px;
  border: 1px solid rgba(137, 212, 60, 0.55);
  background: rgba(85, 176, 0, 0.22);
  color: #FFFFFF;
  font-size: 13px;
  font-weight: 600;
  cursor: pointer;
}

.restore-btn:hover {
  background: rgba(85, 176, 0, 0.36);
}

.del-btn {
  width: 34px;
  height: 34px;
  border-radius: 10px;
  border: 1px solid rgba(255, 120, 120, 0.32);
  background: rgba(255, 90, 90, 0.1);
  color: #FFBABA;
  cursor: pointer;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  transition: all 0.2s ease;
}

.del-btn:hover {
  background: rgba(255, 90, 90, 0.26);
  color: #FFFFFF;
}

.state-box {
  padding: 60px 0;
  text-align: center;
  color: var(--text-secondary);
}

@media (max-width: 640px) {
  .tabs-bar {
    width: 100%;
    display: grid;
    grid-template-columns: 1fr 1fr;
  }
  .tab-btn {
    justify-content: center;
    padding: 10px 10px;
    font-size: 13px;
  }
  .group-card,
  .trash-list {
    padding: 16px 14px;
    border-radius: 22px;
  }
  .open-hint {
    display: none;
  }
  .trash-row {
    flex-wrap: wrap;
  }
}
</style>
