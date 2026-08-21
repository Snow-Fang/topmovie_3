<script setup>
import { computed, onMounted, ref } from 'vue'
import { BarChart3, Download, LoaderCircle, Medal, TrendingUp } from 'lucide-vue-next'
import { analyticsApi } from '../api/analytics'

const loading = ref(true)
const error = ref('')
const summary = ref({
  total_movies: 0,
  average_rating: 0,
  total_box_office: 0,
  average_box_office: 0,
})
const topMovies = ref([])
const directors = ref([])
const genres = ref([])
const countries = ref([])
const sortBy = ref('box_office')

const maxBoxOffice = computed(() => {
  const values = topMovies.value.map((movie) => Number(movie.total_box_office) || 0)
  return values.length ? Math.max(...values) : 1
})

const rankingTitle = computed(() => {
  const titles = {
    box_office: '票房排行',
    rating: '评分排名',
    year: '年份排名',
  }
  return titles[sortBy.value] || '票房排行'
})

function formatUsd(value) {
  const num = Number(value) || 0
  if (num >= 100000000) return `${(num / 100000000).toFixed(2)} 亿美元`
  if (num >= 10000) return `${(num / 10000).toFixed(0)} 万美元`
  return `${num.toLocaleString()} 美元`
}

async function loadAnalytics() {
  loading.value = true
  error.value = ''
  try {
    const [summaryData, topData, directorData, genreData, countryData] = await Promise.all([
      analyticsApi.summary(),
      analyticsApi.top(30, sortBy.value),
      analyticsApi.byDirector(),
      analyticsApi.byGenre(),
      analyticsApi.byCountry(),
    ])
    summary.value = summaryData
    topMovies.value = topData
    directors.value = directorData
    genres.value = genreData
    countries.value = countryData
  } catch (err) {
    error.value = err.message || '加载失败'
  } finally {
    loading.value = false
  }
}

function changeSort(next) {
  sortBy.value = next
  loadAnalytics()
}

async function downloadCsv() {
  try {
    const blob = await analyticsApi.exportCsv()
    const url = URL.createObjectURL(blob)
    const link = document.createElement('a')
    link.href = url
    link.download = 'douban_top30.csv'
    link.click()
    URL.revokeObjectURL(url)
  } catch (err) {
    error.value = err.message || '导出失败'
  }
}

onMounted(loadAnalytics)
</script>

<template>
  <div>
    <header class="topbar">
      <div>
        <h1>豆瓣 Top30 分析</h1>
        <p class="subtitle">基于豆瓣 Top250 榜单的公开信息与票房数据</p>
      </div>
      <button class="btn primary" type="button" @click="downloadCsv">
        <Download :size="16" />
        导出 CSV
      </button>
    </header>

    <p v-if="error" class="error">{{ error }}</p>

    <div v-if="loading" class="state">
      <LoaderCircle class="spin" :size="22" />
      分析中
    </div>

    <template v-else>
      <section class="stat-grid">
        <div class="stat-card">
          <Medal :size="22" />
          <div>
            <div class="stat-value">{{ summary.total_movies }}</div>
            <div class="stat-label">电影数量</div>
          </div>
        </div>
        <div class="stat-card">
          <TrendingUp :size="22" />
          <div>
            <div class="stat-value">{{ summary.average_rating }}</div>
            <div class="stat-label">平均评分</div>
          </div>
        </div>
        <div class="stat-card">
          <BarChart3 :size="22" />
          <div>
            <div class="stat-value">{{ formatUsd(summary.total_box_office) }}</div>
            <div class="stat-label">Top30 总票房</div>
          </div>
        </div>
        <div class="stat-card">
          <BarChart3 :size="22" />
          <div>
            <div class="stat-value">{{ formatUsd(summary.average_box_office) }}</div>
            <div class="stat-label">平均票房</div>
          </div>
        </div>
      </section>

      <section class="table-wrap analytics-table">
        <div class="table-head">
          <strong>{{ rankingTitle }}</strong>
          <div class="segmented">
            <button
              v-for="option in [
                { key: 'box_office', label: '票房' },
                { key: 'rating', label: '评分' },
                { key: 'year', label: '年份' },
              ]"
              :key="option.key"
              type="button"
              :class="{ active: sortBy === option.key }"
              @click="changeSort(option.key)"
            >
              {{ option.label }}
            </button>
          </div>
        </div>
        <table>
          <thead>
            <tr>
              <th>排名</th>
              <th>电影</th>
              <th>导演</th>
              <th>类型</th>
              <th>评分</th>
              <th>年份</th>
              <th>总票房</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="(movie, index) in topMovies" :key="movie.id">
              <td class="mono">{{ index + 1 }}</td>
              <td class="title">{{ movie.title }}</td>
              <td>{{ movie.director_name }}</td>
              <td>{{ movie.genre }}</td>
              <td class="mono">{{ movie.rating }}</td>
              <td class="mono">{{ movie.release_year }}</td>
              <td>
                <div class="bar-cell">
                  <div
                    class="bar"
                    :style="{ width: `${(Number(movie.total_box_office) || 0) / maxBoxOffice * 100}%` }"
                  ></div>
                  <span>{{ formatUsd(movie.total_box_office) }}</span>
                </div>
              </td>
            </tr>
          </tbody>
        </table>
      </section>

      <section class="analytics-grid">
        <div class="table-wrap analytics-table">
          <div class="table-head"><strong>导演票房</strong></div>
          <table>
            <thead>
              <tr>
                <th>导演</th>
                <th>电影数</th>
                <th>平均评分</th>
                <th>总票房</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="item in directors" :key="item.director_name">
                <td>{{ item.director_name }}</td>
                <td class="mono">{{ item.movie_count }}</td>
                <td class="mono">{{ Number(item.average_rating).toFixed(2) }}</td>
                <td class="mono">{{ formatUsd(item.total_box_office) }}</td>
              </tr>
            </tbody>
          </table>
        </div>

        <div class="table-wrap analytics-table">
          <div class="table-head"><strong>类型票房</strong></div>
          <table>
            <thead>
              <tr>
                <th>类型</th>
                <th>电影数</th>
                <th>平均评分</th>
                <th>总票房</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="item in genres" :key="item.genre">
                <td>{{ item.genre }}</td>
                <td class="mono">{{ item.movie_count }}</td>
                <td class="mono">{{ Number(item.average_rating).toFixed(2) }}</td>
                <td class="mono">{{ formatUsd(item.total_box_office) }}</td>
              </tr>
            </tbody>
          </table>
        </div>
      </section>
    </template>
  </div>
</template>
