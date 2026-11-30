<template>
  <div class="register-container">
    <div class="register-shell">
      <section class="left-panel" aria-label="FixMate 协作介绍">
        <a class="brand" href="/login" aria-label="FixMate 登录页">
          <span class="brand-mark">F</span>
          <span class="brand-copy">
            <strong>FixMate</strong>
            <small>FIELD KNOWLEDGE</small>
          </span>
        </a>

        <div class="panel-copy">
          <h2>让现场经验，<br><em>进入团队知识库。</em></h2>
          <p>创建你的协作账号，把手册、故障码和维修经验沉淀为可追溯的团队资产。</p>
        </div>

        <div class="register-visual">
          <div class="visual-label">
            <span class="signal-dot"></span>
            TEAM KNOWLEDGE
          </div>
          <LoginCharacterPanel :focused-field="focusedField" />
        </div>

        <p class="panel-footnote">注册后即可创建设备资料库并开始现场问答。</p>
      </section>

      <main class="right-panel">
        <div class="auth-content">
          <a class="mobile-brand" href="/login">
            <span class="brand-mark">F</span>
            <strong>FixMate</strong>
          </a>

          <div class="auth-status">
            <span class="signal-dot"></span>
            创建协作账号
          </div>

          <h1>加入 FixMate</h1>
          <p class="auth-intro">输入账号信息，开始构建设备售后知识库。</p>

          <el-form
            :model="form"
            :rules="rules"
            ref="formRef"
            class="register-form"
            label-position="top"
            @submit.prevent
          >
            <el-form-item label="用户名" prop="username">
              <el-input
                v-model="form.username"
                placeholder="设置用户名"
                size="large"
                autocomplete="username"
                @focus="onFocus('username')"
                @blur="onBlur"
              >
                <template #prefix>
                  <el-icon><User /></el-icon>
                </template>
              </el-input>
            </el-form-item>

            <el-form-item label="邮箱" prop="email">
              <el-input
                v-model="form.email"
                placeholder="name@company.com"
                size="large"
                autocomplete="email"
                @focus="onFocus('username')"
                @blur="onBlur"
              >
                <template #prefix>
                  <el-icon><Message /></el-icon>
                </template>
              </el-input>
            </el-form-item>

            <div class="password-row">
              <el-form-item label="密码" prop="password">
                <el-input
                  v-model="form.password"
                  type="password"
                  placeholder="至少 6 位"
                  size="large"
                  show-password
                  autocomplete="new-password"
                  @focus="onFocus('password')"
                  @blur="onBlur"
                >
                  <template #prefix>
                    <el-icon><Lock /></el-icon>
                  </template>
                </el-input>
              </el-form-item>

              <el-form-item label="确认密码" prop="confirmPassword">
                <el-input
                  v-model="form.confirmPassword"
                  type="password"
                  placeholder="再次输入"
                  size="large"
                  show-password
                  autocomplete="new-password"
                  @focus="onFocus('password')"
                  @blur="onBlur"
                />
              </el-form-item>
            </div>

            <el-form-item class="submit-item">
              <el-button
                type="primary"
                size="large"
                :loading="loading"
                class="submit-btn"
                @click="handleRegister"
              >
                创建账号
              </el-button>
            </el-form-item>

            <div class="form-footer">
              <span>已有账号？</span>
              <router-link to="/login">立即登录</router-link>
            </div>
          </el-form>
        </div>

        <footer class="auth-footer">
          <span>JWT 安全认证</span>
          <span>FixMate v1.0</span>
        </footer>
      </main>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, type FormInstance, type FormRules } from 'element-plus'
import { Lock, Message, User } from '@element-plus/icons-vue'
import { useAuthStore } from '../../stores/auth'
import LoginCharacterPanel from './LoginCharacterPanel.vue'

const router = useRouter()
const authStore = useAuthStore()
const formRef = ref<FormInstance | null>(null)
const loading = ref(false)
const focusedField = ref<'username' | 'password' | null>(null)
let blurTimer: ReturnType<typeof setTimeout> | null = null

const form = reactive({
  username: '',
  password: '',
  email: '',
  confirmPassword: '',
})

const rules: FormRules = {
  username: [
    { required: true, message: '请输入用户名', trigger: 'blur' },
    { min: 3, max: 50, message: '用户名长度为3到50个字符', trigger: 'blur' },
  ],
  email: [
    { required: true, message: '请输入邮箱', trigger: 'blur' },
    { type: 'email', message: '请输入正确的邮箱格式', trigger: 'blur' },
  ],
  password: [
    { required: true, message: '请输入密码', trigger: 'blur' },
    { min: 6, max: 30, message: '密码长度为6到30个字符', trigger: 'blur' },
  ],
  confirmPassword: [
    { required: true, message: '请再次输入密码', trigger: 'blur' },
    {
      validator: (_rule, value, callback) => {
        if (value !== form.password) {
          callback(new Error('两次输入密码不一致'))
        } else {
          callback()
        }
      },
      trigger: 'blur',
    },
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

async function handleRegister() {
  if (!formRef.value) return

  await formRef.value.validate(async (valid) => {
    if (!valid) return

    loading.value = true
    try {
      await authStore.register({
        username: form.username,
        password: form.password,
        email: form.email,
      })
      ElMessage.success('注册成功,请登录')
      router.push('/login')
    } catch (error: any) {
      ElMessage.error(error.response?.data?.detail || '注册失败')
    } finally {
      loading.value = false
    }
  })
}
</script>

<style scoped>
.register-container {
  min-height: 100svh;
  padding: 18px;
  width: 100%;
  display: grid;
  place-items: center;
  background: var(--fm-paper);
}

.register-shell {
  width: min(1390px, 100%);
  min-height: min(880px, calc(100svh - 36px));
  display: grid;
  grid-template-columns: minmax(0, 1.08fr) minmax(430px, 0.92fr);
  overflow: hidden;
  background: var(--fm-surface);
  border: 1px solid #cbd1ca;
  border-radius: 16px;
  box-shadow: 0 24px 70px rgba(22, 44, 53, 0.12);
}

.left-panel {
  position: relative;
  padding: clamp(34px, 4.5vw, 58px);
  display: flex;
  flex-direction: column;
  position: relative;
  overflow: hidden;
  color: #f4f8f5;
  background: var(--fm-navy-900);
}

.brand {
  align-self: flex-start;
  display: inline-flex;
  align-items: center;
  gap: 11px;
}

.brand-mark {
  width: 36px;
  height: 36px;
  display: grid;
  place-items: center;
  color: currentColor;
  border: 1px solid rgba(255, 255, 255, 0.68);
  border-radius: 8px;
  font-family: Bahnschrift, sans-serif;
  font-size: 21px;
}

.brand-copy {
  display: grid;
}

.brand-copy strong {
  font-size: 17px;
}

.brand-copy small {
  color: #c7d7dc;
  font-family: Bahnschrift, sans-serif;
  font-size: 11px;
  letter-spacing: 0.12em;
}

.panel-copy {
  margin-top: clamp(36px, 6vh, 68px);
}

.panel-copy h2 {
  margin: 0;
  font-size: clamp(38px, 4vw, 58px);
  line-height: 1.14;
  letter-spacing: -0.035em;
}

.panel-copy h2 em {
  color: #f1a67c;
  font-style: normal;
}

.panel-copy p {
  max-width: 560px;
  margin: 18px 0 0;
  color: #e0e9eb;
  font-size: 14px;
  line-height: 1.75;
}

.register-visual {
  position: relative;
  width: min(600px, 100%);
  min-height: 310px;
  margin-top: auto;
  padding-top: 30px;
  display: flex;
  align-items: flex-end;
  justify-content: center;
  overflow: hidden;
  background: #ebece5;
  border: 1px solid rgba(255, 255, 255, 0.28);
  border-radius: 12px;
  box-shadow: 0 22px 48px rgba(3, 17, 25, 0.22);
  transform: rotate(-0.45deg);
}

.visual-label {
  position: absolute;
  left: 16px;
  top: 13px;
  display: flex;
  align-items: center;
  gap: 8px;
  color: #5c6e72;
  font-family: Bahnschrift, sans-serif;
  font-size: 11px;
  letter-spacing: 0.08em;
}

.signal-dot {
  width: 7px;
  height: 7px;
  flex: 0 0 7px;
  background: var(--fm-green);
  border-radius: 50%;
  box-shadow: 0 0 0 4px rgba(52, 121, 94, 0.1);
}

.register-visual :deep(.character-panel) {
  transform: scale(0.64);
  transform-origin: bottom center;
  margin-bottom: -92px;
}

.panel-footnote {
  margin: 23px 0 0;
  color: #b8cbd0;
  font-size: 11px;
}

.right-panel {
  position: relative;
  min-height: min(880px, calc(100svh - 36px));
  padding: clamp(34px, 4.5vw, 58px);
  display: flex;
  flex-direction: column;
  background: var(--fm-paper-bright);
}

.auth-content {
  width: min(430px, 100%);
  margin: auto;
}

.mobile-brand {
  display: none;
  align-items: center;
  gap: 10px;
  margin-bottom: 42px;
  color: var(--fm-navy-900);
}

.mobile-brand .brand-mark {
  border-color: var(--fm-line-strong);
}

.auth-status {
  display: flex;
  align-items: center;
  gap: 9px;
  color: var(--fm-muted);
  font-size: 11px;
}

.auth-content h1 {
  margin: 24px 0 0;
  color: var(--fm-ink);
  font-size: 32px;
  letter-spacing: -0.03em;
}

.auth-intro {
  margin: 9px 0 0;
  color: var(--fm-muted);
  line-height: 1.7;
}

.register-form {
  margin-top: 27px;
}

.register-form :deep(.el-form-item) {
  margin-bottom: 17px;
}

.register-form :deep(.el-form-item__label) {
  padding-bottom: 7px;
  color: var(--fm-ink);
  font-size: 12px;
  font-weight: 650;
  line-height: 1.5;
}

.register-form :deep(.el-input__wrapper) {
  min-height: 46px;
  padding: 0 13px;
  background: var(--fm-surface);
  border-radius: 8px;
  box-shadow: 0 0 0 1px var(--fm-line-strong) inset;
}

.register-form :deep(.el-input__wrapper.is-focus) {
  box-shadow:
    0 0 0 1px var(--fm-navy-700) inset,
    0 0 0 3px rgba(40, 82, 108, 0.1);
}

.register-form :deep(.el-input__inner::placeholder) {
  color: #63757a;
}

.register-form :deep(.el-input__prefix-inner) {
  color: #718184;
}

.password-row {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 12px;
}

.submit-btn {
  width: 100%;
  height: 48px;
  border: none;
  border-radius: 6px;
  background: var(--fm-orange);
  box-shadow: 0 5px 14px rgba(185, 79, 34, 0.18);
  font-size: 14px;
  font-weight: 650;
}

.submit-btn:hover {
  background: var(--fm-orange-deep);
}

.submit-item {
  margin-top: 6px;
}

.form-footer {
  text-align: center;
  font-size: 12px;
  color: var(--fm-muted);
}

.form-footer a {
  margin-left: 4px;
  color: var(--fm-navy-700);
  text-decoration: none;
  font-weight: 650;
}

.form-footer a:hover {
  color: var(--fm-orange);
  text-decoration: underline;
  text-underline-offset: 4px;
}

.auth-footer {
  display: flex;
  justify-content: space-between;
  gap: 12px;
  color: var(--fm-muted);
  font-size: 11px;
}

@media (max-height: 940px) and (min-width: 821px) {
  .left-panel,
  .right-panel {
    min-height: calc(100svh - 36px);
    padding: 38px 46px;
  }

  .panel-copy {
    margin-top: 30px;
  }

  .panel-copy h2 {
    font-size: clamp(36px, 3.8vw, 52px);
  }

  .register-visual {
    min-height: 260px;
  }

  .auth-content h1 {
    margin-top: 18px;
  }
}

@media (max-width: 820px) {
  .register-container {
    padding: 0;
    display: block;
  }

  .register-shell {
    min-height: 100svh;
    display: block;
    border: 0;
    border-radius: 0;
    box-shadow: none;
  }

  .left-panel {
    grid-template-columns: 1fr;
    display: none;
  }

  .right-panel {
    min-height: 100svh;
    padding: 26px 22px;
  }

  .mobile-brand {
    display: inline-flex;
  }

  .auth-content {
    margin-block: 38px auto;
  }
}

@media (max-width: 520px) {
  .right-panel {
    padding: 22px 18px;
  }

  .auth-content h1 {
    font-size: 28px;
  }

  .password-row {
    grid-template-columns: 1fr;
    gap: 0;
  }
}
</style>
