<template>
  <div class="login-container">
    <div class="login-inner">
      <div class="left-panel">
        <LoginCharacterPanel :focused-field="focusedField" />
      </div>

      <div class="right-panel">
        <div class="form-header">
          <div class="logo-icon">+</div>
          <h1>欢迎回来！</h1>
          <p>请输入账号信息</p>
        </div>

        <el-form
          :model="form"
          :rules="rules"
          ref="formRef"
          class="login-form"
        >
          <el-form-item prop="username">
            <el-input
              v-model="form.username"
              placeholder="用户名"
              size="large"
              @focus="onFocus('username')"
              @blur="onBlur"
            />
          </el-form-item>

          <el-form-item prop="password">
            <el-input
              v-model="form.password"
              type="password"
              placeholder="密码"
              size="large"
              show-password
              @focus="onFocus('password')"
              @blur="onBlur"
            />
          </el-form-item>

          <el-form-item>
            <el-button
              type="primary"
              size="large"
              :loading="loading"
              class="submit-btn"
              @click="handleLogin"
            >
              登录
            </el-button>
          </el-form-item>

          <div class="form-footer">
            <span>还没有账号？</span>
            <router-link to="/register">立即注册</router-link>
          </div>
        </el-form>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, type FormInstance, type FormRules } from 'element-plus'
import { useAuthStore } from '../../stores/auth'
import LoginCharacterPanel from './LoginCharacterPanel.vue'

const router = useRouter()
const authStore = useAuthStore()
const formRef = ref<FormInstance>()
const loading = ref(false)
const focusedField = ref<'username' | 'password' | null>(null)
let blurTimer: ReturnType<typeof setTimeout> | null = null

const form = reactive({
  username: '',
  password: '',
})

const rules: FormRules = {
  username: [
    { required: true, message: '请输入用户名', trigger: 'blur' },
  ],
  password: [
    { required: true, message: '请输入密码', trigger: 'blur' },
  ],
}

function onFocus(field: 'username' | 'password') {
  if (blurTimer) {
    clearTimeout(blurTimer)
    blurTimer = null
  }
  focusedField.value = field
}

function onBlur() {
  blurTimer = setTimeout(() => {
    focusedField.value = null
    blurTimer = null
  }, 150)
}

async function handleLogin() {
  if (!formRef.value) return

  await formRef.value.validate(async (valid) => {
    if (!valid) return

    loading.value = true
    try {
      await authStore.login({
        username: form.username,
        password: form.password,
      })
      ElMessage.success('登录成功')
      setTimeout(() => {
        router.push('/chat')
      }, 0)
    } catch (error: any) {
      ElMessage.error(error.response?.data?.detail || '登录失败')
    } finally {
      loading.value = false
    }
  })
}
</script>

<style scoped>
.login-container {
  --el-color-primary: #7c3aed;
  --el-color-primary-light-3: #a78bfa;
  --el-color-primary-light-5: #c4b5fd;
  --el-color-primary-light-7: #ddd6fe;
  --el-color-primary-light-8: #ede9fe;
  --el-color-primary-light-9: #f5f3ff;
  --el-color-primary-dark-2: #6d28d9;
  width: 100%;
  min-height: 100vh;
}

.login-inner {
  display: grid;
  grid-template-columns: 1fr 1fr;
  width: 100%;
  min-height: 100vh;
}

.left-panel {
  background: #f3f4f6;
  display: flex;
  align-items: center;
  justify-content: center;
  position: relative;
}

.right-panel {
  background: #ffffff;
  padding: 48px 40px;
  display: flex;
  flex-direction: column;
  justify-content: center;
}

.form-header {
  text-align: center;
  margin-bottom: 32px;
}

.logo-icon {
  width: 36px;
  height: 36px;
  margin: 0 auto 16px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 24px;
  font-weight: 600;
  color: #1f2937;
}

.form-header h1 {
  margin: 0 0 8px;
  font-size: 26px;
  font-weight: 700;
  color: #1f2937;
}

.form-header p {
  margin: 0;
  font-size: 14px;
  color: #6b7280;
}

.login-form :deep(.el-input__wrapper) {
  border-radius: 10px;
  box-shadow: 0 0 0 1px #e5e7eb inset;
  transition: box-shadow 0.2s;
}

.login-form :deep(.el-input__wrapper.is-focus) {
  box-shadow: 0 0 0 1px #7c3aed inset;
}

.submit-btn {
  width: 100%;
  height: 44px;
  border: none;
  border-radius: 10px;
  background: #1f2937;
  font-size: 15px;
  font-weight: 600;
  color: #ffffff;
}

.submit-btn:hover {
  background: #111827;
}

.form-footer {
  text-align: center;
  font-size: 14px;
  color: #6b7280;
}

.form-footer a {
  color: #7c3aed;
  text-decoration: none;
  font-weight: 500;
}

.form-footer a:hover {
  text-decoration: underline;
}

@media (max-width: 768px) {
  .login-inner {
    grid-template-columns: 1fr;
  }

  .left-panel {
    display: none;
  }

  .right-panel {
    padding: 36px 24px;
  }
}
</style>
