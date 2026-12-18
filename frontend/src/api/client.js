const API_BASE = ''
const TOKEN_KEY = 'bio_unn_token'

export function getToken() {
  return localStorage.getItem(TOKEN_KEY) || ''
}

export function setToken(token) {
  if (token) localStorage.setItem(TOKEN_KEY, token)
  else localStorage.removeItem(TOKEN_KEY)
}

async function request(path, options = {}) {
  const token = getToken()
  const isFormData = options.body instanceof FormData
  const headers = {
    ...(isFormData ? {} : { 'Content-Type': 'application/json' }),
    ...(token ? { Authorization: `Bearer ${token}` } : {}),
    ...(options.headers || {}),
  }

  const res = await fetch(`${API_BASE}${path}`, {
    ...options,
    headers,
  })
  if (!res.ok) {
    let msg = `HTTP ${res.status}`
    try {
      const data = await res.json()
      msg = data.detail || msg
    } catch (_) {}
    throw new Error(msg)
  }
  return res.json()
}

export const api = {
  // Auth & Profile
  register: (payload) =>
    request('/api/auth/register', { method: 'POST', body: JSON.stringify(payload) }),
  login: (payload) =>
    request('/api/auth/login', { method: 'POST', body: JSON.stringify(payload) }),
  getMe: () => request('/api/auth/me'),
  updateProfile: (payload) =>
    request('/api/auth/profile', { method: 'PUT', body: JSON.stringify(payload) }),
  uploadAvatar: (file) => {
    const fd = new FormData()
    fd.append('file', file)
    return request('/api/auth/avatar', { method: 'POST', body: fd })
  },

  // Curriculum
  getDisciplines: () => request('/api/disciplines'),
  getDiscipline: (slug) => request(`/api/disciplines/${encodeURIComponent(slug)}`),
  getTopic: (id) => request(`/api/topics/${id}`),
  getTextbooks: (disciplineSlug = '') =>
    request(`/api/textbooks${disciplineSlug ? `?discipline_slug=${encodeURIComponent(disciplineSlug)}` : ''}`),
  search: (q, disciplineSlug = '') => {
    const params = new URLSearchParams({ q })
    if (disciplineSlug) params.set('discipline_slug', disciplineSlug)
    return request(`/api/search?${params.toString()}`)
  },

  // Assistant & Persisted Chats
  getAssistantStatus: () => request('/api/assistant/status'),
  askAssistant: ({ query, discipline_slug = null, topic_id = null, mode = 'fast' }) =>
    request('/api/assistant/ask', {
      method: 'POST',
      body: JSON.stringify({ query, discipline_slug, topic_id, mode }),
    }),
  listChats: (disciplineSlug = '') =>
    request(`/api/chats${disciplineSlug ? `?discipline_slug=${encodeURIComponent(disciplineSlug)}` : ''}`),
  listTrashChats: () => request('/api/chats/trash'),
  createChat: (discipline_slug = null, title = 'Новый чат') =>
    request('/api/chats', {
      method: 'POST',
      body: JSON.stringify({ discipline_slug, title }),
    }),
  getChat: (chatId) => request(`/api/chats/${chatId}`),
  sendChatMessage: (chatId, { query, mode = 'fast', topic_id = null }) =>
    request(`/api/chats/${chatId}/messages`, {
      method: 'POST',
      body: JSON.stringify({ query, mode, topic_id }),
    }),
  deleteChat: (chatId) => request(`/api/chats/${chatId}`, { method: 'DELETE' }),
  restoreChat: (chatId) => request(`/api/chats/${chatId}/restore`, { method: 'POST' }),
  permanentlyDeleteChat: (chatId) =>
    request(`/api/chats/${chatId}/permanent`, { method: 'DELETE' }),
}
