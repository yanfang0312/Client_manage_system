import request from '@/api/request'

/** 分页查询客户列表 */
export function fetchClients(params) {
  return request.get('/clients', { params })
}

/** 新增客户 */
export function createClient(data) {
  return request.post('/clients', data)
}

/** 客户概览统计（客户数、AUM 总额等） */
export function fetchClientStats() {
  return request.get('/clients/stats')
}

/** 客户经理下拉选项 */
export function fetchManagers() {
  return request.get('/clients/managers')
}

/** 客户详情 */
export function fetchClientDetail(id) {
  return request.get(`/clients/${id}`)
}
