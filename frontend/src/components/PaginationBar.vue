<script setup>
import { ChevronLeft, ChevronRight, ChevronsLeft, ChevronsRight } from 'lucide-vue-next'

const props = defineProps({
  page: {
    type: Number,
    required: true,
  },
  pages: {
    type: Number,
    required: true,
  },
  total: {
    type: Number,
    required: true,
  },
})

const emit = defineEmits(['change'])

function go(nextPage) {
  if (nextPage < 1 || nextPage > props.pages || nextPage === props.page) return
  emit('change', nextPage)
}

function visiblePages() {
  const start = Math.max(1, props.page - 2)
  const end = Math.min(props.pages, props.page + 2)
  const nums = []
  for (let i = start; i <= end; i++) {
    nums.push(i)
  }
  return nums
}
</script>

<template>
  <nav class="pagination">
    <button class="icon-btn" type="button" :disabled="page <= 1" @click="go(1)">
      <ChevronsLeft :size="16" />
    </button>
    <button class="icon-btn" type="button" :disabled="page <= 1" @click="go(page - 1)">
      <ChevronLeft :size="16" />
    </button>

    <button
      v-for="num in visiblePages()"
      :key="num"
      class="page-btn"
      :class="{ active: num === page }"
      type="button"
      @click="go(num)"
    >
      {{ num }}
    </button>

    <button class="icon-btn" type="button" :disabled="page >= pages" @click="go(page + 1)">
      <ChevronRight :size="16" />
    </button>
    <button class="icon-btn" type="button" :disabled="page >= pages" @click="go(pages)">
      <ChevronsRight :size="16" />
    </button>

    <span class="page-info">{{ page }} / {{ pages }} 页</span>
  </nav>
</template>
