import request from '@/api/request'

/** 登录接口；字段兼容处理在 stores/user.js */
export function loginApi(data) {
  return request.post('/auth/login', data)
}

/** 获取当前登录用户信息 */
export function fetchProfileApi() {
  return request.get('/auth/me')
}

/** 退出登录（JWT 无状态，前端清除令牌即可） */
export function logoutApi() {
  return request.post('/auth/logout')
}
