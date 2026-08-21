import { API_BASE } from './config'
import { getToken } from './auth'

async function request(path) {
  const headers = {}
  const token = getToken()
  if (token) headers.Authorization = `Bearer ${token}`
  const response = await fetch(`${API_BASE}${path}`, { headers })
  const payload = await response.json().catch(() => ({}))
  if (!response.ok) {
    throw new Error(payload.msg || `请求失败：${response.status}`)
  }
  return payload.data
}

export const analyticsApi = {
  summary: () => request('/api/analytics/douban/summary'),
  top: (limit = 10, sortBy = 'box_office') =>
    request(`/api/analytics/douban/top?limit=${limit}&sort_by=${sortBy}`),
  byDirector: () => request('/api/analytics/douban/by-director'),
  byGenre: () => request('/api/analytics/douban/by-genre'),
  byCountry: () => request('/api/analytics/douban/by-country'),
  roi: () => request('/api/analytics/douban/roi'),
  exportCsv: async () => {
    const headers = {}
    const token = getToken()
    if (token) headers.Authorization = `Bearer ${token}`
    const response = await fetch(`${API_BASE}/api/analytics/douban/export`, { headers })
    if (!response.ok) {
      const payload = await response.json().catch(() => ({}))
      throw new Error(payload.msg || `请求失败：${response.status}`)
    }
    return response.blob()
  },
}
