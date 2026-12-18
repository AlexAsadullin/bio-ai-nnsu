<template>
  <div class="library-page container">
    <SectionHeading
      title="Учебники и РПД ННГУ"
      subtitle="Официальные рабочие программы дисциплин (opop.unn.ru), электронная библиотека ННГУ (e-lib.unn.ru) и рекомендованные учебники"
    />

    <div class="filter-bar">
      <button
        type="button"
        class="filter-chip"
        :class="{ active: activeSlug === '' }"
        @click="activeSlug = ''"
      >
        Все дисциплины
      </button>
      <button
        v-for="d in disciplines"
        :key="d.slug"
        type="button"
        class="filter-chip"
        :class="{ active: activeSlug === d.slug }"
        @click="activeSlug = d.slug"
      >
        {{ d.short_title }}
      </button>
    </div>

    <div v-if="loading" class="state-box">Загрузка библиотеки...</div>

    <div v-else class="books-grid">
      <article v-for="b in filteredBooks" :key="b.id" class="book-card glass-card">
        <div class="book-top">
          <span class="bio-badge">{{ b.discipline_title }}</span>
          <span class="bio-badge-neutral">{{ b.category }}</span>
        </div>
        <h3>{{ b.title }}</h3>
        <p class="book-authors">{{ b.authors }} · {{ b.year }}</p>
        <p class="book-desc">{{ b.description }}</p>
        <div class="book-actions">
          <a
            v-if="b.external_url"
            :href="b.external_url"
            target="_blank"
            rel="noopener noreferrer"
            class="btn-solid"
          >
            Открыть на официальном сайте ↗
          </a>
        </div>
      </article>
    </div>
  </div>
</template>

<script setup>
import { computed, onMounted, ref, watch } from 'vue'
import { useRoute } from 'vue-router'
import { api } from '../api/client'
import SectionHeading from '../components/SectionHeading.vue'

defineProps({
  disciplines: { type: Array, default: () => [] },
})

const route = useRoute()
const books = ref([])
const loading = ref(true)
const activeSlug = ref(typeof route.query.discipline === 'string' ? route.query.discipline : '')

watch(
  () => route.query.discipline,
  (val) => {
    activeSlug.value = typeof val === 'string' ? val : ''
  }
)

onMounted(async () => {
  try {
    books.value = await api.getTextbooks()
  } finally {
    loading.value = false
  }
})

const filteredBooks = computed(() =>
  activeSlug.value ? books.value.filter((b) => b.discipline_slug === activeSlug.value) : books.value
)
</script>

<style scoped>
.library-page {
  padding-top: 48px;
}

.filter-bar {
  display: flex;
  flex-wrap: wrap;
  justify-content: center;
  gap: 10px;
  margin-bottom: 40px;
}

.filter-chip {
  padding: 10px 18px;
  border-radius: 999px;
  background: rgba(255, 255, 255, 0.05);
  border: 1.5px solid var(--border-glass-soft);
  color: var(--text-secondary);
  font-size: 14px;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.2s ease;
}

.filter-chip:hover,
.filter-chip.active {
  background: rgba(85, 176, 0, 0.22);
  border-color: rgba(137, 212, 60, 0.6);
  color: #FFFFFF;
}

.books-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(340px, 1fr));
  gap: 24px;
}

.book-card {
  border-radius: 34px;
  padding: 28px;
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.book-top {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.book-card h3 {
  font-size: 19px;
  line-height: 1.35;
}

.book-authors {
  font-size: 14px;
  color: #C7F299;
}

.book-desc {
  font-size: 14px;
  color: var(--text-secondary);
  flex: 1;
}

.book-actions {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  margin-top: 8px;
}

.state-box {
  padding: 60px 0;
  text-align: center;
  color: var(--text-secondary);
}
</style>
