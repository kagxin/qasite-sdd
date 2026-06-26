<template>
  <div class="vote-buttons">
    <el-button
      :class="['vote-btn', { active: userVote === 1 }]"
      :icon="Top"
      circle
      @click="handleVote(1)"
    />
    <span class="vote-count">{{ displayCount }}</span>
    <el-button
      :class="['vote-btn', { active: userVote === -1 }]"
      :icon="Bottom"
      circle
      @click="handleVote(-1)"
    />
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { Top, Bottom } from '@element-plus/icons-vue'
import { voteApi } from '@/api/vote'
import { ElMessage } from 'element-plus'

const props = defineProps<{
  targetType: 'question' | 'answer'
  targetId: string
  currentVote: number
  userVote: 1 | -1 | 0
}>()

const emit = defineEmits<{
  'vote-change': [newVoteCount: number, newUserVote: 1 | -1 | 0]
}>()

const displayCount = computed(() => {
  return props.currentVote
})

async function handleVote(direction: 1 | -1) {
  try {
    if (props.userVote === direction) {
      // Clicking same direction = unvote
      await voteApi.unvote(props.targetType, props.targetId)
      emit('vote-change', props.currentVote - direction, 0)
    } else if (props.userVote === 0) {
      // No previous vote
      await voteApi.vote(props.targetType, props.targetId, direction)
      emit('vote-change', props.currentVote + direction, direction)
    } else {
      // Changing vote direction: unvote old + vote new
      // Net change is 2 * direction
      await voteApi.vote(props.targetType, props.targetId, direction)
      emit('vote-change', props.currentVote + direction * 2, direction)
    }
  } catch (error: unknown) {
    const message = error instanceof Error ? error.message : '投票失败'
    ElMessage.error(message)
  }
}
</script>

<style scoped>
.vote-buttons {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 4px;
}

.vote-btn {
  font-size: 18px;
  transition: all 0.2s;
}

.vote-btn.active {
  color: #409eff;
  border-color: #409eff;
  background-color: #ecf5ff;
}

.vote-btn:hover {
  color: #409eff;
  border-color: #409eff;
}

.vote-count {
  font-size: 20px;
  font-weight: 700;
  color: #303133;
  min-width: 30px;
  text-align: center;
  user-select: none;
}
</style>
