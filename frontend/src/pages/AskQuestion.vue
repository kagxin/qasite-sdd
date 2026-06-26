<template>
  <div class="ask-question-page">
    <h1 class="page-title">提出问题</h1>

    <el-card shadow="never">
      <el-form
        ref="formRef"
        :model="form"
        :rules="rules"
        label-position="top"
        size="large"
      >
        <el-form-item label="标题" prop="title">
          <el-input
            v-model="form.title"
            placeholder="请输入问题标题，简明扼要地描述你的问题"
            maxlength="150"
            show-word-limit
          />
        </el-form-item>

        <el-form-item label="内容" prop="body">
          <div class="editor-container">
            <div class="editor-tabs">
              <el-radio-group v-model="editorMode" size="small">
                <el-radio-button value="edit">编辑</el-radio-button>
                <el-radio-button value="preview">预览</el-radio-button>
                <el-radio-button value="split">分屏</el-radio-button>
              </el-radio-group>
            </div>

            <div :class="['editor-body', `mode-${editorMode}`]">
              <!-- Edit panel -->
              <div v-show="editorMode !== 'preview'" class="editor-panel">
                <el-input
                  ref="editorRef"
                  v-model="form.body"
                  type="textarea"
                  :rows="15"
                  placeholder="请输入问题内容，支持 Markdown 格式..."
                  resize="vertical"
                />
                <div class="editor-toolbar">
                  <span class="toolbar-hint">支持 Markdown 语法</span>
                </div>
              </div>

              <!-- Preview panel -->
              <div v-show="editorMode !== 'edit'" class="preview-panel">
                <div v-if="form.body" class="markdown-body" v-html="renderedBody"></div>
                <el-empty v-else description="暂无内容" :image-size="80" />
              </div>
            </div>
          </div>
        </el-form-item>

        <el-form-item label="标签" prop="tags">
          <div class="tags-input">
            <el-tag
              v-for="tag in form.tags"
              :key="tag"
              closable
              type="primary"
              class="tag-item"
              @close="removeTag(tag)"
            >
              {{ tag }}
            </el-tag>
            <el-input
              v-if="tagInputVisible"
              ref="tagInputRef"
              v-model="tagInputValue"
              size="small"
              class="tag-input"
              placeholder="输入标签后按回车"
              @keyup.enter="confirmTag"
              @blur="confirmTag"
            />
            <el-button
              v-else-if="form.tags.length < 5"
              size="small"
              class="add-tag-button"
              @click="showTagInput"
            >
              + 添加标签
            </el-button>
          </div>
          <div class="tag-hint">
            最多添加5个标签，用逗号分隔或逐个添加
          </div>
        </el-form-item>

        <el-form-item>
          <div class="form-actions">
            <el-button
              type="primary"
              size="large"
              :loading="loading"
              @click="handleSubmit"
            >
              发布问题
            </el-button>
            <el-button size="large" @click="handleCancel">取消</el-button>
          </div>
        </el-form-item>
      </el-form>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, nextTick, computed } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, type FormInstance, type FormRules } from 'element-plus'
import { questionApi } from '@/api/question'

const router = useRouter()

const formRef = ref<FormInstance>()
const editorRef = ref()
const tagInputRef = ref()
const loading = ref(false)
const editorMode = ref<'edit' | 'preview' | 'split'>('edit')
const tagInputVisible = ref(false)
const tagInputValue = ref('')

const form = reactive({
  title: '',
  body: '',
  tags: [] as string[],
})

const rules: FormRules = {
  title: [
    { required: true, message: '请输入问题标题', trigger: 'blur' },
    { min: 10, max: 150, message: '标题长度应在10-150个字符之间', trigger: 'blur' },
  ],
  body: [
    { required: true, message: '请输入问题内容', trigger: 'blur' },
    { min: 20, message: '内容长度不能少于20个字符', trigger: 'blur' },
  ],
}

// Simple markdown to HTML renderer (basic subset)
const renderedBody = computed(() => {
  let html = form.body
    // Escape HTML
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    // Code blocks
    .replace(/```([\s\S]*?)```/g, '<pre><code>$1</code></pre>')
    // Inline code
    .replace(/`([^`]+)`/g, '<code>$1</code>')
    // Bold
    .replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>')
    // Italic
    .replace(/\*(.+?)\*/g, '<em>$1</em>')
    // Links
    .replace(/\[([^\]]+)\]\(([^)]+)\)/g, '<a href="$2" target="_blank">$1</a>')
    // Headings
    .replace(/^### (.+)$/gm, '<h3>$1</h3>')
    .replace(/^## (.+)$/gm, '<h2>$1</h2>')
    .replace(/^# (.+)$/gm, '<h1>$1</h1>')
    // Unordered list
    .replace(/^- (.+)$/gm, '<li>$1</li>')
    .replace(/(<li>.*<\/li>)/s, '<ul>$1</ul>')
    // Blockquote
    .replace(/^> (.+)$/gm, '<blockquote>$1</blockquote>')
    // Horizontal rule
    .replace(/^---$/gm, '<hr />')
    // Line breaks
    .replace(/\n/g, '<br />')

  return html
})

function showTagInput() {
  tagInputVisible.value = true
  nextTick(() => {
    tagInputRef.value?.focus()
  })
}

function confirmTag() {
  const value = tagInputValue.value.trim()
  if (value) {
    // Support comma-separated input
    const tags = value.split(',').map(t => t.trim()).filter(Boolean)
    for (const tag of tags) {
      if (form.tags.length >= 5) {
        ElMessage.warning('最多添加5个标签')
        break
      }
      if (!form.tags.includes(tag)) {
        if (tag.length > 20) {
          ElMessage.warning('标签长度不能超过20个字符')
          continue
        }
        form.tags.push(tag)
      }
    }
  }
  tagInputVisible.value = false
  tagInputValue.value = ''
}

function removeTag(tag: string) {
  form.tags = form.tags.filter(t => t !== tag)
}

async function handleSubmit() {
  if (!formRef.value) return

  await formRef.value.validate(async (valid) => {
    if (!valid) return

    if (form.tags.length === 0) {
      ElMessage.warning('请至少添加一个标签')
      return
    }

    loading.value = true
    try {
      const createdQuestion = await questionApi.createQuestion({
        title: form.title,
        body: form.body,
        tags: form.tags,
      })
      ElMessage.success('问题发布成功')
      router.push(`/questions/${createdQuestion.id}`)
    } catch (error: any) {
      const message = error.response?.data?.message || '发布失败，请稍后重试'
      ElMessage.error(message)
    } finally {
      loading.value = false
    }
  })
}

function handleCancel() {
  router.back()
}
</script>

<style scoped>
.ask-question-page {
  max-width: 860px;
  margin: 0 auto;
}

.page-title {
  font-size: 24px;
  font-weight: 600;
  color: #303133;
  margin-bottom: 20px;
}

.editor-container {
  width: 100%;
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
  min-height: 300px;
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

.editor-body.mode-split {
  border-top: none;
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
  max-height: 400px;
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

.tags-input {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  align-items: center;
}

.tag-item {
  margin: 0;
}

.tag-input {
  width: 120px;
}

.add-tag-button {
  border-style: dashed;
}

.tag-hint {
  margin-top: 8px;
  font-size: 12px;
  color: #909399;
}

.form-actions {
  display: flex;
  gap: 12px;
}
</style>
