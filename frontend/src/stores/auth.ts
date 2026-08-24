import { defineStore } from 'pinia'
import { ref } from 'vue'
import type { User,LoginResponse } from '../type/types'
import { login as loginApi, register as registerApi, getCurrentUser } from '../api/auth'

export const useAuthStore = defineStore('auth', () => {
  const user = ref<User | null>(null)
  const token = ref<string>(localStorage.getItem('token') || '')

  async function login(credentials: { username: string; password: string }) {
    const response:LoginResponse = await loginApi(credentials)
    token.value = response.access_token
    user.value = response.user
    localStorage.setItem('token', response.access_token)
    localStorage.setItem('user', JSON.stringify(response.user))
  }

  async function register(data: { username: string; email: string; password: string }) {
    const response = await registerApi(data)
    return response
  }

  async function fetchUser() {
    try {
      const userData = await getCurrentUser()
      user.value = userData
      localStorage.setItem('user', JSON.stringify(userData))
    } catch {
      logout()
    }
  }

  function logout() {
    user.value = null
    token.value = ''
    localStorage.removeItem('token')
    localStorage.removeItem('user')
  }

  function isLoggedIn() {
    return !!token.value
  }

  return {
    user,
    token,
    login,
    register,
    fetchUser,
    logout,
    isLoggedIn
  }
})