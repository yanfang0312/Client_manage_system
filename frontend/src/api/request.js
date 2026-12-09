import axios from 'axios'
import { ElMessage } from 'element-plus'

import { clearAuthStorage, getToken } from '@/utils/auth'

const request = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || '/api/v1',
  timeout: 15000,
})

let lastErrorMessage = ''
let lastErrorTime = 0

/** 同一时刻只弹一次错误提示，避免并发请求刷屏 */
function notifyError(message) {
  const now = Date.now()
  if (message === lastErrorMessage && now - lastErrorTime < 1200) return
  lastErrorMessage = message
  lastErrorTime = now
  ElMessage.closeAll()
  ElMessage.error(message)
}

// 请求拦截：自动带上登录令牌
request.interceptors.request.use((config) => {
  const token = getToken()
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

// 响应拦截：统一解开 { code, message, data }，成功时直接把 data 交给页面
request.interceptors.response.use(
  (response) => {
    const body = response.data
    if (body && typeof body === 'object' && Object.prototype.hasOwnProperty.call(body, 'code')) {
      if (body.code === 0) return body.data
      const error = new Error(body.message || '请求失败')
      error.code = body.code
      if (body.code === 401) {
        clearAuthStorage()
        window.dispatchEvent(new CustomEvent('auth:expired'))
      } else {
        notifyError(error.message)
      }
      return Promise.reject(error)
    }
    return body
  },
  (error) => {
    const status = error.response?.status
    const isLoginRequest = String(error.config?.url || '').includes('/auth/login')
    let message = error.response?.data?.message

    if (!message) {
      if (error.code === 'ECONNABORTED') {
        message = '请求超时，请稍后重试'
      } else if (!error.response) {
        message = '无法连接服务器，请确认后端服务已启动'
      } else {
        message = `请求失败（${status}）`
      }
    }

    if (status === 401 && !isLoginRequest) {
      clearAuthStorage()
      window.dispatchEvent(new CustomEvent('auth:expired'))
    } else {
      notifyError(message)
    }

    const normalized = new Error(message)
    normalized.status = status
    normalized.code = error.response?.data?.code
    return Promise.reject(normalized)
  },
)

export default request
