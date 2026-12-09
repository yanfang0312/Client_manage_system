import { defineStore } from 'pinia'

import { fetchProfileApi, loginApi, logoutApi } from '@/api/auth'
import {
  clearAuthStorage,
  getStoredUser,
  getToken,
  setStoredUser,
  setToken,
} from '@/utils/auth'

/**
 * 兼容不同登录接口的返回结构：
 * - 本仓库后端：{ access_token, token_type, expires_in, user }
 * - 常见的驼峰 / 简化写法：{ accessToken, userInfo }、{ token }
 * - 外层再包一层 data：{ code: 0, data: { access_token, user } }
 */
function normalizeLoginPayload(payload) {
  if (typeof payload === 'string') {
    return { token: payload, user: null }
  }
  const root = payload || {}
  const data = root.data && typeof root.data === 'object' ? root.data : root
  const token = data.access_token || data.accessToken || data.token || ''
  const user = data.user || data.userInfo || data.profile || null
  return { token, user }
}

export const useUserStore = defineStore('user', {
  state: () => ({
    token: getToken(),
    user: getStoredUser(),
  }),

  getters: {
    isLoggedIn: (state) => Boolean(state.token),
    displayName: (state) =>
      state.user?.real_name || state.user?.realName || state.user?.name || state.user?.username || '客户经理',
    roleLabel: (state) => (state.user?.role === 'admin' ? '系统管理员' : '客户经理'),
    avatarText() {
      return this.displayName.slice(0, 1)
    },
  },

  actions: {
    async login(credentials) {
      const payload = await loginApi(credentials)
      const { token, user } = normalizeLoginPayload(payload)

      if (!token) {
        throw new Error('登录接口未返回访问令牌，请检查接口返回结构')
      }

      this.token = token
      this.user = user
      setToken(token)

      if (user) {
        setStoredUser(user)
      } else {
        // 接口只返回令牌时，再拉取一次当前用户信息
        try {
          await this.loadProfile()
        } catch {
          // 获取用户信息失败不阻塞登录，路由守卫会再次尝试
        }
      }

      return this.user
    },

    async loadProfile() {
      const user = await fetchProfileApi()
      this.user = user
      setStoredUser(user)
      return user
    },

    async logout() {
      try {
        await logoutApi()
      } catch {
        // 令牌已失效时也允许退出
      } finally {
        this.reset()
      }
    },

    reset() {
      this.token = ''
      this.user = null
      clearAuthStorage()
    },
  },
})
