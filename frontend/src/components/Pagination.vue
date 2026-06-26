<template>
  <div class="pagination-wrapper">
    <el-pagination
      v-model:current-page="currentPageModel"
      :page-size="pageSize"
      :total="total"
      layout="prev, pager, next, jumper, ->, total"
      background
      @current-change="handlePageChange"
    />
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'

const props = defineProps<{
  total: number
  pageSize: number
  currentPage: number
}>()

const emit = defineEmits<{
  'page-change': [page: number]
}>()

const currentPageModel = computed({
  get: () => props.currentPage,
  set: () => {},
})

function handlePageChange(page: number) {
  emit('page-change', page)
}
</script>

<style scoped>
.pagination-wrapper {
  display: flex;
  justify-content: center;
  padding: 20px 0;
}
</style>
