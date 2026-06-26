<template>
  <div class="home-page">
    <div class="home-layout">
      <!-- Main content -->
      <div class="main-section">
        <!-- Search bar -->
        <div class="search-bar">
          <el-input
            v-model="searchQuery"
            placeholder="搜索问题..."
            clearable
            size="large"
            @keyup.enter="handleSearch"
          >
            <template #prefix>
              <el-icon><Search /></el-icon>
            </template>
            <template #append>
              <el-button @click="handleSearch">搜索</el-button>
            </template>
          </el-input>
        </div>

        <!-- Header with sort options -->
        <div class="section-header">
          <h2 class="section-title">
            <template v-if="activeTag">标签: {{ activeTag }}</template>
            <template v-else-if="searchQuery">搜索结果</template>
            <template v-else>所有问题</template>
          </h2>
          <div class="sort-options">
            <el-radio-group v-model="currentSort" size="small" @change="handleSortChange">
              <el-radio-button value="newest">最新</el-radio-button>
              <el-radio-button value="votes">投票</el-radio-button>
              <el-radio-button value="unanswered">未回答</el-radio-button>
            </el-radio-group>
          </div>
        </div>

        <!-- Question list -->
        <div v-loading="questionStore.loading" class="question-list">
          <template v-if="questionStore.questions.length > 0">
            <div
              v-for="question in questionStore.questions"
              :key="question.id"
              class="question-item"
            >
              <!-- Stats -->
              <div class="question-stats">
                <div class="stat-item" :class="{ 'has-votes': question.vote_count > 0 }">
                  <span class="stat-number">{{ question.vote_count }}</span>
                  <span class="stat-label">投票</span>
                </div>
                <div
                  class="stat-item"
                  :class="{ 'has-accepted': question.accepted_answer_id !== null }"
                >
                  <span class="stat-number">{{ question.answer_count }}</span>
                  <span class="stat-label">回答</span>
                </div>
              </div>

              <!-- Question content -->
              <div class="question-content">
                <router-link
                  :to="`/questions/${question.id}`"
                  class="question-title"
                >
                  {{ question.title }}
                </router-link>
                <div class="question-meta">
                  <div class="question-tags">
                    <el-tag
                      v-for="tag in question.tags"
                      :key="tag.id"
                      size="small"
                      type="info"
                      class="tag-item"
                      @click="handleTagClick(tag.name)"
                    >
                      {{ tag.name }}
                    </el-tag>
                  </div>
                  <div class="question-author">
                    <router-link :to="`/users/${question.author.id}`" class="author-link">
                      {{ question.author.username }}
                    </router-link>
                    <span class="author-reputation">{{ question.author.reputation }}</span>
                    <span class="time-ago">{{ formatTimeAgo(question.created_at) }}</span>
                  </div>
                </div>
              </div>
            </div>
          </template>

          <el-empty v-else description="暂无问题" />
        </div>

        <!-- Pagination -->
        <div v-if="questionStore.pagination.total > 0" class="pagination-wrapper">
          <el-pagination
            v-model:current-page="currentPage"
            :page-size="questionStore.pagination.page_size"
            :total="questionStore.pagination.total"
            layout="prev, pager, next, total"
            @current-change="handlePageChange"
          />
        </div>
      </div>

      <!-- Sidebar -->
      <aside class="sidebar">
        <el-card class="sidebar-card" shadow="never">
          <template #header>
            <div class="sidebar-header">
              <span>热门标签</span>
              <router-link to="/tags" class="view-all-link">查看全部</router-link>
            </div>
          </template>
          <div v-loading="tagsLoading" class="tag-cloud">
            <el-tag
              v-for="tag in popularTags"
              :key="tag.id"
              :type="activeTag === tag.name ? '' : 'info'"
              class="sidebar-tag"
              effect="plain"
              @click="handleTagClick(tag.name)"
            >
              {{ tag.name }}
              <span class="tag-count">x {{ tag.question_count }}</span>
            </el-tag>
          </div>
        </el-card>
      </aside>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { Search } from '@element-plus/icons-vue'
import { useQuestionStore } from '@/stores/question'
import { tagApi } from '@/api/tag'
import type { Tag } from '@/types'

const route = useRoute()
const router = useRouter()
const questionStore = useQuestionStore()

const searchQuery = ref('')
const currentSort = ref<'newest' | 'votes' | 'unanswered'>('newest')
const currentPage = ref(1)
const activeTag = ref('')

const popularTags = ref<Tag[]>([])
const tagsLoading = ref(false)

function formatTimeAgo(dateStr: string): string {
  const date = new Date(dateStr)
  const now = new Date()
  const seconds = Math.floor((now.getTime() - date.getTime()) / 1000)

  if (seconds < 60) return '刚刚'
  const minutes = Math.floor(seconds / 60)
  if (minutes < 60) return `${minutes} 分钟前`
  const hours = Math.floor(minutes / 60)
  if (hours < 24) return `${hours} 小时前`
  const days = Math.floor(hours / 24)
  if (days < 30) return `${days} 天前`
  const months = Math.floor(days / 30)
  if (months < 12) return `${months} 个月前`
  const years = Math.floor(months / 12)
  return `${years} 年前`
}

async function fetchQuestions() {
  await questionStore.fetchQuestions({
    page: currentPage.value,
    sort: currentSort.value,
    tag: activeTag.value || undefined,
    search: searchQuery.value || undefined,
  })
}

async function fetchPopularTags() {
  tagsLoading.value = true
  try {
    const response = await tagApi.getTags({ page: 1, page_size: 20 })
    popularTags.value = response.data
  } finally {
    tagsLoading.value = false
  }
}

function handleSearch() {
  currentPage.value = 1
  updateQueryParams()
  fetchQuestions()
}

function handleSortChange() {
  currentPage.value = 1
  updateQueryParams()
  fetchQuestions()
}

function handlePageChange(page: number) {
  currentPage.value = page
  updateQueryParams()
  fetchQuestions()
  window.scrollTo({ top: 0, behavior: 'smooth' })
}

function handleTagClick(tag: string) {
  if (activeTag.value === tag) {
    activeTag.value = ''
  } else {
    activeTag.value = tag
  }
  currentPage.value = 1
  updateQueryParams()
  fetchQuestions()
}

function updateQueryParams() {
  const query: Record<string, string> = {}
  if (searchQuery.value) query.search = searchQuery.value
  if (currentSort.value !== 'newest') query.sort = currentSort.value
  if (activeTag.value) query.tag = activeTag.value
  if (currentPage.value > 1) query.page = String(currentPage.value)
  router.replace({ query })
}

function initFromQuery() {
  searchQuery.value = (route.query.search as string) || ''
  currentSort.value = (route.query.sort as 'newest' | 'votes' | 'unanswered') || 'newest'
  activeTag.value = (route.query.tag as string) || ''
  currentPage.value = route.query.page ? Number(route.query.page) : 1
}

onMounted(() => {
  initFromQuery()
  fetchQuestions()
  fetchPopularTags()
})

watch(
  () => route.query,
  () => {
    initFromQuery()
    fetchQuestions()
  }
)
</script>

<style scoped>
.home-page {
  max-width: 1200px;
  margin: 0 auto;
}

.home-layout {
  display: flex;
  gap: 24px;
}

.main-section {
  flex: 1;
  min-width: 0;
}

.search-bar {
  margin-bottom: 20px;
}

.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
}

.section-title {
  font-size: 18px;
  font-weight: 600;
  color: #303133;
}

.question-list {
  min-height: 200px;
}

.question-item {
  display: flex;
  gap: 16px;
  padding: 16px;
  background: #fff;
  border: 1px solid #ebeef5;
  border-radius: 4px;
  margin-bottom: 8px;
  transition: border-color 0.2s;
}

.question-item:hover {
  border-color: #c0c4cc;
}

.question-stats {
  display: flex;
  flex-direction: column;
  gap: 8px;
  min-width: 60px;
  text-align: center;
}

.stat-item {
  padding: 4px 8px;
  border-radius: 4px;
  border: 1px solid #dcdfe6;
}

.stat-item.has-votes {
  border-color: #409eff;
  color: #409eff;
}

.stat-item.has-accepted {
  background-color: #67c23a;
  border-color: #67c23a;
  color: #fff;
}

.stat-number {
  display: block;
  font-size: 16px;
  font-weight: 600;
  line-height: 1.2;
}

.stat-label {
  display: block;
  font-size: 12px;
}

.question-content {
  flex: 1;
  min-width: 0;
}

.question-title {
  display: block;
  font-size: 16px;
  font-weight: 500;
  color: #303133;
  text-decoration: none;
  margin-bottom: 8px;
  line-height: 1.4;
}

.question-title:hover {
  color: #409eff;
}

.question-meta {
  display: flex;
  justify-content: space-between;
  align-items: flex-end;
  flex-wrap: wrap;
  gap: 8px;
}

.question-tags {
  display: flex;
  flex-wrap: wrap;
  gap: 4px;
}

.tag-item {
  cursor: pointer;
}

.question-author {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 13px;
  color: #909399;
}

.author-link {
  color: #409eff;
  text-decoration: none;
}

.author-link:hover {
  color: #66b1ff;
}

.author-reputation {
  font-weight: 600;
  color: #606266;
}

.time-ago {
  color: #909399;
}

.pagination-wrapper {
  display: flex;
  justify-content: center;
  margin-top: 24px;
  padding: 16px 0;
}

/* Sidebar */
.sidebar {
  width: 280px;
  flex-shrink: 0;
}

.sidebar-card {
  position: sticky;
  top: 20px;
}

.sidebar-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.view-all-link {
  font-size: 13px;
  color: #409eff;
  text-decoration: none;
}

.tag-cloud {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.sidebar-tag {
  cursor: pointer;
}

.tag-count {
  font-size: 12px;
  color: #909399;
  margin-left: 2px;
}
</style>
