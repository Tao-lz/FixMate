<template>
  <div class="login-container">
    <div class="login-shell">
      <section class="brand-stage" aria-label="FixMate 产品介绍">
        <a class="brand" href="/login" aria-label="FixMate 登录页">
          <span class="brand-mark">F</span>
          <span class="brand-copy">
            <strong>FixMate</strong>
            <small>FIELD KNOWLEDGE</small>
          </span>
        </a>

        <div class="stage-copy">
          <h1>查手册，排故障，<br><em>追溯每一条依据。</em></h1>
          <p>围绕设备型号、固件版本和手册修订，把分散的售后资料变成可验证的现场答案。</p>
        </div>

        <div class="assistant-stage">
          <div class="assistant-label">
            <span class="signal-dot"></span>
            <span>DIAGNOSTIC ASSISTANT</span>
            <span>READY</span>
          </div>
          <LoginCharacterPanel :focused-field="focusedField" />
          <div class="assistant-caption">
            <strong>{{ helperCaption }}</strong>
            <span>输入账号与密码后继续</span>
          </div>
        </div>

        <div class="stage-facts">
          <span><b>版本感知</b>先锁定设备资料上下文</span>
          <span><b>来源可核</b>回答保留文档引用</span>
          <span><b>现场节奏</b>为快速排障而设计</span>
        </div>
      </section>

      <main class="auth-stage">
        <div class="auth-content">
          <div class="auth-mobile-brand">
            <span class="brand-mark">F</span>
            <span>FixMate</span>
          </div>

          <div class="auth-status">
            <span class="signal-dot"></span>
            内部知识工作台
          </div>

          <h2>登录 FixMate</h2>
          <p class="auth-intro">进入设备售后知识库，继续处理现场技术问题。</p>

          <el-form
            :model="form"
            :rules="rules"
            ref="formRef"
            class="login-form"
            label-position="top"
            @submit.prevent
          >
            <el-form-item label="账号" prop="username">
              <el-input
                v-model="form.username"
                placeholder="输入用户名"
                size="large"
                autocomplete="username"
                @focus="onFocus('username')"
                @blur="onBlur"
                @keyup.enter="handleLogin"
              >
                <template #prefix>
                  <el-icon><User /></el-icon>
                </template>
              </el-input>
            </el-form-item>

            <el-form-item label="密码" prop="password">
              <el-input
                v-model="form.password"
                type="password"
                placeholder="输入登录密码"
                size="large"
                show-password
                autocomplete="current-password"
                @focus="onFocus('password')"
                @blur="onBlur"
                @keyup.enter="handleLogin"
              >
                <template #prefix>
                  <el-icon><Lock /></el-icon>
                </template>
              </el-input>
            </el-form-item>

            <el-form-item class="submit-item">
              <el-button
                type="primary"
                size="large"
                :loading="loading"
                class="submit-btn"
                @click="handleLogin"
              >
                <span>进入工作台</span>
                <el-icon v-if="!loading"><ArrowRight /></el-icon>
              </el-button>
            </el-form-item>

            <div class="form-footer">
              <span>还没有账号？</span>
              <router-link to="/register">立即注册</router-link>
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
import { computed, ref, reactive } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, type FormInstance, type FormRules } from 'element-plus'
import { ArrowRight, Lock, User } from '@element-plus/icons-vue'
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

const helperCaption = computed(() => {
  if (focusedField.value === 'password') return '放心输入，密码不会显示。'
  if (focusedField.value === 'username') return '正在等待你的工作账号。'
  return '今天要处理哪台设备？'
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
  if (loading.value) return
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
  --el-color-primary: var(--fm-orange);
  --el-color-primary-light-3: #d27750;
  --el-color-primary-light-5: #e5a98f;
  --el-color-primary-light-7: #f0cdbc;
  --el-color-primary-light-8: #f6ded2;
  --el-color-primary-light-9: #fcf0e9;
  --el-color-primary-dark-2: var(--fm-orange-deep);
  width: 100%;
  min-height: 100svh;
  padding: 18px;
  display: grid;
  place-items: center;
  background: var(--fm-paper);
}

.login-shell {
  width: min(1390px, 100%);
  min-height: min(880px, calc(100svh - 36px));
  display: grid;
  grid-template-columns: minmax(0, 1.12fr) minmax(420px, 0.88fr);
  overflow: hidden;
  background: var(--fm-surface);
  border: 1px solid #cbd1ca;
  border-radius: 16px;
  box-shadow: 0 24px 70px rgba(22, 44, 53, 0.12);
}

.brand-stage {
  position: relative;
  min-height: 820px;
  padding: clamp(34px, 5vw, 64px);
  display: flex;
  flex-direction: column;
  overflow: hidden;
  color: #f2f6f4;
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
  border: 1px solid rgba(239, 247, 244, 0.72);
  border-radius: 8px;
  color: #f7faf8;
  font-family: Bahnschrift, "Microsoft YaHei UI", sans-serif;
  font-size: 21px;
  font-weight: 600;
}

.brand-copy {
  display: grid;
  gap: 1px;
}

.brand-copy strong {
  font-size: 17px;
  letter-spacing: 0.02em;
}

.brand-copy small {
  color: #c7d7dc;
  font-family: Bahnschrift, "Aptos", sans-serif;
  font-size: 11px;
  letter-spacing: 0.12em;
}

.stage-copy {
  position: relative;
  z-index: 1;
  max-width: 620px;
  margin-top: clamp(48px, 7vh, 78px);
}

.stage-copy h1 {
  margin: 0;
  font-size: clamp(42px, 4.5vw, 66px);
  line-height: 1.12;
  letter-spacing: -0.035em;
  font-weight: 650;
  text-wrap: balance;
}

.stage-copy h1 em {
  color: #f1a67c;
  font-style: normal;
}

.stage-copy p {
  max-width: 560px;
  margin: 22px 0 0;
  color: #e1e9eb;
  font-size: 16px;
  line-height: 1.75;
}

.assistant-stage {
  position: relative;
  width: min(620px, 100%);
  min-height: 400px;
  margin-top: auto;
  padding: 14px 18px 18px;
  display: flex;
  align-items: flex-end;
  justify-content: center;
  overflow: hidden;
  color: var(--fm-ink);
  background: #ebece5;
  border: 1px solid rgba(255, 255, 255, 0.28);
  border-radius: 12px;
  box-shadow: 0 22px 48px rgba(3, 17, 25, 0.22);
  transform: rotate(-0.45deg);
}

.assistant-stage :deep(.character-panel) {
  transform: scale(0.78);
  transform-origin: bottom center;
  margin-bottom: -48px;
}

.assistant-label {
  position: absolute;
  left: 16px;
  right: 16px;
  top: 14px;
  display: flex;
  align-items: center;
  gap: 8px;
  color: #5c6e72;
  font-family: Bahnschrift, "Microsoft YaHei UI", sans-serif;
  font-size: 11px;
  letter-spacing: 0.08em;
}

.assistant-label span:last-child {
  margin-left: auto;
  padding: 4px 7px;
  color: var(--fm-green);
  background: var(--fm-green-soft);
  border-radius: 4px;
  font-size: 11px;
}

.signal-dot {
  width: 7px;
  height: 7px;
  flex: 0 0 7px;
  border-radius: 50%;
  background: var(--fm-green);
  box-shadow: 0 0 0 4px rgba(52, 121, 94, 0.1);
}

.assistant-caption {
  position: absolute;
  right: 18px;
  bottom: 18px;
  max-width: 220px;
  padding: 11px 13px;
  color: #30474d;
  background: var(--fm-surface);
  border: 1px solid #d7ddd6;
  border-radius: 8px;
  box-shadow: 0 8px 20px rgba(22, 44, 53, 0.08);
}

.assistant-caption strong,
.assistant-caption span {
  display: block;
}

.assistant-caption strong {
  font-size: 12px;
}

.assistant-caption span {
  margin-top: 4px;
  color: var(--fm-muted);
  font-size: 11px;
}

.stage-facts {
  width: min(620px, 100%);
  margin-top: 30px;
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  border-top: 1px solid rgba(255, 255, 255, 0.16);
}

.stage-facts span {
  padding: 18px 18px 0 0;
  color: #d2dfe2;
  font-size: 11px;
  line-height: 1.55;
}

.stage-facts span + span {
  padding-left: 18px;
  border-left: 1px solid rgba(255, 255, 255, 0.13);
}

.stage-facts b {
  display: block;
  margin-bottom: 4px;
  color: #fff;
  font-size: 11px;
}

.auth-stage {
  position: relative;
  min-height: 820px;
  padding: clamp(34px, 5vw, 62px);
  display: flex;
  flex-direction: column;
  background: var(--fm-paper-bright);
}

.auth-content {
  width: min(400px, 100%);
  margin: auto;
}

.auth-mobile-brand {
  display: none;
  align-items: center;
  gap: 10px;
  margin-bottom: 42px;
  color: var(--fm-navy-900);
  font-size: 18px;
  font-weight: 700;
}

.auth-mobile-brand .brand-mark {
  color: var(--fm-navy-900);
  border-color: var(--fm-line-strong);
}

.auth-status {
  display: flex;
  align-items: center;
  gap: 9px;
  color: var(--fm-muted);
  font-size: 11px;
}

.auth-content h2 {
  margin: 28px 0 0;
  color: var(--fm-ink);
  font-size: 32px;
  line-height: 1.25;
  letter-spacing: -0.03em;
}

.auth-intro {
  margin: 10px 0 0;
  color: var(--fm-muted);
  line-height: 1.7;
}

.login-form {
  margin-top: 34px;
}

.login-form :deep(.el-form-item) {
  margin-bottom: 20px;
}

.login-form :deep(.el-form-item__label) {
  padding-bottom: 7px;
  color: var(--fm-ink);
  font-size: 12px;
  font-weight: 650;
  line-height: 1.5;
}

.login-form :deep(.el-input__wrapper) {
  min-height: 48px;
  padding: 0 13px;
  background: var(--fm-surface);
  border-radius: 8px;
  box-shadow: 0 0 0 1px var(--fm-line-strong) inset;
  transition:
    box-shadow 160ms var(--fm-ease),
    background-color 160ms var(--fm-ease);
}

.login-form :deep(.el-input__wrapper.is-focus) {
  box-shadow:
    0 0 0 1px var(--fm-navy-700) inset,
    0 0 0 3px rgba(40, 82, 108, 0.1);
}

.login-form :deep(.el-input__inner) {
  color: var(--fm-ink);
}

.login-form :deep(.el-input__inner::placeholder) {
  color: #63757a;
}

.login-form :deep(.el-input__prefix-inner) {
  color: #718184;
}

.submit-btn {
  width: 100%;
  height: 50px;
  margin-top: 2px;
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

.submit-btn :deep(.el-icon) {
  margin-left: 6px;
}

.submit-item {
  margin-top: 6px;
}

.form-footer {
  margin-top: -3px;
  text-align: center;
  font-size: 12px;
  color: var(--fm-muted);
}

.form-footer a {
  margin-left: 4px;
  color: var(--fm-navy-700);
  font-weight: 650;
  text-decoration: none;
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
  line-height: 1.6;
}

@media (max-width: 980px) {
  .login-shell {
    grid-template-columns: minmax(0, 1fr) minmax(380px, 0.92fr);
  }

  .assistant-stage {
    min-height: 350px;
  }

  .stage-facts {
    grid-template-columns: 1fr;
  }

  .stage-facts span {
    padding: 10px 0;
  }

  .stage-facts span + span {
    padding-left: 0;
    border-left: 0;
    border-top: 1px solid rgba(255, 255, 255, 0.12);
  }
}

@media (max-width: 820px) {
  .login-container {
    padding: 0;
    display: block;
  }

  .login-shell {
    min-height: 100svh;
    display: block;
    border: 0;
    border-radius: 0;
    box-shadow: none;
  }

  .brand-stage {
    display: none;
  }

  .auth-stage {
    min-height: 100svh;
    padding: 28px 22px;
  }

  .auth-mobile-brand {
    display: inline-flex;
  }

  .auth-content {
    margin-block: 52px auto;
  }
}

@media (max-height: 940px) and (min-width: 821px) {
  .brand-stage,
  .auth-stage {
    min-height: calc(100svh - 36px);
    padding: 40px 48px;
  }

  .stage-copy {
    margin-top: 34px;
  }

  .stage-copy h1 {
    font-size: clamp(38px, 4vw, 56px);
  }

  .stage-copy p {
    margin-top: 14px;
    font-size: 14px;
  }

  .assistant-stage {
    min-height: 300px;
    margin-top: 24px;
  }

  .assistant-stage :deep(.character-panel) {
    transform: scale(0.64);
    margin-bottom: -92px;
  }

  .stage-facts {
    margin-top: 20px;
  }

  .stage-facts span {
    padding-top: 12px;
  }

  .auth-content h2 {
    margin-top: 20px;
  }

  .login-form {
    margin-top: 28px;
  }
}

@media (max-width: 480px) {
  .auth-stage {
    padding: 22px 18px;
  }

  .auth-mobile-brand {
    margin-bottom: 30px;
  }

  .auth-content h2 {
    margin-top: 20px;
    font-size: 28px;
  }

  .login-form {
    margin-top: 28px;
  }
}
</style>
