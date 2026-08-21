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

// 获取电影分页列表，支持 page（页码）、pageSize（每页条数）、keyword（搜索关键词）
export async function fetchMovies({ page = 1, pageSize = 10, keyword = '' } = {}) {
  const params = new URLSearchParams({
    page: String(page),
    page_size: String(pageSize),
  })

  if (keyword.trim()) {
    params.set('keyword', keyword.trim())
  }

  return request(`/movies/?${params.toString()}`)
}

export async function createMovie(payload) {
  return request('/movies/', {
    method: 'POST',
    body: JSON.stringify(payload),
  })
}

export async function updateMovie(movieId, payload) {
  return request(`/movies/${movieId}`, {
    method: 'PUT',
    body: JSON.stringify(payload),
  })
}

export async function deleteMovie(movieId) {
  return request(`/movies/${movieId}`, {
    method: 'DELETE',
  })
}
