import request from '@/api/request'

/**
 * 登录接口。
 *
 * 当前对接本仓库 FastAPI 的 POST /api/v1/auth/login：
 *   请求：{ username, password, remember }
 *   响应：{ code, message, data: { access_token, token_type, expires_in, user } }
 *
 * 等你提供正式登录接口后，只需要修改下面的 URL 与入参；
 * 返回字段名不同也没关系，stores/user.js 里的 normalizeLoginPayload()
 * 已兼容 access_token / accessToken / token 等常见写法。
 */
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
