<template>
  <div class="search-bar">
    <el-input
      :model-value="modelValue"
      placeholder="搜索问题..."
      clearable
      @update:model-value="handleInput"
      @keyup.enter="handleSearch"
    >
      <template #prefix>
        <el-icon><Search /></el-icon>
      </template>
      <template #append>
        <el-button @click="handleSearch">
          <el-icon><Search /></el-icon>
          搜索
        </el-button>
      </template>
    </el-input>
  </div>
</template>

<script setup lang="ts">
import { Search } from '@element-plus/icons-vue'

defineProps<{
  modelValue: string
}>()

const emit = defineEmits<{
  'update:modelValue': [value: string]
  search: []
}>()

function handleInput(value: string) {
  emit('update:modelValue', value)
}

function handleSearch() {
  emit('search')
}
</script>

<style scoped>
.search-bar {
  width: 100%;
  max-width: 600px;
}
</style>
