<script setup>
import { Pencil, Trash2 } from 'lucide-vue-next'

defineProps({
  movies: {
    type: Array,
    default: () => [],
  },
  loading: {
    type: Boolean,
    default: false,
  },
  admin: {
    type: Boolean,
    default: false,
  },
})

const emit = defineEmits(['edit', 'delete'])

function formatDate(value) {
  if (!value) return '-'
  return String(value).slice(0, 10)
}

function editMovie(movie) {
  emit('edit', movie)
}

function deleteMovie(movie) {
  emit('delete', movie)
}
</script>

<template>
  <div class="table-wrap">
    <table>
      <thead>
        <tr>
          <th>ID</th>
          <th>片名</th>
          <th>导演</th>
          <th>主演</th>
          <th>类型</th>
          <th>评分</th>
          <th>年份</th>
          <th>创建时间</th>
          <th v-if="admin">操作</th>
        </tr>
      </thead>
      <tbody>
        <tr v-if="loading">
          <td :colspan="admin ? 9 : 8" class="state">加载中...</td>
        </tr>
        <tr v-else-if="movies.length === 0">
          <td :colspan="admin ? 9 : 8" class="state">没有找到电影</td>
        </tr>
        <tr v-for="movie in movies" v-else :key="movie.id">
          <td class="mono">{{ movie.id }}</td>
          <td class="title">{{ movie.title }}</td>
          <td>{{ movie.director }}</td>
          <td>{{ movie.actors && movie.actors.length ? movie.actors.map(a => a.name).join(' / ') : '-' }}</td>
          <td>{{ movie.genre }}</td>
          <td class="mono">{{ movie.rating }}</td>
          <td class="mono">{{ movie.release_year }}</td>
          <td class="mono">{{ formatDate(movie.created_at) }}</td>
          <td v-if="admin">
            <div class="row-actions">
              <button class="icon-btn" type="button" title="编辑" @click="editMovie(movie)">
                <Pencil :size="15" />
              </button>
              <button class="icon-btn danger" type="button" title="删除" @click="deleteMovie(movie)">
                <Trash2 :size="15" />
              </button>
            </div>
          </td>
        </tr>
      </tbody>
    </table>
  </div>
</template>
