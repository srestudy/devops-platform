import { createRouter, createWebHistory } from 'vue-router'
import type { RouteRecordRaw } from 'vue-router'
import { useUserStore } from '@/store'

const routes: RouteRecordRaw[] = [
  {
    path: '/login',
    name: 'Login',
    component: () => import('@/views/login/index.vue'),
    meta: { public: true },
  },
  {
    path: '/',
    name: 'Layout',
    component: () => import('@/views/layout/index.vue'),
    redirect: '/dashboard',
    children: [
      {
        path: 'dashboard',
        name: 'Dashboard',
        component: () => import('@/views/dashboard/index.vue'),
        meta: { title: '首页', icon: 'HomeFilled' },
      },
    ],
  },
  {
    path: '/:pathMatch(.*)*',
    name: 'NotFound',
    component: () => import('@/views/404/index.vue'),
  },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

// 动态路由是否已添加（模块级别，全局共享）
let routesAdded = false

// 动态加载组件映射
const componentMap: Record<string, any> = {
  'system/user/index': () => import('@/views/system/user/index.vue'),
  'system/role/index': () => import('@/views/system/role/index.vue'),
  'system/menu/index': () => import('@/views/system/menu/index.vue'),
  'system/dept/index': () => import('@/views/system/dept/index.vue'),
  'system/log/index': () => import('@/views/system/log/index.vue'),
  'system/ip/index': () => import('@/views/system/ip/index.vue'),
  'cicd/server/index': () => import('@/views/jenkins/server/index.vue'),
  'cicd/code/index': () => import('@/views/repository/template/index.vue'),
  'cicd/script/index': () => import('@/views/repository/script/index.vue'),
  'cicd/job/index': () => import('@/views/cicd/job/index.vue'),
  'cicd/build/index': () => import('@/views/cicd/build/index.vue'),
  'cmdb/app/index': () => import('@/views/cmdb/app/index.vue'),
  'cmdb/env/index': () => import('@/views/cmdb/env/index.vue'),
  'cmdb/host/index': () => import('@/views/cmdb/host/index.vue'),
  'cmdb/business-line/index': () => import('@/views/cmdb/business-line/index.vue'),
  'cmdb/product/index': () => import('@/views/cmdb/product/index.vue'),
  'cmdb/app-config/index': () => import('@/views/cmdb/app-config/index.vue'),
  'cmdb/app-detail/index': () => import('@/views/cmdb/app-detail/index.vue'),
  'cmdb/app-host-mapping/index': () => import('@/views/cmdb/app-host-mapping/index.vue'),
  'cmdb/app-topology/index': () => import('@/views/cmdb/app-topology/index.vue'),
  'deploy/release/index': () => import('@/views/deploy/release/index.vue'),
  'alert/channel/index': () => import('@/views/alert/channel/index.vue'),
  'alert/rule/index': () => import('@/views/alert/rule/index.vue'),
  'alert/history/index': () => import('@/views/alert/history/index.vue'),
  'quality/sonar-project/index': () => import('@/views/quality/sonar-project/index.vue'),
  'quality/report/index': () => import('@/views/quality/report/index.vue'),
  'cost/overview/index': () => import('@/views/cost/overview/index.vue'),
  'cost/account/index': () => import('@/views/cost/account/index.vue'),
  'cost/resource/index': () => import('@/views/cost/resource/index.vue'),
  'cost/bill/index': () => import('@/views/cost/bill/index.vue'),
  'cost/budget/index': () => import('@/views/cost/budget/index.vue'),
}

// 规范化路径，确保有前导 /
function normalizePath(path: string): string {
  if (!path) return ''
  return path.startsWith('/') ? path : `/${path}`
}

// 从组件路径中提取 key（移除可能的 /views/ 前缀）
function getComponentKey(component: string): string {
  if (!component) return ''
  // 移除 leading slash 和 views/ 前缀
  return component.replace(/^\//, '').replace(/^views\//, '')
}

// 将菜单转换为路由，添加到 Layout 的子路由中
function generateRoutesFromMenu(menus: any[]): RouteRecordRaw[] {
  const result: RouteRecordRaw[] = []
  
  menus.forEach((menu) => {
    const menuPath = normalizePath(menu.path)
    const menuComponent = getComponentKey(menu.component)
    
    // 处理子菜单
    if (menu.children && menu.children.length > 0) {
      menu.children.forEach((child: any) => {
        const childComp = getComponentKey(child.component)
        
        if (childComp && componentMap[childComp]) {
          const childPath = normalizePath(child.path)
          const routePath = childPath === '/' ? '' : childPath.replace(/^\//, '')
          
          result.push({
            path: routePath,
            name: child.code,
            component: componentMap[childComp],
            meta: { title: child.meta?.title, icon: child.meta?.icon },
          })
        }
      })
    }
    
    // 如果菜单自己有 component，也添加为独立路由
    if (menuComponent && componentMap[menuComponent]) {
      result.push({
        path: menuPath === '/' ? '' : menuPath.replace(/^\//, ''),
        name: menu.code,
        component: componentMap[menuComponent],
        meta: { title: menu.meta?.title, icon: menu.meta?.icon },
      })
    }
  })
  
  return result
}

// 添加动态路由
async function addDynamicRoutes() {
  const userStore = useUserStore()
  
  if (userStore.menus.length === 0) {
    await userStore.fetchMenus()
  }
  
  if (userStore.menus.length > 0) {
    const dynamicRoutes = generateRoutesFromMenu(userStore.menus)
    console.log('[路由] 生成动态路由:', dynamicRoutes.map(r => ({ path: r.path, name: r.name })))
    dynamicRoutes.forEach((route) => {
      router.addRoute('Layout', route)
    })
    routesAdded = true
    console.log('[路由] 路由已添加，当前子路由:', router.getRoutes().find(r => r.name === 'Layout')?.children?.map(r => r.path))
  }
}

// 检查路由是否存在
function routeExists(path: string): boolean {
  try {
    // 规范化路径（移除前导斜杠用于比较）
    const normalizedPath = path.replace(/^\//, '')
    const routes = router.getRoutes()
    const layoutRoute = routes.find(r => r.name === 'Layout')
    if (!layoutRoute || !layoutRoute.children) return false
    
    // 遍历所有 Layout 的子路由
    for (const child of layoutRoute.children) {
      const childPath = child.path.replace(/^\//, '')
      if (childPath === normalizedPath || child.path === path) {
        return true
      }
      // 检查嵌套的子路由
      if ((child as any).children) {
        for (const grandchild of (child as any).children) {
          const grandchildPath = grandchild.path.replace(/^\//, '')
          if (grandchildPath === normalizedPath || grandchild.path === path) {
            return true
          }
        }
      }
    }
    return false
  } catch {
    return false
  }
}

router.beforeEach(async (to, from, next) => {
  const userStore = useUserStore()
  
  // 公开路由直接放行
  if (to.meta.public) {
    next()
    return
  }
  
  // 未登录跳转到登录页
  if (!userStore.isLoggedIn) {
    next('/login')
    return
  }
  
  // 确保动态路由已加载
  if (!routesAdded) {
    await addDynamicRoutes()
  }
  
  next()
})

// 监听退出登录事件，重置路由标记
window.addEventListener('resetRoutes', () => {
  routesAdded = false
})

export default router
export { addDynamicRoutes }
