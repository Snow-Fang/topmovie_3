<script setup>
import { computed, onMounted, reactive, ref } from 'vue'
import { BarChart3, Film, LogOut, Plus, RotateCw, Search, ShieldCheck, X } from 'lucide-vue-next'
import { authApi, clearAuth, getRefreshToken, getStoredUser, isAuthenticated, setAuth } from './api/auth.js'
import { createMovie, deleteMovie, fetchMovies, updateMovie } from './api/movies.js'
import AdminView from './components/AdminView.vue'
import AnalyticsView from './components/AnalyticsView.vue'
import MovieTable from './components/MovieTable.vue'
import PaginationBar from './components/PaginationBar.vue'

const activeView = ref('movies')
const movies = ref([])
const total = ref(0)
const page = ref(1)
const pages = ref(1)
const pageSize = ref(5)
const keyword = ref('')
const loading = ref(false)
const error = ref('')
const authenticated = ref(isAuthenticated())
const user = ref(getStoredUser())
const authMode = ref('login')
const authError = ref('')
const form = reactive({
  username: '',
  email: '',
  password: '',
})
const showMovieModal = ref(false)
const editingMovie = ref(null)
const saving = ref(false)
const formError = ref('')
const movieForm = reactive({
  title: '',
  director: '',
  genre: '',
  rating: 0,
  release_year: new Date().getFullYear(),
  country: '',
  budget: null,
  total_box_office: null,
})

const isAdmin = computed(
  () => user.value?.roles?.includes('admin') || user.value?.role === 'admin',
)

async function loadMovies() {
  loading.value = true
  error.value = ''

  try {
    const data = await fetchMovies({
      page: page.value,
      pageSize: pageSize.value,
      keyword: keyword.value,
    })
    movies.value = data.items
    total.value = data.total
    page.value = data.page
    pages.value = data.pages
  } catch (err) {
    error.value = err.message || '加载失败'
    movies.value = []
  } finally {
    loading.value = false
  }
}

function handleSearch() {
  page.value = 1
  loadMovies()
}

function handleClear() {
  keyword.value = ''
  page.value = 1
  loadMovies()
}

function changePage(nextPage) {
  if (nextPage < 1 || nextPage > pages.value || nextPage === page.value) return
  page.value = nextPage
  loadMovies()
}

function changePageSize(size) {
  pageSize.value = Number(size)
  page.value = 1
  loadMovies()
}

function resetMovieForm() {
  Object.assign(movieForm, {
    title: '',
    director: '',
    genre: '',
    rating: 0,
    release_year: new Date().getFullYear(),
    country: '',
    budget: null,
    total_box_office: null,
  })
}

function openCreateMovie() {
  editingMovie.value = null
  formError.value = ''
  resetMovieForm()
  showMovieModal.value = true
}

function openEditMovie(movie) {
  editingMovie.value = movie
  formError.value = ''
  Object.assign(movieForm, {
    title: movie.title,
    director: movie.director,
    genre: movie.genre,
    rating: movie.rating,
    release_year: movie.release_year,
    country: movie.country || '',
    budget: movie.budget ?? null,
    total_box_office: movie.total_box_office ?? null,
  })
  showMovieModal.value = true
}

function closeMovieModal() {
  showMovieModal.value = false
  editingMovie.value = null
  formError.value = ''
}

async function submitMovie() {
  saving.value = true
  formError.value = ''
  const payload = {
    title: movieForm.title.trim(),
    director: movieForm.director.trim(),
    genre: movieForm.genre.trim(),
    rating: Number(movieForm.rating),
    release_year: Number(movieForm.release_year),
    country: movieForm.country.trim() || null,
    budget: movieForm.budget === null || movieForm.budget === '' ? null : Number(movieForm.budget),
    total_box_office:
      movieForm.total_box_office === null || movieForm.total_box_office === ''
        ? null
        : Number(movieForm.total_box_office),
  }
  try {
    if (editingMovie.value) {
      await updateMovie(editingMovie.value.id, payload)
    } else {
      await createMovie(payload)
    }
    closeMovieModal()
    loadMovies()
  } catch (err) {
    formError.value = err.message || '保存失败'
  } finally {
    saving.value = false
  }
}

async function removeMovie(movie) {
  if (!window.confirm(`确定删除《${movie.title}》吗？`)) return
  try {
    await deleteMovie(movie.id)
    loadMovies()
  } catch (err) {
    error.value = err.message || '删除失败'
  }
}

function switchMode(mode) {
  authMode.value = mode
  authError.value = ''
}

async function submitAuth() {
  authError.value = ''
  try {
    if (authMode.value === 'register') {
      await authApi.register(form.username, form.email, form.password)
      authMode.value = 'login'
      authError.value = '注册成功，请登录'
      return
    }
    const data = await authApi.login(form.username, form.password)
    setAuth(data)
    user.value = data.user
    authenticated.value = true
    loadMovies()
  } catch (err) {
    authError.value = err.message || '认证失败'
  }
}

async function logout() {
  try {
    await authApi.logout(getRefreshToken())
  } catch {
    // 本地登出不依赖远端成功
  }
  clearAuth()
  user.value = null
  authenticated.value = false
}

onMounted(() => {
  if (authenticated.value) loadMovies()
})
</script>

<template>
  <div class="page">
    <template v-if="authenticated">
      <header class="topbar">
        <div>
          <h1>电影管理</h1>
          <p class="subtitle">FastAPI + Vue3 + Redis</p>
        </div>

        <div class="top-actions">
          <div class="search-row">
            <input
              v-model="keyword"
              class="search-input"
              type="text"
              placeholder="搜索片名或导演"
              @keyup.enter="handleSearch"
            />
            <button class="btn primary" type="button" @click="handleSearch">
              <Search :size="16" />
              搜索
            </button>
            <button class="btn ghost" type="button" @click="handleClear">
              <RotateCw :size="16" />
              清空
            </button>
          </div>
          <div class="user-area">
            <span class="user-name">{{ user?.username }}</span>
            <span class="role-badge" :class="isAdmin ? 'admin' : 'user'">
              {{ user?.roles?.join(' / ') || user?.role }}
            </span>
            <button class="btn ghost" type="button" @click="logout">
              <LogOut :size="16" />
              退出
            </button>
          </div>
        </div>
      </header>

      <nav class="view-tabs">
        <button
          type="button"
          :class="{ active: activeView === 'movies' }"
          @click="activeView = 'movies'"
        >
          <Film :size="16" />
          电影管理
        </button>
        <button
          type="button"
          :class="{ active: activeView === 'analytics' }"
          @click="activeView = 'analytics'"
        >
          <BarChart3 :size="16" />
          豆瓣 Top30 分析
        </button>
        <button
          v-if="isAdmin"
          type="button"
          :class="{ active: activeView === 'admin' }"
          @click="activeView = 'admin'"
        >
          <ShieldCheck :size="16" />
          权限管理
        </button>
      </nav>

      <main v-if="activeView === 'movies'">
        <div class="toolbar">
          <span class="count">共 {{ total }} 部电影</span>
          <div class="toolbar-actions">
            <button v-if="isAdmin" class="btn primary" type="button" @click="openCreateMovie">
              <Plus :size="16" />
              新增电影
            </button>
            <label class="page-size">
              每页
              <select :value="pageSize" @change="changePageSize($event.target.value)">
                <option :value="5">5</option>
                <option :value="10">10</option>
                <option :value="20">20</option>
              </select>
              条
            </label>
          </div>
        </div>

        <p v-if="error" class="error">{{ error }}</p>

        <MovieTable
          :movies="movies"
          :loading="loading"
          :admin="isAdmin"
          @edit="openEditMovie"
          @delete="removeMovie"
        />

        <PaginationBar
          v-if="pages > 1"
          :page="page"
          :pages="pages"
          :total="total"
          @change="changePage"
        />
      </main>

      <AdminView v-else-if="activeView === 'admin'" />

      <AnalyticsView v-else />

      <div v-if="showMovieModal" class="modal-overlay" @click.self="closeMovieModal">
        <section class="modal">
          <div class="modal-head">
            <h2>{{ editingMovie ? '编辑电影' : '新增电影' }}</h2>
            <button class="icon-btn" type="button" @click="closeMovieModal">
              <X :size="16" />
            </button>
          </div>
          <form class="movie-form" @submit.prevent="submitMovie">
            <label>
              <span>片名</span>
              <input v-model="movieForm.title" class="search-input" type="text" required />
            </label>
            <label>
              <span>导演</span>
              <input v-model="movieForm.director" class="search-input" type="text" required />
            </label>
            <label>
              <span>类型</span>
              <input v-model="movieForm.genre" class="search-input" type="text" required />
            </label>
            <label>
              <span>评分</span>
              <input
                v-model="movieForm.rating"
                class="search-input"
                type="number"
                step="0.1"
                min="0"
                max="10"
                required
              />
            </label>
            <label>
              <span>年份</span>
              <input
                v-model="movieForm.release_year"
                class="search-input"
                type="number"
                min="1888"
                required
              />
            </label>
            <label>
              <span>国家/地区</span>
              <input v-model="movieForm.country" class="search-input" type="text" />
            </label>
            <label>
              <span>制作成本（美元）</span>
              <input v-model="movieForm.budget" class="search-input" type="number" min="0" />
            </label>
            <label>
              <span>总票房（美元）</span>
              <input v-model="movieForm.total_box_office" class="search-input" type="number" min="0" />
            </label>
            <p v-if="formError" class="error">{{ formError }}</p>
            <div class="modal-actions">
              <button class="btn ghost" type="button" @click="closeMovieModal">取消</button>
              <button class="btn primary" type="submit" :disabled="saving">
                {{ saving ? '保存中...' : '保存' }}
              </button>
            </div>
          </form>
        </section>
      </div>
    </template>

    <main v-else class="auth-page">
      <section class="auth-panel">
        <div class="auth-brand">
          <Film :size="28" />
        </div>
        <h1>电影系统</h1>
        <p class="subtitle">登录后查看豆瓣 Top30 分析</p>

        <div class="segmented auth-switch">
          <button
            type="button"
            :class="{ active: authMode === 'login' }"
            @click="switchMode('login')"
          >
            登录
          </button>
          <button
            type="button"
            :class="{ active: authMode === 'register' }"
            @click="switchMode('register')"
          >
            注册
          </button>
        </div>

        <form class="auth-form" @submit.prevent="submitAuth">
          <input v-model="form.username" class="search-input" type="text" placeholder="用户名" />
          <input
            v-if="authMode === 'register'"
            v-model="form.email"
            class="search-input"
            type="email"
            placeholder="邮箱"
          />
          <input
            v-model="form.password"
            class="search-input"
            type="password"
            placeholder="密码"
          />
          <p v-if="authError" class="error">{{ authError }}</p>
          <button class="btn primary auth-submit" type="submit">
            {{ authMode === 'login' ? '登录' : '注册' }}
          </button>
        </form>

        <p class="auth-hint">默认管理员：admin / admin123</p>
      </section>
    </main>
  </div>
</template>
