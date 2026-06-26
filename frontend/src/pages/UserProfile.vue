<template>
  <div class="user-profile-page">
    <div v-loading="userStore.loading" class="profile-layout">
      <!-- User info card -->
      <el-card v-if="userStore.currentUser" class="user-info-card" shadow="never">
        <div class="user-info">
          <div class="user-avatar">
            <el-avatar :size="80" class="avatar">
              {{ userStore.currentUser.username.charAt(0).toUpperCase() }}
            </el-avatar>
          </div>
          <div class="user-details">
            <h1 class="username">{{ userStore.currentUser.username }}</h1>
            <div class="user-meta">
              <span class="meta-item">
                <el-icon><TrophyBase /></el-icon>
                声望: {{ userStore.currentUser.reputation }}
              </span>
              <span class="meta-item">
                <el-icon><Calendar /></el-icon>
                加入于 {{ formatDate(userStore.currentUser.created_at) }}
              </span>
            </div>
          </div>
        </div>
      </el-card>

      <!-- Tabs for questions and answers -->
      <el-tabs v-model="activeTab" class="profile-tabs" @tab-change="handleTabChange">
        <el-tab-pane label="提问" name="questions">
          <div v-loading="userStore.loading" class="tab-content">
            <template v-if="userStore.questions.length > 0">
              <div
                v-for="question in userStore.questions"
                :key="question.id"
                class="list-item"
              >
                <div class="item-stats">
                  <span class="stat" :class="{ active: question.vote_count > 0 }">
                    {{ question.vote_count }} 投票
                  </span>
                  <span class="stat" :class="{ active: question.answer_count > 0, accepted: question.accepted_answer_id !== null }">
                    {{ question.answer_count }} 回答
                  </span>
                </div>
                <div class="item-content">
                  <router-link :to="`/questions/${question.id}`" class="item-title">
                    {{ question.title }}
                  </router-link>
                  <div class="item-meta">
                    <div class="item-tags">
                      <el-tag
                        v-for="tag in question.tags"
                        :key="tag.id"
                        size="small"
                        type="info"
                      >
                        {{ tag.name }}
                      </el-tag>
                    </div>
                    <span class="item-time">{{ formatTimeAgo(question.created_at) }}</span>
                  </div>
                </div>
              </div>
            </template>
            <el-empty v-else description="暂无提问" />
          </div>
        </el-tab-pane>

        <el-tab-pane label="回答" name="answers">
          <div v-loading="userStore.loading" class="tab-content">
            <template v-if="userStore.answers.length > 0">
              <div
                v-for="answer in userStore.answers"
                :key="answer.id"
                class="list-item"
              >
                <div class="item-stats">
                  <span class="stat" :class="{ active: answer.vote_count > 0 }">
                    {{ answer.vote_count }} 投票
                  </span>
                  <span v-if="answer.is_accepted" class="stat accepted">
                    已采纳
                  </span>
                </div>
                <div class="item-content">
                  <div class="answer-body-preview">
                    {{ getPlainText(answer.body) }}
                  </div>
                  <span class="item-time">{{ formatTimeAgo(answer.created_at) }}</span>
                </div>
              </div>
            </template>
            <el-empty v-else description="暂无回答" />
          </div>
        </el-tab-pane>
      </el-tabs>

      <!-- Pagination -->
      <div v-if="userStore.pagination.total > 0" class="pagination-wrapper">
        <el-pagination
          v-model:current-page="currentPage"
          :page-size="userStore.pagination.page_size"
          :total="userStore.pagination.total"
          layout="prev, pager, next, total"
          @current-change="handlePageChange"
        />
      </div>
    </div>

    <el-empty v-if="!userStore.loading && !userStore.currentUser" description="用户不存在" />
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, watch } from 'vue'
import { useRoute } from 'vue-router'
import { TrophyBase, Calendar } from '@element-plus/icons-vue'
import { useUserStore } from '@/stores/user'

const props = defineProps<{
  id: string
}>()

const route = useRoute()
const userStore = useUserStore()

const activeTab = ref('questions')
const currentPage = ref(1)

const userId = props.id || (route.params.id as string)

function formatDate(dateStr: string): string {
  const date = new Date(dateStr)
  return date.toLocaleDateString('zh-CN', {
    year: 'numeric',
    month: 'long',
    day: 'numeric',
  })
}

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

function getPlainText(markdown: string): string {
  // Strip markdown syntax for a plain text preview
  return markdown
    .replace(/[#*_`~\[\]()]/g, '')
    .replace(/\n+/g, ' ')
    .trim()
    .slice(0, 200)
}

async function fetchUserData() {
  await userStore.fetchUser(userId)
  if (activeTab.value === 'questions') {
    await userStore.fetchUserQuestions(userId)
  } else {
    await userStore.fetchUserAnswers(userId)
  }
}

async function handleTabChange() {
  currentPage.value = 1
  userStore.pagination.page = 1
  if (activeTab.value === 'questions') {
    await userStore.fetchUserQuestions(userId)
  } else {
    await userStore.fetchUserAnswers(userId)
  }
}

async function handlePageChange(page: number) {
  currentPage.value = page
  userStore.pagination.page = page
  if (activeTab.value === 'questions') {
    await userStore.fetchUserQuestions(userId)
  } else {
    await userStore.fetchUserAnswers(userId)
  }
  window.scrollTo({ top: 0, behavior: 'smooth' })
}

onMounted(() => {
  fetchUserData()
})

watch(
  () => props.id,
  (newId) => {
    if (newId) {
      currentPage.value = 1
      activeTab.value = 'questions'
      fetchUserData()
    }
  }
)
</script>

<style scoped>
.user-profile-page {
  max-width: 900px;
  margin: 0 auto;
}

.profile-layout {
  min-height: 400px;
}

.user-info-card {
  margin-bottom: 24px;
}

.user-info {
  display: flex;
  gap: 24px;
  align-items: center;
}

.user-avatar .avatar {
  background: linear-gradient(135deg, #409eff, #67c23a);
  color: #fff;
  font-size: 32px;
  font-weight: 600;
}

.user-details {
  flex: 1;
}

.username {
  font-size: 24px;
  font-weight: 600;
  color: #303133;
  margin: 0 0 8px 0;
}

.user-meta {
  display: flex;
  gap: 24px;
  flex-wrap: wrap;
}

.meta-item {
  display: flex;
  align-items: center;
  gap: 4px;
  font-size: 14px;
  color: #606266;
}

.profile-tabs {
  margin-top: 8px;
}

.tab-content {
  min-height: 200px;
}

.list-item {
  display: flex;
  gap: 16px;
  padding: 16px;
  border: 1px solid #ebeef5;
  border-radius: 4px;
  margin-bottom: 8px;
  background: #fff;
  transition: border-color 0.2s;
}

.list-item:hover {
  border-color: #c0c4cc;
}

.item-stats {
  display: flex;
  flex-direction: column;
  gap: 4px;
  min-width: 70px;
  text-align: right;
}

.stat {
  font-size: 13px;
  color: #909399;
  white-space: nowrap;
}

.stat.active {
  color: #409eff;
  font-weight: 500;
}

.stat.accepted {
  color: #67c23a;
  font-weight: 600;
}

.item-content {
  flex: 1;
  min-width: 0;
}

.item-title {
  display: block;
  font-size: 16px;
  font-weight: 500;
  color: #303133;
  text-decoration: none;
  margin-bottom: 8px;
  line-height: 1.4;
}

.item-title:hover {
  color: #409eff;
}

.item-meta {
  display: flex;
  justify-content: space-between;
  align-items: flex-end;
  flex-wrap: wrap;
  gap: 8px;
}

.item-tags {
  display: flex;
  flex-wrap: wrap;
  gap: 4px;
}

.item-time {
  font-size: 13px;
  color: #909399;
}

.answer-body-preview {
  font-size: 14px;
  color: #606266;
  line-height: 1.6;
  margin-bottom: 8px;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.pagination-wrapper {
  display: flex;
  justify-content: center;
  margin-top: 24px;
  padding: 16px 0;
}
</style>
