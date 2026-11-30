<template>
  <el-container class="app-layout" @keydown.esc="asideOpen = false">
    <div
      v-if="asideOpen"
      class="mobile-scrim"
      @click="asideOpen = false"
    ></div>

    <el-aside
      width="232px"
      class="sidebar"
      :class="{ 'is-open': asideOpen }"
    >
      <div class="logo">
        <div class="logo-icon">F</div>
        <div class="logo-copy">
          <span>FixMate</span>
          <small>FIELD KNOWLEDGE</small>
        </div>
      </div>

      <div class="sidebar-label">工作区</div>
      <el-menu
        router
        :default-active="route.path"
        class="menu"
        @select="asideOpen = false"
      >
        <el-menu-item index="/chat">
          <el-icon><ChatDotRound /></el-icon>
          <span>现场问答</span>
        </el-menu-item>
        <el-menu-item index="/knowledge-bases">
          <el-icon><Files /></el-icon>
          <span>设备资料库</span>
        </el-menu-item>
      </el-menu>

      <div class="sidebar-note">
        <span class="status-dot"></span>
        <div>
          <strong>知识服务已连接</strong>
          <span>引用、反馈与资料版本同步</span>
        </div>
      </div>

      <div class="sidebar-profile">
        <span class="profile-avatar">{{ userInitial }}</span>
        <div class="profile-copy">
          <strong>{{ authStore.user?.username ?? '用户' }}</strong>
          <span>售后服务工程师</span>
        </div>
        <el-tooltip content="退出登录" placement="top">
          <button
            class="logout-button"
            type="button"
            aria-label="退出登录"
            @click="handleLogout"
          >
            <el-icon><SwitchButton /></el-icon>
          </button>
        </el-tooltip>
      </div>
    </el-aside>

    <el-container class="content-shell">
      <el-header class="header">
        <button
          class="mobile-nav-button"
          type="button"
          aria-label="打开导航"
          :aria-expanded="asideOpen"
          @click="asideOpen = !asideOpen"
        >
          <el-icon><Operation /></el-icon>
        </button>

        <div class="header-copy">
          <strong class="header-title">{{ pageTitle }}</strong>
          <span>{{ pageSubtitle }}</span>
        </div>

        <div class="header-context">
          <span class="context-chip">
            <i></i>
            设备知识在线
          </span>
          <span class="header-divider"></span>
          <span class="user-name">
            {{ authStore.user?.username ?? '用户' }}
          </span>
          <span class="header-avatar">{{ userInitial }}</span>
        </div>
      </el-header>

      <el-main class="main-content">
        <RouterView />
      </el-main>
    </el-container>
  </el-container>
</template>

<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import {
  ChatDotRound,
  Files,
  Operation,
  SwitchButton
} from '@element-plus/icons-vue'
import { useAuthStore } from '../../stores/auth'

const route = useRoute()
const router = useRouter()
const authStore = useAuthStore()
const asideOpen = ref(false)

const pageTitle = computed(() => {
  return route.path === '/knowledge-bases' ? '设备资料库' : '现场问答'
})

const pageSubtitle = computed(() => {
  return route.path === '/knowledge-bases'
    ? '按设备型号、固件和手册版本维护售后资料'
    : '查手册、排故障、追溯每一条依据'
})

const userInitial = computed(() => {
  return (authStore.user?.username ?? '用户').slice(0, 1).toUpperCase()
})

function handleLogout() {
  authStore.logout()
  setTimeout(() => {
    router.replace('/login')
  }, 0)
}

onMounted(async () => {
  if (authStore.isLoggedIn() && !authStore.user) {
    await authStore.fetchUser()
  }

  if (!authStore.isLoggedIn()) {
    router.replace('/login')
  }
})
</script>

<style scoped>
.app-layout {
  height: 100svh;
  min-height: 620px;
  overflow: hidden;
  color: var(--fm-ink);
  background: var(--fm-paper);
}

.sidebar {
  position: relative;
  z-index: 30;
  min-height: 0;
  display: flex;
  flex-direction: column;
  color: #f3f7f5;
  background: var(--fm-navy-900);
  border-right: 1px solid rgba(255, 255, 255, 0.08);
}

.logo {
  height: 72px;
  flex: 0 0 72px;
  display: flex;
  align-items: center;
  gap: 11px;
  padding: 0 20px;
  border-bottom: 1px solid rgba(255, 255, 255, 0.1);
}

.logo-icon {
  width: 34px;
  height: 34px;
  flex: 0 0 34px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: var(--fm-navy-900);
  background: #f2f3ec;
  font-family: Bahnschrift, "Microsoft YaHei UI", sans-serif;
  font-size: 21px;
  font-weight: 600;
  border-radius: 8px;
}

.logo span {
  font-size: 17px;
  font-weight: 700;
  color: #ffffff;
  letter-spacing: 0.02em;
}

.logo-copy {
  display: flex;
  flex-direction: column;
  gap: 1px;
}

.logo-copy small {
  color: #bdcfd4;
  font-family: Bahnschrift, "Aptos", sans-serif;
  font-size: 11px;
  font-weight: 400;
  letter-spacing: 0.12em;
}

.sidebar-label {
  padding: 23px 22px 8px;
  color: #aec1c7;
  font-size: 11px;
  font-weight: 650;
}

.menu {
  flex: 0 0 auto;
  border-right: none;
  background: transparent;
  padding: 0 12px;
}

.menu :deep(.el-menu-item) {
  height: 44px;
  margin: 4px 0;
  padding: 0 13px !important;
  color: #cbd9dd;
  border-radius: 7px;
  font-size: 13px;
  font-weight: 550;
}

.menu :deep(.el-menu-item:hover) {
  color: #ffffff;
  background: rgba(255, 255, 255, 0.08);
}

.menu :deep(.el-menu-item.is-active) {
  color: #ffffff;
  background: rgba(255, 255, 255, 0.1);
  box-shadow: inset 3px 0 0 var(--fm-orange);
  font-weight: 650;
}

.menu :deep(.el-icon) {
  margin-right: 10px;
  font-size: 17px;
}

.sidebar-note {
  margin: auto 20px 18px;
  padding: 14px;
  display: flex;
  align-items: flex-start;
  gap: 10px;
  background: rgba(255, 255, 255, 0.06);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 8px;
}

.status-dot {
  width: 7px;
  height: 7px;
  flex: 0 0 7px;
  margin-top: 5px;
  background: #74bd99;
  border-radius: 50%;
  box-shadow: 0 0 0 4px rgba(116, 189, 153, 0.1);
}

.sidebar-note strong,
.sidebar-note span {
  display: block;
}

.sidebar-note strong {
  color: #f5f8f6;
  font-size: 11px;
}

.sidebar-note span {
  margin-top: 5px;
  color: #aec1c7;
  font-size: 11px;
  line-height: 1.55;
}

.sidebar-profile {
  min-height: 68px;
  padding: 13px 16px;
  display: flex;
  align-items: center;
  gap: 10px;
  border-top: 1px solid rgba(255, 255, 255, 0.1);
}

.profile-avatar,
.header-avatar {
  display: grid;
  place-items: center;
  color: var(--fm-navy-900);
  background: #e7e8df;
  border-radius: 50%;
  font-size: 12px;
  font-weight: 700;
}

.profile-avatar {
  width: 34px;
  height: 34px;
}

.profile-copy {
  min-width: 0;
  flex: 1;
}

.profile-copy strong,
.profile-copy span {
  display: block;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.profile-copy strong {
  color: #f8faf8;
  font-size: 11px;
}

.profile-copy span {
  margin-top: 3px;
  color: #aec1c7;
  font-size: 11px;
}

.logout-button,
.mobile-nav-button {
  width: 34px;
  height: 34px;
  padding: 0;
  display: grid;
  place-items: center;
  border: 0;
  border-radius: 6px;
  cursor: pointer;
}

.logout-button {
  color: #dce7e9;
  background: transparent;
}

.logout-button:hover {
  color: #fff;
  background: rgba(255, 255, 255, 0.09);
}

.content-shell {
  min-width: 0;
  min-height: 0;
}

.header {
  height: 68px;
  flex: 0 0 68px;
  padding: 0 24px;
  display: flex;
  align-items: center;
  gap: 14px;
  background: var(--fm-paper-bright);
  border-bottom: 1px solid var(--fm-line);
}

.header-copy {
  min-width: 0;
}

.header-copy strong,
.header-copy span {
  display: block;
}

.header-title {
  font-size: 17px;
  line-height: 1.3;
  color: var(--fm-ink);
}

.header-copy span {
  margin-top: 3px;
  color: var(--fm-muted);
  font-size: 11px;
}

.header-context {
  margin-left: auto;
  display: flex;
  align-items: center;
  gap: 11px;
}

.context-chip {
  display: inline-flex;
  align-items: center;
  gap: 7px;
  padding: 7px 9px;
  color: #3d6357;
  background: var(--fm-green-soft);
  border-radius: 5px;
  font-size: 11px;
  white-space: nowrap;
}

.context-chip i {
  width: 6px;
  height: 6px;
  background: var(--fm-green);
  border-radius: 50%;
}

.header-divider {
  width: 1px;
  height: 22px;
  background: var(--fm-line);
}

.user-area {
  display: flex;
  align-items: center;
  gap: 10px;
}

.user-name {
  max-width: 120px;
  overflow: hidden;
  color: var(--fm-ink-soft);
  font-size: 11px;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.header-avatar {
  width: 32px;
  height: 32px;
}

.main-content {
  min-height: 0;
  padding: 20px 22px;
  overflow: auto;
  background: var(--fm-paper);
}

.mobile-nav-button,
.mobile-scrim {
  display: none;
}

@media (max-width: 820px) {
  .app-layout {
    min-height: 100svh;
  }

  .sidebar {
    position: fixed;
    inset: 0 auto 0 0;
    width: min(286px, 86vw) !important;
    max-width: min(286px, 86vw);
    box-shadow: 18px 0 48px rgba(12, 35, 52, 0.2);
    transform: translateX(-104%);
    transition: transform 200ms var(--fm-ease);
  }

  .sidebar.is-open {
    transform: translateX(0);
  }

  .mobile-scrim {
    position: fixed;
    z-index: 29;
    inset: 0;
    display: block;
    background: rgba(12, 35, 52, 0.33);
  }

  .mobile-nav-button {
    display: grid;
    flex: 0 0 34px;
    color: var(--fm-ink);
    background: var(--fm-surface);
    border: 1px solid var(--fm-line);
  }

  .mobile-nav-button:hover {
    border-color: var(--fm-line-strong);
  }

  .header {
    height: 62px;
    flex-basis: 62px;
    padding: 0 13px;
  }

  .main-content {
    padding: 14px 13px 18px;
  }

  .context-chip,
  .header-divider,
  .user-name {
    display: none;
  }
}

@media (max-width: 480px) {
  .header-copy span {
    display: none;
  }

  .header-title {
    font-size: 16px;
  }

  .header-context {
    gap: 7px;
  }
}
</style>
