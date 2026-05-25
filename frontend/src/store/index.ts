import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { login as loginApi, getProfile, getMenuTree } from '@/api/system'

export const useUserStore = defineStore('user', () => {
  const token = ref(localStorage.getItem('token') || '')
  const userInfo = ref<any>({})
  const menus = ref<any[]>([])
  const permissionCodes = ref<string[]>([])

  const isLoggedIn = computed(() => !!token.value)

  const setToken = (val: string) => {
    token.value = val
    localStorage.setItem('token', val)
  }

  const clearToken = () => {
    token.value = ''
    userInfo.value = {}
    menus.value = []
    permissionCodes.value = []
    localStorage.removeItem('token')
    localStorage.removeItem('refresh')
  }

  const login = async (data: { username: string; password: string }) => {
    const res: any = await loginApi(data)
    setToken(res.data.access)
    localStorage.setItem('refresh', res.data.refresh)
    await fetchUserInfo()
    await fetchMenus()
    return res
  }

  const fetchUserInfo = async () => {
    const res: any = await getProfile()
    userInfo.value = res.data
    permissionCodes.value = res.data.permission_codes || []
    return res
  }

  const fetchMenus = async () => {
    const res: any = await getMenuTree()
    menus.value = res.data || []
    return res
  }

  const logout = async () => {
    clearToken()
    // 重置路由标记
    window.dispatchEvent(new CustomEvent('resetRoutes'))
  }

  const hasPermission = (code: string) => {
    if (userInfo.value.is_superuser) return true
    return permissionCodes.value.includes(code)
  }

  return {
    token,
    userInfo,
    menus,
    permissionCodes,
    isLoggedIn,
    setToken,
    clearToken,
    login,
    fetchUserInfo,
    fetchMenus,
    logout,
    hasPermission,
  }
})
