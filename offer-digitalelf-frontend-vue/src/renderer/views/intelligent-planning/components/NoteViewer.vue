<template>
  <div class="note-viewer">
    <template v-if="note">
      <div v-if="note.folder && note.folder !== '.'" class="note-folder">{{ note.folder }}</div>
      <h2 class="note-title text-h2">{{ note.title }}</h2>
      <MarkdownRenderer
        :content="note.content"
        :allNotes="allNotes"
        :images="images"
        @navigate="(title) => $emit('navigate', title)"
      />
    </template>
    <div v-else class="placeholder text-body">
      请从左侧列表选择一篇笔记
    </div>
  </div>
</template>

<!--
  NoteViewer.vue —— 笔记内容查看器（右侧主区域）
  展示选中笔记的文件夹路径、标题和 Markdown 渲染内容

  Props:
    note: Object     —— 当前笔记对象 { id, title, folder, content, links }
    allNotes: Array  —— 所有笔记列表
    images: Object   —— 图片映射表
  Emits:
    navigate —— 点击 Wiki 链接时触发，传递目标标题
-->
<script setup>
import MarkdownRenderer from './MarkdownRenderer.vue'

defineProps({
  note: { type: Object, default: null },
  allNotes: { type: Array, default: () => [] },
  images: { type: Object, default: () => ({}) }
})

defineEmits(['navigate'])
</script>

<style scoped>
.note-viewer {
  padding: 24px 32px;
  height: 100%;
  overflow-y: auto;
}

.note-folder {
  color: #595959;
  font-size: 12px;
  margin-bottom: 4px;
  font-family: Inter, sans-serif;
}

.note-title {
  color: #ffffff;
  margin-bottom: 20px;
  padding-bottom: 12px;
  border-bottom: 1px solid rgba(26, 95, 255, 0.12);
}

.placeholder {
  color: #595959;
  font-size: 16px;
  display: flex;
  align-items: center;
  justify-content: center;
  height: 200px;
}

.note-viewer::-webkit-scrollbar {
  width: 6px;
}

.note-viewer::-webkit-scrollbar-track {
  background: transparent;
}

.note-viewer::-webkit-scrollbar-thumb {
  background: rgba(26, 95, 255, 0.2);
  border-radius: 3px;
}
</style>
