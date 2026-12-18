<template>
  <header class="navbar">
    <div class="container navbar-inner">
      <RouterLink to="/" class="brand">
        <img src="/assets/logo-plant.png" alt="BioUNN" class="brand-logo" />
        <span class="brand-name">BioUNN.</span>
      </RouterLink>

      <div v-if="user" class="nav-actions">
        <a
          href="/library"
          target="_blank"
          rel="noopener noreferrer"
          class="icon-btn books-btn"
          title="Учебники ННГУ (откроется в новой вкладке)"
        >
          📚
        </a>

        <button type="button" class="icon-btn" title="Поиск по материалам" @click="$emit('open-search')">
          <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9">
            <circle cx="11" cy="11" r="7.5" />
            <path d="M20 20L16.65 16.65" stroke-linecap="round" />
          </svg>
        </button>

        <RouterLink to="/profile" class="profile-pill glass-card">
          <img
            v-if="user.avatar_url"
            :src="user.avatar_url"
            :alt="user.name"
            class="nav-avatar"
          />
          <span v-else class="nav-avatar-fallback">{{ initials }}</span>
          <span class="profile-pill-name">{{ user.name }}</span>
        </RouterLink>
      </div>

      <div v-else class="nav-actions">
        <span class="bio-badge-neutral">Требуется вход</span>
      </div>
    </div>
  </header>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  user: { type: Object, default: null },
})

defineEmits(['open-search'])

const initials = computed(() => {
  if (!props.user?.name) return 'Б'
  return props.user.name.trim().slice(0, 1).toUpperCase()
})
</script>

<style scoped>
.navbar {
  position: sticky;
  top: 0;
  z-index: 60;
  background: rgba(23, 31, 18, 0.8);
  backdrop-filter: blur(20px);
  -webkit-backdrop-filter: blur(20px);
  border-bottom: 1px solid rgba(255, 255, 255, 0.08);
}

.navbar-inner {
  height: 76px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  min-width: 0;
}

.brand {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  flex-shrink: 0;
}

.brand-logo {
  width: 34px;
  height: 34px;
  object-fit: contain;
}

.brand-name {
  font-size: 21px;
  font-weight: 800;
  letter-spacing: -0.02em;
  color: #FFFFFF;
}

.nav-actions {
  display: flex;
  align-items: center;
  gap: 10px;
  min-width: 0;
  flex-shrink: 1;
}

.icon-btn {
  width: 40px;
  height: 40px;
  border-radius: 13px;
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid rgba(255, 255, 255, 0.16);
  color: rgba(255, 255, 255, 0.88);
  cursor: pointer;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  transition: all 0.2s ease;
  flex-shrink: 0;
}

.icon-btn:hover {
  background: rgba(255, 255, 255, 0.12);
  color: #FFFFFF;
}

.profile-pill {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  padding: 5px 12px 5px 6px;
  border-radius: 999px;
  font-size: 14px;
  font-weight: 600;
  color: #FFFFFF;
  min-width: 0;
  max-width: 180px;
}

.profile-pill-name {
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.nav-avatar {
  width: 30px;
  height: 30px;
  border-radius: 50%;
  object-fit: cover;
  border: 1.5px solid rgba(137, 212, 60, 0.6);
  flex-shrink: 0;
}

.nav-avatar-fallback {
  width: 30px;
  height: 30px;
  border-radius: 50%;
  background: rgba(85, 176, 0, 0.28);
  border: 1px solid rgba(137, 212, 60, 0.55);
  display: inline-flex;
  align-items: center;
  justify-content: center;
  font-size: 13px;
  font-weight: 700;
  color: #DDF8BF;
  flex-shrink: 0;
}

@media (max-width: 640px) {
  .navbar-inner {
    height: 64px;
    gap: 8px;
  }
  .brand-logo {
    width: 28px;
    height: 28px;
  }
  .brand-name {
    font-size: 16px;
  }
  .nav-actions {
    gap: 6px;
  }
  .icon-btn {
    width: 36px;
    height: 36px;
    border-radius: 11px;
  }
  .profile-pill {
    padding: 4px 10px 4px 5px;
    max-width: 122px;
    font-size: 12.5px;
  }
  .nav-avatar,
  .nav-avatar-fallback {
    width: 26px;
    height: 26px;
    font-size: 12px;
  }
}
</style>
