import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { loginApi, logoutApi, getProfileApi } from '@/api/auth'
import router from '@/router'

export const useUserStore = defineStore('user', () => {
  const token = ref(localStorage.getItem('token') || '')
  const userInfo = ref(JSON.parse(localStorage.getItem('userInfo') || '{}'))
  
  const isLoggedIn = computed(() => !!token.value)
  const permissions = computed(() => userInfo.value.permissions || [])
  
  function hasPermission(permissionName) {
    return permissions.value.includes(permissionName)
  }
  
  async function login(loginForm) {
    try {
      const res = await loginApi(loginForm)
      
      if (res.access_token) {
        token.value = res.access_token
        localStorage.setItem('token', res.access_token)
        
        if (res.user) {
          userInfo.value = res.user
          localStorage.setItem('userInfo', JSON.stringify(res.user))
        }
      }
      
      return res
    } catch (error) {
      throw error
    }
  }
  
  async function logout() {
    try {
      await logoutApi()
    } catch (error) {
      console.error('Logout error:', error)
    } finally {
      token.value = ''
      userInfo.value = {}
      localStorage.removeItem('token')
      localStorage.removeItem('userInfo')
      router.push('/login')
    }
  }
  
  async function getProfile() {
    try {
      const res = await getProfileApi()
      userInfo.value = res
      localStorage.setItem('userInfo', JSON.stringify(res))
      return res
    } catch (error) {
      throw error
    }
  }
  
  function updateUserInfo(info) {
    userInfo.value = { ...userInfo.value, ...info }
    localStorage.setItem('userInfo', JSON.stringify(userInfo.value))
  }
  
  return {
    token,
    userInfo,
    isLoggedIn,
    permissions,
    hasPermission,
    login,
    logout,
    getProfile,
    updateUserInfo
  }
})
