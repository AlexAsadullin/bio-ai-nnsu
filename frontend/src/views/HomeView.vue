<template>
  <div class="home-wrap container">
    <!-- Top Header Row: Big "Биология ННГУ" + Course Selector Dropdown -->
    <section class="home-header">
      <div class="title-row">
        <h1 class="main-title">Биология ННГУ</h1>

        <div class="course-select-wrap glass-card">
          <select v-model="selectedCourse" class="course-select" aria-label="Выбор курса">
            <option :value="1">1 курс</option>
            <option :value="2">2 курс</option>
            <option :value="3">3 курс</option>
          </select>
          <svg class="select-chevron" width="14" height="8" viewBox="0 0 14 8" fill="none">
            <path d="M1 1L7 7L13 1" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" />
          </svg>
        </div>
      </div>

      <!-- Time-of-day Greeting + My Chats Button -->
      <div class="greeting-row">
        <p class="greeting-line">
          {{ greeting }}, <span class="greeting-name">{{ displayName }}</span>
        </p>
        <RouterLink to="/chats" class="my-chats-btn glass-card">
          <MessageSquare :size="16" />
          <span>Мои чаты</span>
        </RouterLink>
      </div>

      <!-- Mandatory VPN Notice -->
      <div class="vpn-notice glass-card">
        <span class="vpn-dot" aria-hidden="true">!</span>
        <span>
          <strong>Важно:</strong> для корректной работы приложения и ИИ-ассистента обязательно
          <strong>отключите VPN</strong>.
        </span>
      </div>
    </section>

    <!-- 1st Course: 2-column grid of square Liquid Glass discipline buttons -->
    <section v-if="selectedCourse === 1" class="disciplines-grid">
      <RouterLink
        v-for="d in disciplines"
        :key="d.slug"
        :to="`/disciplines/${d.slug}`"
        class="liquid-tile"
      >
        <div class="tile-shine" aria-hidden="true"></div>
        <div class="tile-top">
          <span class="tile-badge">{{ d.credits }}</span>
          <span class="tile-arrow">↗</span>
        </div>

        <div class="tile-visual">
          <img :src="d.image_asset" :alt="d.title" class="tile-img" />
        </div>

        <div class="tile-bottom">
          <h2 class="tile-title">{{ d.title }}</h2>
          <p class="tile-meta">{{ d.topics_count }} тем · {{ d.semester }}</p>
        </div>
      </RouterLink>
    </section>

    <!-- 2nd & 3rd Course: Coming Soon Placeholder -->
    <section v-else class="coming-soon-card glass-card">
      <img src="/assets/plant-monstera.png" alt="Coming soon" class="cs-img" />
      <span class="bio-badge">{{ selectedCourse }} курс · 06.03.01 Биология</span>
      <h2>Coming soon</h2>
      <p>
        Материалы для {{ selectedCourse }} курса находятся в разработке.
        Сейчас полностью доступны все 5 дисциплин 1 курса.
      </p>
      <button type="button" class="btn-outline" @click="selectedCourse = 1">
        Вернуться к 1 курсу
      </button>
    </section>
  </div>
</template>

<script setup>
import { computed, ref } from 'vue'
import { MessageSquare } from 'lucide-vue-next'

const props = defineProps({
  disciplines: { type: Array, default: () => [] },
  user: { type: Object, default: null },
})

const selectedCourse = ref(1)

const greeting = computed(() => {
  const h = new Date().getHours()
  if (h >= 5 && h < 12) return 'Доброе утро'
  if (h >= 12 && h < 18) return 'Добрый день'
  if (h >= 18 && h < 23) return 'Добрый вечер'
  return 'Доброй ночи'
})

const displayName = computed(() => props.user?.name || 'Студент')
</script>

<style scoped>
.home-wrap {
  max-width: 1020px;
  padding-top: 52px;
}

.home-header {
  margin-bottom: 44px;
}

.title-row {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 22px;
  margin-bottom: 14px;
}

.main-title {
  font-size: clamp(42px, 6vw, 76px);
  font-weight: 700;
  letter-spacing: -0.03em;
  line-height: 1.05;
  color: #FFFFFF;
}

.course-select-wrap {
  position: relative;
  display: inline-flex;
  align-items: center;
  border-radius: 18px;
  background: rgba(255, 255, 255, 0.08);
  border: 1.5px solid rgba(255, 255, 255, 0.28);
}

.course-select {
  appearance: none;
  background: transparent;
  border: none;
  outline: none;
  color: #FFFFFF;
  font-size: 18px;
  font-weight: 600;
  padding: 13px 44px 13px 22px;
  cursor: pointer;
}

.course-select option {
  background: #1C2616;
  color: #FFFFFF;
}

.select-chevron {
  position: absolute;
  right: 16px;
  pointer-events: none;
  color: rgba(255, 255, 255, 0.82);
}

.greeting-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: 14px;
}

.greeting-line {
  font-size: clamp(19px, 2.3vw, 26px);
  font-weight: 400;
  color: var(--text-secondary);
}

.my-chats-btn {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  padding: 11px 20px;
  border-radius: 16px;
  background: rgba(85, 176, 0, 0.2);
  border-color: rgba(137, 212, 60, 0.55);
  color: #FFFFFF;
  font-size: 14.5px;
  font-weight: 600;
}

.my-chats-btn:hover {
  background: rgba(85, 176, 0, 0.34);
}

.greeting-name {
  color: #FFFFFF;
  font-weight: 600;
}

.vpn-notice {
  margin-top: 18px;
  display: inline-flex;
  align-items: center;
  gap: 12px;
  padding: 12px 18px;
  border-radius: 18px;
  background: rgba(255, 248, 78, 0.08);
  border-color: rgba(255, 248, 78, 0.34);
  color: #FFF7B2;
  font-size: 14px;
  line-height: 1.45;
}

.vpn-dot {
  width: 24px;
  height: 24px;
  border-radius: 50%;
  background: rgba(255, 248, 78, 0.22);
  border: 1px solid rgba(255, 248, 78, 0.55);
  color: #FFF84E;
  font-weight: 800;
  font-size: 14px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

/* 2-Column Square Liquid Glass Grid */
.disciplines-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 26px;
}

.liquid-tile {
  position: relative;
  min-height: 315px;
  border-radius: 34px;
  padding: 24px 26px;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  gap: 12px;
  overflow: hidden;
  min-width: 0;
  background: linear-gradient(
    145deg,
    rgba(255, 255, 255, 0.11) 0%,
    rgba(255, 255, 255, 0.04) 52%,
    rgba(85, 176, 0, 0.08) 100%
  );
  backdrop-filter: blur(26px) saturate(135%);
  -webkit-backdrop-filter: blur(26px) saturate(135%);
  border: 1.5px solid rgba(255, 255, 255, 0.24);
  box-shadow:
    inset 0 1px 1px rgba(255, 255, 255, 0.32),
    0 20px 44px rgba(0, 0, 0, 0.32);
  transition: transform 0.25s ease, border-color 0.25s ease, box-shadow 0.25s ease;
}

.liquid-tile:hover {
  transform: translateY(-6px) scale(1.01);
  border-color: rgba(137, 212, 60, 0.65);
  box-shadow:
    inset 0 1px 2px rgba(255, 255, 255, 0.45),
    0 28px 54px rgba(0, 0, 0, 0.45);
}

.tile-shine {
  position: absolute;
  top: -40%;
  left: -20%;
  width: 80%;
  height: 80%;
  background: radial-gradient(circle, rgba(255, 255, 255, 0.14), transparent 70%);
  pointer-events: none;
}

.tile-top {
  position: relative;
  z-index: 2;
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.tile-badge {
  font-size: 13px;
  font-weight: 500;
  color: rgba(255, 255, 255, 0.78);
  padding: 5px 12px;
  border-radius: 999px;
  background: rgba(255, 255, 255, 0.08);
  border: 1px solid rgba(255, 255, 255, 0.14);
}

.tile-arrow {
  width: 38px;
  height: 38px;
  border-radius: 12px;
  border: 1px solid rgba(255, 255, 255, 0.28);
  display: inline-flex;
  align-items: center;
  justify-content: center;
  font-size: 18px;
  color: #FFFFFF;
}

.tile-visual {
  position: relative;
  z-index: 2;
  display: flex;
  justify-content: center;
  align-items: center;
  flex: 1;
  padding: 8px 0;
}

.tile-img {
  width: 190px;
  height: 190px;
  object-fit: contain;
  filter: drop-shadow(0 18px 24px rgba(0, 0, 0, 0.46));
  transition: transform 0.25s ease;
}

.liquid-tile:hover .tile-img {
  transform: scale(1.06);
}

.tile-bottom {
  position: relative;
  z-index: 2;
}

.tile-title {
  font-size: clamp(20px, 2.3vw, 26px);
  font-weight: 600;
  color: #FFFFFF;
  line-height: 1.2;
  margin-bottom: 6px;
}

.tile-meta {
  font-size: 14px;
  color: var(--text-secondary);
}

/* Coming Soon Card */
.coming-soon-card {
  border-radius: 42px;
  padding: 56px 36px;
  display: flex;
  flex-direction: column;
  align-items: center;
  text-align: center;
  gap: 16px;
}

.cs-img {
  width: 180px;
  height: 180px;
  object-fit: contain;
  filter: drop-shadow(0 18px 24px rgba(0, 0, 0, 0.42));
}

.coming-soon-card h2 {
  font-size: clamp(34px, 4.5vw, 52px);
  font-weight: 700;
  letter-spacing: -0.02em;
}

.coming-soon-card p {
  max-width: 460px;
  color: var(--text-secondary);
  font-size: 16px;
  margin-bottom: 8px;
}

@media (max-width: 680px) {
  .home-wrap {
    padding-top: 22px;
  }
  .home-header {
    margin-bottom: 24px;
  }
  .title-row {
    gap: 12px;
  }
  .main-title {
    font-size: 32px;
  }
  .course-select {
    font-size: 14px;
    padding: 9px 34px 9px 14px;
  }
  .my-chats-btn {
    padding: 9px 15px;
    font-size: 13.5px;
  }
  .vpn-notice {
    font-size: 12.5px;
    padding: 10px 13px;
  }
  .disciplines-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 12px;
  }
  .liquid-tile {
    min-height: 218px;
    border-radius: 22px;
    padding: 14px 12px;
    gap: 8px;
  }
  .tile-badge {
    font-size: 10px;
    padding: 3px 7px;
    max-width: 100%;
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
  }
  .tile-arrow {
    width: 24px;
    height: 24px;
    font-size: 13px;
    border-radius: 8px;
    flex-shrink: 0;
  }
  .tile-visual {
    padding: 4px 0;
  }
  .tile-img {
    width: 78px;
    height: 78px;
  }
  .tile-title {
    font-size: 13.5px;
    line-height: 1.25;
    overflow-wrap: break-word;
    word-break: break-word;
    margin-bottom: 4px;
  }
  .tile-meta {
    font-size: 11px;
    line-height: 1.3;
  }
}
</style>
