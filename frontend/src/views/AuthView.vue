<template>
  <div class="auth-page container">
    <div class="auth-card glass-card">
      <div class="auth-tabs">
        <button
          type="button"
          class="auth-tab"
          :class="{ active: tab === 'login' }"
          @click="tab = 'login'; error = ''"
        >
          Вход
        </button>
        <button
          type="button"
          class="auth-tab"
          :class="{ active: tab === 'register' }"
          @click="tab = 'register'; error = ''"
        >
          Регистрация
        </button>
      </div>

      <p v-if="error" class="auth-error">{{ error }}</p>

      <!-- LOGIN FORM -->
      <form v-if="tab === 'login'" class="auth-form" @submit.prevent="submitLogin">
        <h2>Вход в BioUNN</h2>
        <p class="auth-sub">Введите почту и пароль для доступа к профилю и истории чатов с ИИ.</p>

        <label class="field">
          <span>Электронная почта</span>
          <input v-model="loginForm.email" type="email" required placeholder="student@unn.ru" />
        </label>

        <label class="field">
          <span>Пароль</span>
          <input v-model="loginForm.password" type="password" required placeholder="••••••••" />
        </label>

        <button type="submit" class="btn-solid full-w" :disabled="submitting">
          {{ submitting ? 'Входим...' : 'Войти' }}
        </button>
      </form>

      <!-- REGISTER FORM -->
      <form v-else class="auth-form" @submit.prevent="submitRegister">
        <h2>Регистрация студента ННГУ</h2>
        <p class="auth-sub">Заполните данные о вашем обучении в ИББМ ННГУ.</p>

        <label class="field">
          <span>Имя</span>
          <input v-model="regForm.name" type="text" required placeholder="Например: Алексей" />
        </label>

        <label class="field">
          <span>Номер группы ННГУ</span>
          <input v-model="regForm.unn_group" type="text" required placeholder="Например: 0125-б1-БИО" />
        </label>

        <label class="field">
          <span>Программа обучения</span>
          <select v-model="regForm.study_program" required>
            <option value="06.03.01 Биология (Общий профиль)">06.03.01 Биология (Общий профиль)</option>
            <option value="06.03.01 Биология (Биомедицина)">06.03.01 Биология (Биомедицина)</option>
            <option value="06.03.01 Биология (Биофизика)">06.03.01 Биология (Биофизика)</option>
            <option value="06.03.01 Биология (Нейробиология и биоинформатика)">06.03.01 Биология (Нейробиология и биоинформатика)</option>
            <option value="05.03.06 Экология и природопользование">05.03.06 Экология и природопользование</option>
          </select>
        </label>

        <label class="field">
          <span>Электронная почта</span>
          <input v-model="regForm.email" type="email" required placeholder="student@unn.ru" />
        </label>

        <label class="field">
          <span>Пароль (минимум 6 символов)</span>
          <input v-model="regForm.password" type="password" required minlength="6" placeholder="••••••••" />
        </label>

        <label class="field">
          <span>Подтверждение пароля</span>
          <input v-model="regForm.password_confirm" type="password" required minlength="6" placeholder="Повторите пароль" />
        </label>

        <button type="submit" class="btn-solid full-w" :disabled="submitting">
          {{ submitting ? 'Создаём аккаунт...' : 'Зарегистрироваться' }}
        </button>
      </form>
    </div>
  </div>
</template>

<script setup>
import { reactive, ref } from 'vue'
import { api } from '../api/client'

const emit = defineEmits(['auth-changed'])

const tab = ref('login')
const submitting = ref(false)
const error = ref('')

const loginForm = reactive({
  email: '',
  password: '',
})

const regForm = reactive({
  name: '',
  unn_group: '',
  study_program: '06.03.01 Биология (Общий профиль)',
  email: '',
  password: '',
  password_confirm: '',
})

async function submitLogin() {
  error.value = ''
  submitting.value = true
  try {
    const res = await api.login(loginForm)
    emit('auth-changed', res)
  } catch (err) {
    error.value = err.message
  } finally {
    submitting.value = false
  }
}

async function submitRegister() {
  error.value = ''
  if (regForm.password !== regForm.password_confirm) {
    error.value = 'Пароли не совпадают'
    return
  }
  submitting.value = true
  try {
    const res = await api.register(regForm)
    emit('auth-changed', res)
  } catch (err) {
    error.value = err.message
  } finally {
    submitting.value = false
  }
}
</script>

<style scoped>
.auth-page {
  padding-top: 44px;
  display: flex;
  justify-content: center;
}

.auth-card {
  width: 100%;
  max-width: 480px;
  border-radius: 36px;
  padding: 32px;
}

.auth-tabs {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 8px;
  padding: 6px;
  border-radius: 16px;
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid var(--border-glass-soft);
  margin-bottom: 24px;
}

.auth-tab {
  padding: 11px;
  border-radius: 12px;
  border: none;
  background: transparent;
  color: var(--text-secondary);
  font-size: 15px;
  font-weight: 600;
  cursor: pointer;
}

.auth-tab.active {
  background: rgba(85, 176, 0, 0.28);
  color: #FFFFFF;
}

.auth-form {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.auth-form h2 {
  font-size: 24px;
  font-weight: 700;
}

.auth-sub {
  font-size: 14px;
  color: var(--text-secondary);
  margin-top: -8px;
  margin-bottom: 4px;
}

.field {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.field span {
  font-size: 13px;
  font-weight: 500;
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
  color: #FFFFFF;
}

.field input:focus,
.field select:focus {
  border-color: #89D43C;
}

.auth-error {
  padding: 12px 14px;
  border-radius: 14px;
  background: rgba(255, 90, 90, 0.14);
  border: 1px solid rgba(255, 120, 120, 0.4);
  color: #FFC4C4;
  font-size: 14px;
  margin-bottom: 16px;
}

.full-w {
  width: 100%;
  margin-top: 6px;
}

@media (max-width: 540px) {
  .auth-card {
    padding: 24px 20px;
    border-radius: 28px;
  }
}
</style>
