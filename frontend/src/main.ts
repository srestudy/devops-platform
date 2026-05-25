import { createApp } from 'vue'
import { createPinia } from 'pinia'
import ElementPlus from 'element-plus'
import * as ElementPlusIconsVue from '@element-plus/icons-vue'
import 'element-plus/dist/index.css'
import './style.css'

import App from './App.vue'
import router from './router'
import { useUserStore } from '@/store'

const app = createApp(App)

// 注册所有 Element Plus 图标
for (const [key, component] of Object.entries(ElementPlusIconsVue)) {
  app.component(key, component)
}

const pinia = createPinia()
app.use(pinia)

// 初始化用户状态（加载菜单等）
const userStore = useUserStore()
if (userStore.isLoggedIn) {
  // 确保菜单和用户信息加载完成后再挂载应用
  await Promise.all([userStore.fetchMenus(), userStore.fetchUserInfo()])
  // 预先加载动态路由
  const { addDynamicRoutes } = await import('./router')
  await addDynamicRoutes()
}

app.use(router)
app.use(ElementPlus)

app.mount('#app')
