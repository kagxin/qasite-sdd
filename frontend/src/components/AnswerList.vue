<template>
  <div class="answer-list">
    <h3 class="answer-header">{{ answers.length }} 个回答</h3>
    <div
      v-for="answer in sortedAnswers"
      :key="answer.id"
      :class="['answer-item', { accepted: answer.is_accepted }]"
    >
      <div class="answer-vote">
        <VoteButton
          target-type="answer"
          :target-id="answer.id"
          :current-vote="answer.vote_count"
          :user-vote="0"
          @vote-change="(count: number) => handleVoteChange(answer.id, count)"
        />
        <div v-if="answer.is_accepted" class="accepted-badge">
          <el-icon :size="24"><CircleCheck /></el-icon>
          <span>已采纳</span>
        </div>
        <el-button
          v-if="canAccept && !answer.is_accepted"
          type="success"
          :icon="CircleCheck"
          circle
          size="small"
          class="accept-btn"
          @click="handleAccept(answer.id)"
          title="采纳此回答"
        />
      </div>
      <div class="answer-content">
        <MarkdownPreview :content="answer.body" />
        <div class="answer-footer">
          <div class="answer-meta">
            <span class="answer-time">
              回答于 {{ formatTime(answer.created_at) }}
            </span>
          </div>
          <UserCard :user="answer.author" />
        </div>
      </div>
    </div>
    <el-empty v-if="answers.length === 0" description="暂无回答，来抢沙发吧！" />
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { CircleCheck } from '@element-plus/icons-vue'
import type { Answer } from '@/types'
import VoteButton from './VoteButton.vue'
import UserCard from './UserCard.vue'
import MarkdownPreview from './MarkdownPreview.vue'

const props = defineProps<{
  answers: Answer[]
  questionAuthorId: string
}>()

const emit = defineEmits<{
  'accept-answer': [answerId: string]
  'vote-change': [answerId: string, newCount: number]
}>()

const canAccept = computed(() => {
  // This should be determined by the parent component based on auth state
  // For now we'll accept it as a prop-like check
  return true
})

const sortedAnswers = computed(() => {
  const sorted = [...props.answers]
  // Accepted answer first, then by vote count descending
  sorted.sort((a, b) => {
    if (a.is_accepted && !b.is_accepted) return -1
    if (!a.is_accepted && b.is_accepted) return 1
    return b.vote_count - a.vote_count
  })
  return sorted
})

function handleVoteChange(answerId: string, newCount: number) {
  emit('vote-change', answerId, newCount)
}

function handleAccept(answerId: string) {
  emit('accept-answer', answerId)
}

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
.answer-list {
  margin-top: 24px;
}

.answer-header {
  font-size: 18px;
  font-weight: 600;
  color: #303133;
  margin-bottom: 16px;
  padding-bottom: 12px;
  border-bottom: 2px solid #409eff;
}

.answer-item {
  display: flex;
  gap: 20px;
  padding: 20px;
  margin-bottom: 16px;
  background: #fff;
  border-radius: 8px;
  border: 1px solid #ebeef5;
  transition: all 0.2s;
}

.answer-item:hover {
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.06);
}

.answer-item.accepted {
  border-color: #67c23a;
  background: #f0f9eb;
}

.answer-vote {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 12px;
  min-width: 50px;
}

.accepted-badge {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 4px;
  color: #67c23a;
  font-size: 12px;
  font-weight: 500;
}

.accept-btn {
  opacity: 0.6;
  transition: opacity 0.2s;
}

.accept-btn:hover {
  opacity: 1;
}

.answer-content {
  flex: 1;
  min-width: 0;
}

.answer-footer {
  display: flex;
  justify-content: space-between;
  align-items: flex-end;
  margin-top: 20px;
  padding-top: 16px;
  border-top: 1px solid #ebeef5;
}

.answer-meta {
  font-size: 13px;
  color: #909399;
}
</style>
