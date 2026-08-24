// 后端接口地址：本地开发用 127.0.0.1，生产构建固定连云端
export const API_BASE = import.meta.env.PROD
  ? 'https://topmovie-3-production.up.railway.app'
  : import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000'
