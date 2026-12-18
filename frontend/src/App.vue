<template>
  <div class="app-shell">
    <div class="ambient-bg" style="background-image: url('/assets/hero-bg-tree.jpg')"></div>
    <div class="ambient-overlay"></div>

    <NavBar :user="user" @open-search="searchOpen = true" />

    <main class="main-content">
      <RouterView
        :disciplines="disciplines"
        :user="user"
        @auth-changed="handleAuthChanged"
        @user-updated="user = $event"
        @logout="handleLogout"
        @open-search="searchOpen = true"
      />
    </main>

    <SearchModal :open="searchOpen" @close="searchOpen = false" />
  </div>
</template>

<script setup>
import { onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { api, getToken, setToken } from './api/client'
import NavBar from './components/NavBar.vue'
import SearchModal from './components/SearchModal.vue'

const router = useRouter()
const disciplines = ref([])
const user = ref(null)
const searchOpen = ref(false)

async function loadUserAndData() {
  if (!getToken()) {
    user.value = null
    disciplines.value = []
    return
  }
  try {
    user.value = await api.getMe()
    disciplines.value = await api.getDisciplines()
  } catch (_) {
    setToken('')
    user.value = null
    disciplines.value = []
    router.push('/auth')
  }
}

async function handleAuthChanged(authRes) {
  setToken(authRes.token)
  user.value = authRes.user
  try {
    disciplines.value = await api.getDisciplines()
  } catch (_) {}
  router.push('/')
}

function handleLogout() {
  setToken('')
  user.value = null
  disciplines.value = []
  router.push('/auth')
}

onMounted(() => {
  loadUserAndData()
})
</script>

<style scoped>
.app-shell {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
  position: relative;
  background-color: var(--bg-main);
}

.ambient-bg {
  position: fixed;
  inset: 0;
  background-position: center top;
  background-size: cover;
  opacity: 0.24;
  pointer-events: none;
  z-index: 0;
}

.ambient-overlay {
  position: fixed;
  inset: 0;
  background: radial-gradient(circle at 50% 10%, rgba(23, 31, 18, 0.45), rgba(23, 31, 18, 0.94) 75%);
  pointer-events: none;
  z-index: 0;
}

.main-content {
  position: relative;
  z-index: 2;
  flex: 1;
  padding-bottom: 64px;
}
</style>
