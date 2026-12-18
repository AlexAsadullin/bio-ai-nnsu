import { createRouter, createWebHistory } from 'vue-router'
import { getToken } from '../api/client'
import HomeView from '../views/HomeView.vue'
import DisciplineView from '../views/DisciplineView.vue'
import AuthView from '../views/AuthView.vue'
import ProfileView from '../views/ProfileView.vue'
import ChatsView from '../views/ChatsView.vue'
import LibraryView from '../views/LibraryView.vue'
import AssistantView from '../views/AssistantView.vue'
import TopicView from '../views/TopicView.vue'

const router = createRouter({
  history: createWebHistory(),
  scrollBehavior() {
    return { top: 0 }
  },
  routes: [
    { path: '/auth', name: 'auth', component: AuthView, meta: { public: true } },
    { path: '/', name: 'home', component: HomeView },
    { path: '/disciplines/:slug', name: 'discipline', component: DisciplineView },
    { path: '/profile', name: 'profile', component: ProfileView },
    { path: '/chats', name: 'chats', component: ChatsView },
    { path: '/library', name: 'library', component: LibraryView },
    { path: '/assistant', name: 'assistant', component: AssistantView },
    { path: '/topics/:id', name: 'topic', component: TopicView },
  ],
})

// Strict authentication gate: no access to any feature without login/registration
router.beforeEach((to) => {
  const authed = Boolean(getToken())
  if (!to.meta.public && !authed) {
    return { path: '/auth' }
  }
  if (to.path === '/auth' && authed) {
    return { path: '/' }
  }
  return true
})

export default router
