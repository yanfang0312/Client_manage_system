import request from '@/api/request'

/** 分页查询客户列表 */
export function fetchClients(params) {
  return request.get('/clients/queryPage', { params })
}

/** 新增客户 */
export function createClient(data) {
  return request.post('/clients/createClient', data)
}

/** 客户概览统计（客户数、AUM 总额等） */
export function fetchClientStats() {
  return request.get('/clients/queryStats')
}

/** 客户经理下拉选项 */
export function fetchManagers() {
  return request.get('/clients/queryManagers')
}

/** 客户详情 */
export function fetchClientDetail(id) {
  return request.get(`/clients/queryClient/${id}`)
}

/** 删除客户 */
export function deleteClient(id) {
  return request.delete(`/clients/deleteClient/${id}`)
}

/**
 * 修改客户。
 * 后端接口：POST /api/v1/clients/modifyClient/{id}
 * 请求体字段与新增客户一致。
 */
export function updateClient(id, data) {
  return request.post(`/clients/modifyClient/${id}`, data)
}
