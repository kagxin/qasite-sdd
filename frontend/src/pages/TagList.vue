<template>
  <div class="tag-list-page">
    <div class="page-header">
      <h1 class="page-title">标签</h1>
      <p class="page-description">
        标签用于对问题进行分类，方便查找和组织内容。点击标签可查看相关问题。
      </p>
    </div>

    <!-- Search bar -->
    <div class="search-bar">
      <el-input
        v-model="searchQuery"
        placeholder="搜索标签..."
        clearable
        size="large"
        @input="handleSearchDebounced"
      >
        <template #prefix>
          <el-icon><Search /></el-icon>
        </template>
      </el-input>
    </div>

    <!-- Tag grid -->
    <div v-loading="loading" class="tag-grid">
      <template v-if="tags.length > 0">
        <el-card
          v-for="tag in tags"
          :key="tag.id"
          class="tag-card"
          shadow="hover"
          @click="handleTagClick(tag.name)"
        >
          <div class="tag-card-content">
            <div class="tag-name">
              <el-tag type="primary" size="large" effect="plain">
                {{ tag.name }}
              </el-tag>
            </div>
            <p class="tag-description">
              {{ tag.description || '暂无描述' }}
            </p>
            <div class="tag-stats">
              <span class="question-count">
                {{ tag.question_count }} 个问题
              </span>
            </div>
          </div>
        </el-card>
      </template>

      <el-empty v-else-if="!loading" description="未找到匹配的标签" />
    </div>

    <!-- Pagination -->
    <div v-if="totalTags > 0" class="pagination-wrapper">
      <el-pagination
        v-model:current-page="currentPage"
        :page-size="pageSize"
        :total="totalTags"
        layout="prev, pager, next, total"
        @current-change="handlePageChange"
      />
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { Search } from '@element-plus/icons-vue'
import { tagApi } from '@/api/tag'
import type { Tag } from '@/types'

const router = useRouter()

const tags = ref<Tag[]>([])
const loading = ref(false)
const searchQuery = ref('')
const currentPage = ref(1)
const pageSize = ref(24)
const totalTags = ref(0)

let searchTimeout: ReturnType<typeof setTimeout> | null = null

function handleSearchDebounced() {
  if (searchTimeout) {
    clearTimeout(searchTimeout)
  }
  searchTimeout = setTimeout(() => {
    currentPage.value = 1
    fetchTags()
  }, 300)
}

async function fetchTags() {
  loading.value = true
  try {
    const response = await tagApi.getTags({
      page: currentPage.value,
      page_size: pageSize.value,
      search: searchQuery.value || undefined,
    })
    tags.value = response.data
    totalTags.value = response.total || 0
  } catch (error) {
    tags.value = []
  } finally {
    loading.value = false
  }
}

function handlePageChange(page: number) {
  currentPage.value = page
  fetchTags()
  window.scrollTo({ top: 0, behavior: 'smooth' })
}

function handleTagClick(tagName: string) {
  router.push({ path: '/', query: { tag: tagName } })
}

onMounted(() => {
  fetchTags()
})
</script>

<style scoped>
.tag-list-page {
  max-width: 1000px;
  margin: 0 auto;
}

.page-header {
  margin-bottom: 24px;
}

.page-title {
  font-size: 24px;
  font-weight: 600;
  color: #303133;
  margin: 0 0 8px 0;
}

.page-description {
  font-size: 14px;
  color: #606266;
  margin: 0;
  line-height: 1.6;
}

.search-bar {
  margin-bottom: 24px;
  max-width: 400px;
}

.tag-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(220px, 1fr));
  gap: 16px;
  min-height: 200px;
}

.tag-card {
  cursor: pointer;
  transition: transform 0.2s, box-shadow 0.2s;
}

.tag-card:hover {
  transform: translateY(-2px);
}

.tag-card-content {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.tag-name {
  display: flex;
  align-items: center;
}

.tag-description {
  font-size: 13px;
  color: #606266;
  line-height: 1.5;
  margin: 0;
  display: -webkit-box;
  -webkit-line-clamp: 3;
  -webkit-box-orient: vertical;
  overflow: hidden;
  min-height: 60px;
}

.tag-stats {
  display: flex;
  align-items: center;
  gap: 8px;
}

.question-count {
  font-size: 13px;
  color: #909399;
}

.pagination-wrapper {
  display: flex;
  justify-content: center;
  margin-top: 32px;
  padding: 16px 0;
}
</style>
