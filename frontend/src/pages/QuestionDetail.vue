<template>
  <div class="question-detail-page">
    <!-- Loading state -->
    <div v-if="loading" v-loading="true" class="loading-container"></div>

    <template v-else-if="question">
      <!-- Question header -->
      <div class="question-header">
        <h1 class="question-title">{{ question.title }}</h1>
        <div class="question-info">
          <span class="info-item">
            <el-icon><View /></el-icon>
            提问于 {{ formatDate(question.created_at) }}
          </span>
          <span class="info-item">
            <el-icon><ChatDotRound /></el-icon>
            {{ question.answer_count }} 个回答
          </span>
        </div>
      </div>

      <!-- Question body -->
      <el-card class="question-card" shadow="never">
        <div class="post-layout">
          <!-- Vote controls -->
          <div class="vote-controls">
            <el-button
              :type="userVote === 1 ? 'primary' : 'default'"
              circle
              @click="handleVoteQuestion(1)"
            >
              <el-icon><Top /></el-icon>
            </el-button>
            <span class="vote-count" :class="{ positive: question.vote_count > 0, negative: question.vote_count < 0 }">
              {{ question.vote_count }}
            </span>
            <el-button
              :type="userVote === -1 ? 'danger' : 'default'"
              circle
              @click="handleVoteQuestion(-1)"
            >
              <el-icon><Bottom /></el-icon>
            </el-button>
          </div>

          <!-- Question content -->
          <div class="post-content">
            <div class="body-html" v-html="question.body_html"></div>

            <!-- Tags -->
            <div class="question-tags">
              <router-link
                v-for="tag in question.tags"
                :key="tag.id"
                :to="`/?tag=${tag.name}`"
              >
                <el-tag type="info" class="tag-item">{{ tag.name }}</el-tag>
              </router-link>
            </div>

            <!-- Author info -->
            <div class="author-card">
              <div class="author-info">
                <div class="author-details">
                  <span class="asked-label">提问者</span>
                  <router-link :to="`/users/${question.author.id}`" class="author-name">
                    {{ question.author.username }}
                  </router-link>
                  <span class="author-reputation">
                    <el-icon><TrophyBase /></el-icon>
                    {{ question.author.reputation }}
                  </span>
                </div>
              </div>
            </div>
          </div>
        </div>
      </el-card>

      <!-- Answers section -->
      <div class="answers-section">
        <h2 class="answers-title">
          {{ answers.length }} 个回答
        </h2>

        <template v-if="answers.length > 0">
          <el-card
            v-for="answer in answers"
            :key="answer.id"
            class="answer-card"
            shadow="never"
            :class="{ 'accepted-answer': answer.is_accepted }"
          >
            <div class="post-layout">
              <!-- Vote controls -->
              <div class="vote-controls">
                <el-button
                  :type="answerVoteMap[answer.id] === 1 ? 'primary' : 'default'"
                  circle
                  @click="handleVoteAnswer(answer.id, 1)"
                >
                  <el-icon><Top /></el-icon>
                </el-button>
                <span
                  class="vote-count"
                  :class="{ positive: answer.vote_count > 0, negative: answer.vote_count < 0 }"
                >
                  {{ answer.vote_count }}
                </span>
                <el-button
                  :type="answerVoteMap[answer.id] === -1 ? 'danger' : 'default'"
                  circle
                  @click="handleVoteAnswer(answer.id, -1)"
                >
                  <el-icon><Bottom /></el-icon>
                </el-button>

                <!-- Accept button -->
                <el-button
                  v-if="isQuestionAuthor && question.accepted_answer_id === null"
                  type="success"
                  circle
                  class="accept-button"
                  @click="handleAcceptAnswer(answer.id)"
                >
                  <el-icon><Check /></el-icon>
                </el-button>
                <div
                  v-else-if="answer.is_accepted"
                  class="accepted-badge"
                >
                  <el-icon><CircleCheck /></el-icon>
                  <span>已采纳</span>
                </div>
              </div>

              <!-- Answer content -->
              <div class="post-content">
                <div class="body-html" v-html="answer.body_html"></div>

                <div class="author-card">
                  <div class="author-info">
                    <div class="author-details">
                      <span class="answered-label">回答于 {{ formatDate(answer.created_at) }}</span>
                      <router-link :to="`/users/${answer.author.id}`" class="author-name">
                        {{ answer.author.username }}
                      </router-link>
                      <span class="author-reputation">
                        <el-icon><TrophyBase /></el-icon>
                        {{ answer.author.reputation }}
                      </span>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </el-card>
        </template>

        <el-empty v-else description="暂无回答" />
      </div>

      <!-- Post answer section -->
      <div class="post-answer-section">
        <template v-if="authStore.isAuthenticated">
          <h2 class="answer-form-title">撰写回答</h2>
          <el-card shadow="never">
            <div class="answer-editor">
              <div class="editor-tabs">
                <el-radio-group v-model="answerEditorMode" size="small">
                  <el-radio-button value="edit">编辑</el-radio-button>
                  <el-radio-button value="preview">预览</el-radio-button>
                  <el-radio-button value="split">分屏</el-radio-button>
                </el-radio-group>
              </div>

              <div :class="['editor-body', `mode-${answerEditorMode}`]">
                <div v-show="answerEditorMode !== 'preview'" class="editor-panel">
                  <el-input
                    v-model="answerBody"
                    type="textarea"
                    :rows="10"
                    placeholder="请输入你的回答，支持 Markdown 格式..."
                    resize="vertical"
                  />
                  <div class="editor-toolbar">
                    <span class="toolbar-hint">支持 Markdown 语法</span>
                  </div>
                </div>

                <div v-show="answerEditorMode !== 'edit'" class="preview-panel">
                  <div v-if="answerBody" class="markdown-body" v-html="renderedAnswerBody"></div>
                  <el-empty v-else description="暂无内容" :image-size="80" />
                </div>
              </div>
            </div>

            <div class="answer-actions">
              <el-button
                type="primary"
                size="large"
                :loading="answerSubmitting"
                :disabled="!answerBody.trim()"
                @click="handleSubmitAnswer"
              >
                发布回答
              </el-button>
            </div>
          </el-card>
        </template>

        <el-card v-else shadow="never" class="login-prompt">
          <div class="login-prompt-content">
            <el-icon class="login-prompt-icon"><InfoFilled /></el-icon>
            <p>登录后即可回答</p>
            <el-button type="primary" @click="router.push('/login')">去登录</el-button>
          </div>
        </el-card>
      </div>
    </template>

    <el-empty v-else description="问题不存在或已被删除" />
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import {
  View,
  ChatDotRound,
  Top,
  Bottom,
  Check,
  CircleCheck,
  TrophyBase,
  InfoFilled,
} from '@element-plus/icons-vue'
import { useAuthStore } from '@/stores/auth'
import { questionApi } from '@/api/question'
import { answerApi } from '@/api/answer'
import { voteApi } from '@/api/vote'
import type { Question, Answer } from '@/types'

const props = defineProps<{
  id: string
}>()

const route = useRoute()
const router = useRouter()
const authStore = useAuthStore()

const loading = ref(true)
const question = ref<Question | null>(null)
const answers = ref<Answer[]>([])
const userVote = ref<1 | -1 | null>(null)
const answerVoteMap = ref<Record<string, 1 | -1 | null>>({})
const answerBody = ref('')
const answerEditorMode = ref<'edit' | 'preview' | 'split'>('edit')
const answerSubmitting = ref(false)

const questionId = computed(() => props.id || (route.params.id as string))

const isQuestionAuthor = computed(() => {
  if (!authStore.user || !question.value) return false
  return authStore.user.id === question.value.author.id
})

function formatDate(dateStr: string): string {
  const date = new Date(dateStr)
  return date.toLocaleDateString('zh-CN', {
    year: 'numeric',
    month: 'long',
    day: 'numeric',
    hour: '2-digit',
    minute: '2-digit',
  })
}

// Simple markdown to HTML renderer
const renderedAnswerBody = computed(() => {
  let html = answerBody.value
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/```([\s\S]*?)```/g, '<pre><code>$1</code></pre>')
    .replace(/`([^`]+)`/g, '<code>$1</code>')
    .replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>')
    .replace(/\*(.+?)\*/g, '<em>$1</em>')
    .replace(/\[([^\]]+)\]\(([^)]+)\)/g, '<a href="$2" target="_blank">$1</a>')
    .replace(/^### (.+)$/gm, '<h3>$1</h3>')
    .replace(/^## (.+)$/gm, '<h2>$1</h2>')
    .replace(/^# (.+)$/gm, '<h1>$1</h1>')
    .replace(/^- (.+)$/gm, '<li>$1</li>')
    .replace(/(<li>.*<\/li>)/s, '<ul>$1</ul>')
    .replace(/^> (.+)$/gm, '<blockquote>$1</blockquote>')
    .replace(/^---$/gm, '<hr />')
    .replace(/\n/g, '<br />')
  return html
})

async function fetchQuestion() {
  loading.value = true
  try {
    const data = await questionApi.getQuestion(questionId.value)
    question.value = data
  } catch (error) {
    ElMessage.error('加载问题失败')
    question.value = null
  } finally {
    loading.value = false
  }
}

async function fetchAnswers() {
  try {
    const response = await answerApi.getAnswers(questionId.value)
    answers.value = response.data
  } catch (error) {
    ElMessage.error('加载回答失败')
  }
}

async function handleVoteQuestion(direction: 1 | -1) {
  if (!authStore.isAuthenticated) {
    ElMessage.warning('请先登录后再投票')
    router.push('/login')
    return
  }

  if (!question.value) return

  try {
    if (userVote.value === direction) {
      await voteApi.unvote('question', question.value.id)
      userVote.value = null
      question.value.vote_count -= direction
    } else {
      await voteApi.vote('question', question.value.id, direction)
      const oldVote = userVote.value
      userVote.value = direction
      // Adjust vote count
      if (oldVote) {
        question.value.vote_count += direction * 2
      } else {
        question.value.vote_count += direction
      }
    }
  } catch (error: any) {
    ElMessage.error(error.response?.data?.message || '投票失败')
  }
}

async function handleVoteAnswer(answerId: string, direction: 1 | -1) {
  if (!authStore.isAuthenticated) {
    ElMessage.warning('请先登录后再投票')
    router.push('/login')
    return
  }

  const answer = answers.value.find(a => a.id === answerId)
  if (!answer) return

  try {
    const currentVote = answerVoteMap.value[answerId] || null
    if (currentVote === direction) {
      await voteApi.unvote('answer', answerId)
      answerVoteMap.value[answerId] = null
      answer.vote_count -= direction
    } else {
      await voteApi.vote('answer', answerId, direction)
      answerVoteMap.value[answerId] = direction
      if (currentVote) {
        answer.vote_count += direction * 2
      } else {
        answer.vote_count += direction
      }
    }
  } catch (error: any) {
    ElMessage.error(error.response?.data?.message || '投票失败')
  }
}

async function handleAcceptAnswer(answerId: string) {
  if (!question.value) return

  try {
    await questionApi.updateAcceptedAnswer(question.value.id, answerId)

    // Update local state
    question.value.accepted_answer_id = answerId
    answers.value.forEach(a => {
      a.is_accepted = a.id === answerId
    })

    ElMessage.success('已采纳该回答')
  } catch (error: any) {
    ElMessage.error(error.response?.data?.message || '操作失败')
  }
}

async function handleSubmitAnswer() {
  if (!answerBody.value.trim()) {
    ElMessage.warning('请输入回答内容')
    return
  }

  answerSubmitting.value = true
  try {
    const newAnswer = await answerApi.createAnswer(questionId.value, {
      body: answerBody.value,
    })
    answers.value.push(newAnswer)
    answerBody.value = ''
    ElMessage.success('回答发布成功')

    // Update answer count
    if (question.value) {
      question.value.answer_count++
    }
  } catch (error: any) {
    ElMessage.error(error.response?.data?.message || '发布失败，请稍后重试')
  } finally {
    answerSubmitting.value = false
  }
}

onMounted(() => {
  fetchQuestion()
  fetchAnswers()
})

watch(
  () => props.id,
  () => {
    fetchQuestion()
    fetchAnswers()
  }
)
</script>

<style scoped>
.question-detail-page {
  max-width: 960px;
  margin: 0 auto;
}

.loading-container {
  min-height: 400px;
}

.question-header {
  margin-bottom: 20px;
}

.question-title {
  font-size: 24px;
  font-weight: 600;
  color: #303133;
  line-height: 1.4;
  margin-bottom: 8px;
}

.question-info {
  display: flex;
  gap: 16px;
  font-size: 13px;
  color: #909399;
}

.info-item {
  display: flex;
  align-items: center;
  gap: 4px;
}

.post-layout {
  display: flex;
  gap: 20px;
}

.vote-controls {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 8px;
  min-width: 40px;
  padding-top: 4px;
}

.vote-count {
  font-size: 20px;
  font-weight: 600;
  color: #606266;
}

.vote-count.positive {
  color: #409eff;
}

.vote-count.negative {
  color: #f56c6c;
}

.accept-button {
  margin-top: 8px;
}

.accepted-badge {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 2px;
  color: #67c23a;
  font-size: 12px;
  margin-top: 8px;
}

.accepted-badge .el-icon {
  font-size: 24px;
}

.post-content {
  flex: 1;
  min-width: 0;
}

.body-html {
  font-size: 15px;
  line-height: 1.8;
  color: #303133;
  word-wrap: break-word;
}

.body-html :deep(pre) {
  background: #f5f7fa;
  padding: 16px;
  border-radius: 4px;
  overflow-x: auto;
  margin: 12px 0;
}

.body-html :deep(code) {
  background: #f0f2f5;
  padding: 2px 6px;
  border-radius: 3px;
  font-family: 'SFMono-Regular', Consolas, 'Liberation Mono', Menlo, monospace;
  font-size: 14px;
}

.body-html :deep(pre code) {
  background: none;
  padding: 0;
}

.body-html :deep(blockquote) {
  border-left: 4px solid #dcdfe6;
  padding-left: 16px;
  color: #606266;
  margin: 12px 0;
}

.question-tags {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin-top: 16px;
  padding-top: 16px;
  border-top: 1px solid #ebeef5;
}

.tag-item {
  cursor: pointer;
}

.author-card {
  margin-top: 16px;
  padding-top: 16px;
  border-top: 1px solid #ebeef5;
}

.author-info {
  display: flex;
  justify-content: flex-end;
}

.author-details {
  background: #f5f7fa;
  padding: 12px 16px;
  border-radius: 4px;
  display: flex;
  flex-direction: column;
  gap: 4px;
  min-width: 200px;
}

.asked-label,
.answered-label {
  font-size: 12px;
  color: #909399;
}

.author-name {
  font-size: 14px;
  font-weight: 500;
  color: #409eff;
  text-decoration: none;
}

.author-name:hover {
  color: #66b1ff;
}

.author-reputation {
  display: flex;
  align-items: center;
  gap: 4px;
  font-size: 13px;
  color: #606266;
  font-weight: 500;
}

/* Answers section */
.answers-section {
  margin-top: 32px;
}

.answers-title {
  font-size: 20px;
  font-weight: 600;
  color: #303133;
  margin-bottom: 16px;
}

.answer-card {
  margin-bottom: 16px;
}

.answer-card.accepted-answer {
  border-color: #67c23a;
  background: #f0f9eb;
}

/* Answer editor */
.post-answer-section {
  margin-top: 32px;
}

.answer-form-title {
  font-size: 20px;
  font-weight: 600;
  color: #303133;
  margin-bottom: 16px;
}

.answer-editor {
  border: 1px solid #dcdfe6;
  border-radius: 4px;
  overflow: hidden;
}

.editor-tabs {
  padding: 8px 12px;
  background: #f5f7fa;
  border-bottom: 1px solid #dcdfe6;
}

.editor-body {
  display: flex;
  min-height: 200px;
}

.editor-body.mode-edit .editor-panel {
  flex: 1;
}

.editor-body.mode-preview .preview-panel {
  flex: 1;
}

.editor-body.mode-split .editor-panel,
.editor-body.mode-split .preview-panel {
  flex: 1;
}

.editor-panel {
  display: flex;
  flex-direction: column;
}

.editor-panel :deep(.el-textarea__inner) {
  border: none;
  border-radius: 0;
  box-shadow: none;
  padding: 12px;
  font-family: 'SFMono-Regular', Consolas, 'Liberation Mono', Menlo, monospace;
  font-size: 14px;
  line-height: 1.6;
}

.editor-toolbar {
  padding: 6px 12px;
  background: #fafafa;
  border-top: 1px solid #ebeef5;
}

.toolbar-hint {
  font-size: 12px;
  color: #909399;
}

.preview-panel {
  padding: 12px;
  overflow-y: auto;
  max-height: 300px;
  border-left: 1px solid #dcdfe6;
}

.mode-edit .preview-panel {
  display: none;
}

.mode-preview .editor-panel {
  display: none;
}

.mode-preview .preview-panel {
  border-left: none;
}

.markdown-body {
  font-size: 14px;
  line-height: 1.8;
  color: #303133;
}

.markdown-body :deep(h1),
.markdown-body :deep(h2),
.markdown-body :deep(h3) {
  margin: 16px 0 8px;
  font-weight: 600;
}

.markdown-body :deep(pre) {
  background: #f5f7fa;
  padding: 12px;
  border-radius: 4px;
  overflow-x: auto;
}

.markdown-body :deep(code) {
  background: #f0f2f5;
  padding: 2px 6px;
  border-radius: 3px;
  font-family: 'SFMono-Regular', Consolas, 'Liberation Mono', Menlo, monospace;
  font-size: 13px;
}

.markdown-body :deep(blockquote) {
  border-left: 4px solid #dcdfe6;
  padding-left: 12px;
  color: #606266;
  margin: 8px 0;
}

.answer-actions {
  margin-top: 16px;
}

/* Login prompt */
.login-prompt {
  text-align: center;
}

.login-prompt-content {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 12px;
  padding: 20px;
}

.login-prompt-icon {
  font-size: 32px;
  color: #909399;
}

.login-prompt-content p {
  font-size: 16px;
  color: #606266;
}
</style>
