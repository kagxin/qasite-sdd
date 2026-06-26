<template>
  <div class="user-card" @click="navigateToUser">
    <el-card shadow="hover" class="card-body">
      <div class="user-info">
        <el-avatar :size="48" class="user-avatar">
          {{ user.username.charAt(0).toUpperCase() }}
        </el-avatar>
        <div class="user-details">
          <div class="username">{{ user.username }}</div>
          <div class="user-meta">
            <span class="reputation">
              <el-icon><Star /></el-icon>
              {{ user.reputation }} 声望
            </span>
            <span v-if="user.created_at" class="join-date">
              加入于 {{ formatDate(user.created_at) }}
            </span>
          </div>
        </div>
      </div>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { useRouter } from 'vue-router'
import { Star } from '@element-plus/icons-vue'
const props = defineProps<{
  user: {
    id: string
    username: string
    reputation: number
    created_at?: string
  }
}>()

const router = useRouter()

function navigateToUser() {
  router.push(`/users/${props.user.id}`)
}

function formatDate(dateStr: string): string {
  const date = new Date(dateStr)
  return date.toLocaleDateString('zh-CN', {
    year: 'numeric',
    month: 'long',
    day: 'numeric',
  })
}
</script>

<style scoped>
.user-card {
  cursor: pointer;
}

.card-body {
  transition: all 0.2s;
}

.card-body:hover {
  transform: translateY(-2px);
}

.user-info {
  display: flex;
  align-items: center;
  gap: 12px;
}

.user-avatar {
  background-color: #409eff;
  color: #fff;
  font-weight: bold;
  flex-shrink: 0;
}

.user-details {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.username {
  font-size: 16px;
  font-weight: 600;
  color: #303133;
}

.user-meta {
  display: flex;
  gap: 16px;
  font-size: 13px;
  color: #909399;
}

.reputation {
  display: flex;
  align-items: center;
  gap: 4px;
  color: #e6a23c;
}
</style>
