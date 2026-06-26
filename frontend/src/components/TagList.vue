<template>
  <div class="tag-list">
    <el-tag
      v-for="tag in tags"
      :key="tag.id"
      class="tag-item"
      type="primary"
      effect="plain"
      @click="navigateToTag(tag.name)"
    >
      {{ tag.name }}
    </el-tag>
  </div>
</template>

<script setup lang="ts">
import { useRouter } from 'vue-router'

defineProps<{
  tags: { id: string; name: string }[]
}>()

const router = useRouter()

function navigateToTag(tagName: string) {
  router.push({ path: '/', query: { tag: tagName } })
}
</script>

<style scoped>
.tag-list {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
}

.tag-item {
  cursor: pointer;
  transition: all 0.2s;
}

.tag-item:hover {
  opacity: 0.8;
  transform: translateY(-1px);
}
</style>
