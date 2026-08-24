<template>
<el-container class="app-layout">
    <el-aside width="220px" class="sidebar">
        <div class="logo">
            技术文档助手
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
            <strong>{{ pageTitle }}</strong>

            <div class="user-area">
                <span>
                    {{ authStore.user?.username ?? '用户' }} <!-- 当左侧值是 null / undefined，就使用右侧默认值 '用户'； -->
                </span>
                <el-button link type="primary" @click="handleLogout">
                    退出登录
                </el-button>
            </div>
        </el-header>
        <el-main class="main-content">
            <RouterView /><!-- 路由出口，根据当前路由渲染对应的组件内容 -->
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
        router.replace('/login')/* 替换当前历史记录，不新增历史。跳转后，浏览器回退按钮回不到跳转前页面。 */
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
  height: 60px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 18px;
  font-weight: 600;
  color: #409eff;
  border-bottom: 1px solid #e5e7eb;
}

.menu {
  border-right: none;
}

.header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  background: #ffffff;
  border-bottom: 1px solid #e5e7eb;
}

.user-area {
  display: flex;
  align-items: center;
  gap: 12px;
}

.main-content {
  background: #f5f7fa;
}
</style>