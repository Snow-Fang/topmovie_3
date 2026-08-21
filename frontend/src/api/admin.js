import { API_BASE } from './config'
import { getToken } from './auth'

async function request(path, options = {}) {
  const headers = { ...(options.headers || {}) }
  const token = getToken()
  if (token) headers.Authorization = `Bearer ${token}`
  if (options.body) headers['Content-Type'] = 'application/json'
  const response = await fetch(`${API_BASE}${path}`, { ...options, headers })
  const payload = await response.json().catch(() => ({}))
  if (!response.ok) {
    throw new Error(payload.msg || `请求失败：${response.status}`)
  }
  return payload.data
}

export const adminApi = {
  listUsers: () => request('/admin/users'),
  listRoles: () => request('/admin/roles'),
  listRights: () => request('/admin/rights'),

  updateUserRoles: (userId, roleIds) =>
    request(`/admin/users/${userId}/roles`, {
      method: 'PUT',
      body: JSON.stringify({ role_ids: roleIds }),
    }),

  updateRoleRights: (roleId, rightIds) =>
    request(`/admin/roles/${roleId}/rights`, {
      method: 'PUT',
      body: JSON.stringify({ right_ids: rightIds }),
    }),
}
