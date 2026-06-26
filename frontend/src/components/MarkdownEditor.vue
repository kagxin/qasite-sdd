<template>
  <div class="markdown-editor">
    <div class="editor-toolbar">
      <el-button-group>
        <el-button size="small" @click="insertMarkdown('bold')" title="粗体">
          <strong>B</strong>
        </el-button>
        <el-button size="small" @click="insertMarkdown('italic')" title="斜体">
          <em>I</em>
        </el-button>
        <el-button size="small" @click="insertMarkdown('code')" title="代码">
          &lt;/&gt;
        </el-button>
        <el-button size="small" @click="insertMarkdown('link')" title="链接">
          <el-icon><Link /></el-icon>
        </el-button>
      </el-button-group>
      <el-radio-group v-model="viewMode" size="small" class="view-toggle">
        <el-radio-button value="edit">编辑</el-radio-button>
        <el-radio-button value="preview">预览</el-radio-button>
        <el-radio-button value="split">分屏</el-radio-button>
      </el-radio-group>
    </div>
    <div :class="['editor-body', `mode-${viewMode}`]">
      <div v-if="viewMode !== 'preview'" class="editor-pane">
        <textarea
          ref="textareaRef"
          :value="modelValue"
          :placeholder="placeholder || '输入 Markdown 内容...'"
          class="editor-textarea"
          @input="handleInput"
        ></textarea>
      </div>
      <div v-if="viewMode !== 'edit'" class="preview-pane">
        <div class="preview-label">预览</div>
        <MarkdownPreview :content="modelValue" />
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { Link } from '@element-plus/icons-vue'
import MarkdownPreview from './MarkdownPreview.vue'

defineProps<{
  modelValue: string
  placeholder?: string
}>()

const emit = defineEmits<{
  'update:modelValue': [value: string]
}>()

const textareaRef = ref<HTMLTextAreaElement | null>(null)
const viewMode = ref<'edit' | 'preview' | 'split'>('split')

function handleInput(event: Event) {
  const target = event.target as HTMLTextAreaElement
  emit('update:modelValue', target.value)
}

function insertMarkdown(type: string) {
  const textarea = textareaRef.value
  if (!textarea) return

  const start = textarea.selectionStart
  const end = textarea.selectionEnd
  const text = textarea.value
  const selected = text.substring(start, end)

  let before = ''
  let after = ''
  let defaultText = ''

  switch (type) {
    case 'bold':
      before = '**'
      after = '**'
      defaultText = '粗体文本'
      break
    case 'italic':
      before = '*'
      after = '*'
      defaultText = '斜体文本'
      break
    case 'code':
      if (selected.includes('\n')) {
        before = '```\n'
        after = '\n```'
        defaultText = '代码'
      } else {
        before = '`'
        after = '`'
        defaultText = '代码'
      }
      break
    case 'link':
      before = '['
      after = '](url)'
      defaultText = '链接文本'
      break
  }

  const insertText = selected || defaultText
  const newText = text.substring(0, start) + before + insertText + after + text.substring(end)

  emit('update:modelValue', newText)

  // Restore cursor position
  setTimeout(() => {
    textarea.focus()
    const newCursorPos = start + before.length + insertText.length
    textarea.setSelectionRange(
      start + before.length,
      start + before.length + insertText.length
    )
  }, 0)
}
</script>

<style scoped>
.markdown-editor {
  border: 1px solid #dcdfe6;
  border-radius: 6px;
  overflow: hidden;
  background: #fff;
}

.editor-toolbar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 8px 12px;
  background: #f5f7fa;
  border-bottom: 1px solid #dcdfe6;
}

.view-toggle {
  margin-left: 12px;
}

.editor-body {
  display: flex;
  min-height: 300px;
}

.editor-body.mode-edit .editor-pane,
.editor-body.mode-preview .preview-pane {
  width: 100%;
}

.editor-body.mode-split .editor-pane,
.editor-body.mode-split .preview-pane {
  width: 50%;
}

.editor-pane {
  border-right: 1px solid #dcdfe6;
}

.editor-textarea {
  width: 100%;
  height: 100%;
  min-height: 300px;
  padding: 16px;
  border: none;
  outline: none;
  resize: vertical;
  font-family: 'SFMono-Regular', Consolas, 'Liberation Mono', Menlo, monospace;
  font-size: 14px;
  line-height: 1.6;
  color: #303133;
  background: #fff;
}

.editor-textarea::placeholder {
  color: #c0c4cc;
}

.preview-pane {
  padding: 16px;
  overflow-y: auto;
  max-height: 500px;
  background: #fff;
}

.preview-label {
  font-size: 12px;
  color: #909399;
  margin-bottom: 12px;
  padding-bottom: 8px;
  border-bottom: 1px solid #ebeef5;
}
</style>
