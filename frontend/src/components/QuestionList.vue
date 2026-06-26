<template>
  <div class="question-list">
    <el-skeleton :loading="loading" animated :count="5">
      <template #template>
        <div class="question-card skeleton-card">
          <div class="card-stats">
            <el-skeleton-item variant="rect" style="width: 50px; height: 60px" />
          </div>
          <div class="card-content">
            <el-skeleton-item variant="h3" style="width: 60%; height: 24px" />
            <el-skeleton-item variant="text" style="width: 100%; margin-top: 12px" />
            <div style="display: flex; gap: 8px; margin-top: 12px">
              <el-skeleton-item variant="rect" style="width: 60px; height: 24px" />
              <el-skeleton-item variant="rect" style="width: 60px; height: 24px" />
            </div>
          </div>
        </div>
      </template>
      <template #default>
        <template v-if="questions.length > 0">
          <div
            v-for="question in questions"
            :key="question.id"
            class="question-card"
          >
            <div class="card-stats">
              <div class="stat-item">
                <span class="stat-value">{{ question.vote_count }}</span>
                <span class="stat-label">票</span>
              </div>
              <div
                :class="['stat-item', 'answer-count', { accepted: question.accepted_answer_id !== null }]"
              >
                <el-icon v-if="question.accepted_answer_id !== null"><CircleCheck /></el-icon>
                <span class="stat-value">{{ question.answer_count }}</span>
                <span class="stat-label">回答</span>
              </div>
            </div>
            <div class="card-content">
              <router-link
                :to="`/questions/${question.id}`"
                class="question-title"
              >
                {{ question.title }}
              </router-link>
              <div class="question-meta">
                <TagList :tags="question.tags" />
                <div class="meta-info">
                  <span class="author">
                    <router-link :to="`/users/${question.author.id}`">
                      {{ question.author.username }}
                    </router-link>
                    <span class="reputation">{{ question.author.reputation }}</span>
                  </span>
                  <span class="time">{{ formatTime(question.created_at) }}</span>
                </div>
              </div>
            </div>
          </div>
        </template>
        <el-empty v-else description="暂无问题" />
      </template>
    </el-skeleton>
  </div>
</template>

<script setup lang="ts">
import { CircleCheck } from '@element-plus/icons-vue'
import type { Question } from '@/types'
import TagList from './TagList.vue'

defineProps<{
  questions: Question[]
  loading: boolean
}>()

function formatTime(dateStr: string): string {
  const date = new Date(dateStr)
  const now = new Date()
  const diffMs = now.getTime() - date.getTime()
  const diffMins = Math.floor(diffMs / 60000)
  const diffHours = Math.floor(diffMs / 3600000)
  const diffDays = Math.floor(diffMs / 86400000)

  if (diffMins < 1) return '刚刚'
  if (diffMins < 60) return `${diffMins} 分钟前`
  if (diffHours < 24) return `${diffHours} 小时前`
  if (diffDays < 30) return `${diffDays} 天前`

  return date.toLocaleDateString('zh-CN', {
    year: 'numeric',
    month: 'short',
    day: 'numeric',
  })
}
</script>

<style scoped>
.question-list {
  display: flex;
  flex-direction: column;
}

.question-card {
  display: flex;
  gap: 16px;
  padding: 16px;
  border-bottom: 1px solid #ebeef5;
  transition: background-color 0.2s;
}

.question-card:hover {
  background-color: #f5f7fa;
}

.card-stats {
  display: flex;
  flex-direction: column;
  gap: 8px;
  min-width: 70px;
  align-items: flex-end;
}

.stat-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 4px 8px;
  border-radius: 4px;
  background: #f5f7fa;
}

.stat-value {
  font-size: 16px;
  font-weight: 600;
  color: #303133;
}

.stat-label {
  font-size: 12px;
  color: #909399;
}

.answer-count.accepted {
  background: #f0f9eb;
  color: #67c23a;
}

.answer-count.accepted .stat-value {
  color: #67c23a;
}

.card-content {
  flex: 1;
  min-width: 0;
}

.question-title {
  font-size: 16px;
  font-weight: 500;
  color: #303133;
  text-decoration: none;
  display: block;
  margin-bottom: 8px;
  line-height: 1.4;
}

.question-title:hover {
  color: #409eff;
}

.question-meta {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.meta-info {
  display: flex;
  align-items: center;
  justify-content: space-between;
  font-size: 13px;
  color: #909399;
}

.author a {
  color: #409eff;
  text-decoration: none;
}

.author a:hover {
  color: #66b1ff;
}

.reputation {
  margin-left: 4px;
  color: #e6a23c;
  font-weight: 500;
}

.skeleton-card {
  pointer-events: none;
}
</style>
