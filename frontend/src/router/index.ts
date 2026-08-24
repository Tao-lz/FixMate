import { createRouter, createWebHistory } from 'vue-router'
import { useAuthStore } from '../stores/auth'

const routes = [
    {
        path:'/login',
        name:'Login',
        component:() => import('../components/Auth/Login.vue')
    },
    {
        path:'/register',
        name:'register',
        component:() => import('../components/Auth/Register.vue')
    },
    {
        path:'/',
        component:() => import('../components/Layout/MainLayout.vue'),
        redirect:'/chat',
        meta:{requiresAuth:true},/* 需要登录才能访问 */
        children:[
            {
                path:'chat',/* 加/代表绝对路径，不会拼接在父路径后面 */
                name:'Chat',
                component:() => import('../components/Chat/ChatRoom.vue')
            },
            {
                path:'knowledge-bases',
                name:'knowledgeBases',
                component:() => import('../components/KnowledgeBase/KBList.vue')
            }
        ]
    },
    /* 所有未匹配的路由都跳转到登录页 */
    {
        path:'/:pathMatch(.*)*',
        redirect:'/login'
    }
]

// 把路由模式、路由规则传入，生成唯一的路由实例 router
const router = createRouter({
    history:createWebHistory(),
    routes
})

// 全局前置路由守卫(to:要访问的路由,from:从哪个路由跳转过来,next:是否放行)
router.beforeEach((to,_from,next) => {
    const authStore = useAuthStore()
    const logged = authStore.isLoggedIn()
    
    if (to.path === '/login' || to.path === '/register') {
        if (logged) {
            next('/chat')
        } else {
            next()
        }
        return /* 阻止后续守卫执行，防止死循环 */
    }
    if (to.meta.requiresAuth && !logged) {
        next('/login')
    } else {
        next()
    }
})

export default router
