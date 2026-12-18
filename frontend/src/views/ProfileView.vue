<template>
  <div class="profile-page container">
    <div v-if="!user" class="profile-card glass-card center-box">
      <h2>Вы не вошли в аккаунт</h2>
      <p>Войдите или зарегистрируйтесь, чтобы загрузить аватарку и сохранить профиль студента ННГУ.</p>
      <RouterLink to="/auth" class="btn-solid">Перейти ко входу</RouterLink>
    </div>

    <div v-else class="profile-card glass-card">
      <div class="profile-top">
        <RouterLink to="/" class="back-link">← На главную</RouterLink>
        <button type="button" class="logout-btn" @click="$emit('logout')">Выйти</button>
      </div>

      <div class="avatar-section">
        <div class="avatar-ring">
          <img v-if="user.avatar_url" :src="user.avatar_url" :alt="user.name" class="profile-avatar" />
          <div v-else class="profile-avatar-fallback">
            {{ user.name.slice(0, 1).toUpperCase() }}
          </div>
        </div>

        <div class="avatar-info">
          <h2>{{ user.name }}</h2>
          <p>{{ user.unn_group }} · {{ user.study_program }}</p>
          <label class="upload-btn">
            <input type="file" accept="image/*" hidden @change="onFileSelected" />
            {{ uploading ? 'Загружаем...' : 'Загрузить аватарку' }}
          </label>
        </div>
      </div>

      <p v-if="message" class="status-ok">{{ message }}</p>
      <p v-if="error" class="status-err">{{ error }}</p>

      <form class="profile-form" @submit.prevent="saveProfile">
        <label class="field">
          <span>Имя</span>
          <input v-model="form.name" type="text" required />
        </label>

        <label class="field">
          <span>Номер группы ННГУ</span>
          <input v-model="form.unn_group" type="text" required />
        </label>

        <label class="field">
          <span>Программа обучения</span>
          <select v-model="form.study_program">
            <option value="06.03.01 Биология (Общий профиль)">06.03.01 Биология (Общий профиль)</option>
            <option value="06.03.01 Биология (Биомедицина)">06.03.01 Биология (Биомедицина)</option>
            <option value="06.03.01 Биология (Биофизика)">06.03.01 Биология (Биофизика)</option>
            <option value="06.03.01 Биология (Нейробиология и биоинформатика)">06.03.01 Биология (Нейробиология и биоинформатика)</option>
            <option value="05.03.06 Экология и природопользование">05.03.06 Экология и природопользование</option>
          </select>
        </label>

        <label class="field">
          <span>Электронная почта</span>
          <input v-model="form.email" type="email" required />
        </label>

        <button type="submit" class="btn-solid full-w" :disabled="saving">
          {{ saving ? 'Сохраняем...' : 'Сохранить изменения' }}
        </button>
      </form>
    </div>
  </div>
</template>

<script setup>
import { reactive, ref, watch } from 'vue'
import { api } from '../api/client'

const props = defineProps({
  user: { type: Object, default: null },
})

const emit = defineEmits(['user-updated', 'logout'])

const form = reactive({
  name: '',
  unn_group: '',
  study_program: '06.03.01 Биология (Общий профиль)',
  email: '',
})

const saving = ref(false)
const uploading = ref(false)
const message = ref('')
const error = ref('')

watch(
  () => props.user,
  (u) => {
    if (u) {
      form.name = u.name
      form.unn_group = u.unn_group
      form.study_program = u.study_program
      form.email = u.email
    }
  },
  { immediate: true }
)

async function saveProfile() {
  message.value = ''
  error.value = ''
  saving.value = true
  try {
    const updated = await api.updateProfile(form)
    emit('user-updated', updated)
    message.value = 'Профиль обновлён'
  } catch (err) {
    error.value = err.message
  } finally {
    saving.value = false
  }
}

async function onFileSelected(e) {
  const file = e.target.files?.[0]
  if (!file) return
  message.value = ''
  error.value = ''
  uploading.value = true
  try {
    const updated = await api.uploadAvatar(file)
    emit('user-updated', updated)
    message.value = 'Аватарка обновлена'
  } catch (err) {
    error.value = err.message
  } finally {
    uploading.value = false
    e.target.value = ''
  }
}
</script>

<style scoped>
.profile-page {
  padding-top: 40px;
  display: flex;
  justify-content: center;
}

.profile-card {
  width: 100%;
  max-width: 560px;
  border-radius: 36px;
  padding: 32px;
}

.center-box {
  text-align: center;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 16px;
}

.center-box p {
  color: var(--text-secondary);
}

.profile-top {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 24px;
}

.back-link {
  font-size: 14px;
  font-weight: 600;
  color: var(--text-secondary);
}

.back-link:hover {
  color: #FFFFFF;
}

.logout-btn {
  padding: 8px 14px;
  border-radius: 10px;
  background: rgba(255, 90, 90, 0.14);
  border: 1px solid rgba(255, 120, 120, 0.35);
  color: #FFC4C4;
  font-size: 13px;
  font-weight: 600;
  cursor: pointer;
}

.avatar-section {
  display: flex;
  align-items: center;
  gap: 22px;
  margin-bottom: 26px;
  flex-wrap: wrap;
}

.avatar-ring {
  width: 96px;
  height: 96px;
  border-radius: 50%;
  overflow: hidden;
  border: 2px solid rgba(137, 212, 60, 0.65);
  flex-shrink: 0;
}

.profile-avatar {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.profile-avatar-fallback {
  width: 100%;
  height: 100%;
  background: rgba(85, 176, 0, 0.28);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 36px;
  font-weight: 700;
}

.avatar-info h2 {
  font-size: 22px;
  margin-bottom: 4px;
}

.avatar-info p {
  font-size: 13.5px;
  color: var(--text-secondary);
  margin-bottom: 12px;
}

.upload-btn {
  display: inline-block;
  padding: 9px 16px;
  border-radius: 12px;
  background: rgba(255, 255, 255, 0.08);
  border: 1px solid rgba(255, 255, 255, 0.25);
  color: #FFFFFF;
  font-size: 13.5px;
  font-weight: 600;
  cursor: pointer;
}

.upload-btn:hover {
  background: rgba(255, 255, 255, 0.15);
}

.status-ok {
  padding: 11px 14px;
  border-radius: 12px;
  background: rgba(85, 176, 0, 0.18);
  border: 1px solid rgba(137, 212, 60, 0.45);
  color: #DDF8BF;
  font-size: 14px;
  margin-bottom: 16px;
}

.status-err {
  padding: 11px 14px;
  border-radius: 12px;
  background: rgba(255, 90, 90, 0.14);
  border: 1px solid rgba(255, 120, 120, 0.4);
  color: #FFC4C4;
  font-size: 14px;
  margin-bottom: 16px;
}

.profile-form {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.field {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.field span {
  font-size: 13px;
  color: var(--text-secondary);
}

.field input,
.field select {
  background: rgba(255, 255, 255, 0.06);
  border: 1.5px solid var(--border-glass);
  border-radius: 14px;
  padding: 13px 15px;
  color: #FFFFFF;
  font-size: 15px;
  outline: none;
}

.field select option {
  background: #1C2616;
}

.full-w {
  width: 100%;
  margin-top: 6px;
}

@media (max-width: 540px) {
  .profile-card {
    padding: 24px 20px;
    border-radius: 28px;
  }
}
</style>
