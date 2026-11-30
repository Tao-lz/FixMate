import { createApp } from 'vue'
import { createPinia } from 'pinia'
import App from './App.vue'
import router from './router'
import ElementPlus from 'element-plus'
import 'element-plus/dist/index.css'
import './style.css'


createApp(App)
  .use(createPinia()) // 必须在 router 前注册
  .use(router)
  .use(ElementPlus)
  .mount('#app')
  
