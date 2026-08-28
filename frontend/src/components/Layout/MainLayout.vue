<template>
<el-container class="app-layout">
    <el-aside width="220px" class="sidebar">
        <div class="logo">
            <div class="logo-icon">+</div>
            <span>技术文档助手</span>
        </div>

        <el-menu router
        :default-active="route.path"
        class="menu" >

        <el-menu-item index="/chat">智能问答</el-menu-item>
        <el-menu-item index="/knowledge-bases">知识库管理</el-menu-item>

        </el-menu>
    </el-aside>

    <el-container>
        <el-header class="header">
            <strong class="header-title">{{ pageTitle }}</strong>

            <div class="user-area">
                <span class="user-name">
                    {{ authStore.user?.username ?? '用户' }}
                </span>
                <el-button link class="logout-btn" @click="handleLogout">
                    退出登录
                </el-button>
            </div>
        </el-header>
        <el-main class="main-content">
            <RouterView />
        </el-main>
    </el-container>
</el-container>
</template>

<script setup lang="ts">
import { computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useAuthStore } from '../../stores/auth'

const route = useRoute()
const router = useRouter()
const authStore = useAuthStore()

const pageTitle = computed(() => {
    return route.path === '/knowledge-bases' ? '知识库管理' : '智能问答'
})

function handleLogout() {
    authStore.logout()
    setTimeout(() => {
        router.replace('/login')
    }, 0);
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
  min-height: 100vh;
}

.sidebar {
  background: #ffffff;
  border-right: 1px solid #e5e7eb;
}

.logo {
  height: 64px;
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 0 20px;
  border-bottom: 1px solid #e5e7eb;
}

.logo-icon {
  width: 32px;
  height: 32px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: #1f2937;
  color: #ffffff;
  font-size: 20px;
  font-weight: 600;
  border-radius: 8px;
}

.logo span {
  font-size: 16px;
  font-weight: 600;
  color: #1f2937;
  letter-spacing: 0.5px;
}

.menu {
  border-right: none;
  background: transparent;
  padding: 12px 10px;
}

.menu :deep(.el-menu-item) {
  color: #6b7280;
  border-radius: 10px;
  margin: 4px 0;
  font-weight: 500;
}

.menu :deep(.el-menu-item:hover) {
  background: #f3f4f6;
  color: #1f2937;
}

.menu :deep(.el-menu-item.is-active) {
  background: #f3f4f6;
  color: #1f2937;
  font-weight: 600;
}

.header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  background: #ffffff;
  border-bottom: 1px solid #e5e7eb;
}

.header-title {
  font-size: 17px;
  color: #1f2937;
}

.user-area {
  display: flex;
  align-items: center;
  gap: 16px;
}

.user-name {
  font-size: 14px;
  color: #6b7280;
}

.logout-btn {
  color: #1f2937;
  font-weight: 500;
}

.main-content {
  background: #f9fafb;
  padding: 24px;
}
</style>