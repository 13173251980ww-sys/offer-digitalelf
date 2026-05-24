<template>
  <div class="note-list">
    <div class="search-box">
      <input
        type="text"
        class="search-input text-body"
        placeholder="搜索笔记..."
        :value="searchQuery"
        @input="onSearch"
      />
    </div>
    <div class="list-items">
      <template v-for="group in groupedNotes" :key="group.key">
        <div
          v-if="group.folder"
          class="folder-header"
          @click="group.collapsed = !group.collapsed"
        >
          <span class="folder-arrow">{{ group.collapsed ? '▶' : '▼' }}</span>
          <span class="folder-name">{{ group.folder }}</span>
          <span class="folder-count">{{ group.notes.length }}</span>
        </div>
        <div v-if="!group.collapsed" class="folder-notes">
          <div
            v-for="note in group.notes"
            :key="note.id"
            class="list-item text-body"
            :class="{ active: note.id === selectedId }"
            @click="$emit('select', note)"
          >
            <span class="item-icon">--</span>
            <span class="item-title">{{ note.title }}</span>
          </div>
        </div>
      </template>
      <div v-if="groupedNotes.length === 0" class="empty-text text-body">
        暂无笔记
      </div>
    </div>
  </div>
</template>

<!--
  NoteList.vue —— 笔记列表组件（左侧边栏）
  按文件夹分组展示笔记，支持搜索过滤和展开/折叠文件夹

  Props:
    notes: Array       —— 笔记列表
    selectedId: String —— 当前选中的笔记 ID
    searchQuery: String —— 搜索关键词
  Emits:
    select —— 点击笔记时触发
    search —— 搜索内容变化时触发（防抖 200ms）
-->
<script setup>
import { computed } from 'vue'

const props = defineProps({
  notes: { type: Array, default: () => [] },
  selectedId: { type: String, default: '' },
  searchQuery: { type: String, default: '' }
})

const emit = defineEmits(['select', 'search'])

let debounceTimer = null

// collapse state per folder
const folderState = new Map()

const groupedNotes = computed(() => {
  const groups = new Map()
  for (const note of props.notes) {
    const folder = note.folder === '.' ? '' : note.folder
    if (!groups.has(folder)) {
      groups.set(folder, [])
    }
    groups.get(folder).push(note)
  }
  const result = []
  const sortedFolders = [...groups.keys()].sort()
  for (const folder of sortedFolders) {
    const notes = groups.get(folder)
    if (!folderState.has(folder)) {
      folderState.set(folder, false)
    }
    result.push({
      key: folder || '__root__',
      folder: folder || null,
      notes,
      collapsed: folderState.get(folder)
    })
  }
  return result
})

function onSearch(e) {
  const value = e.target.value
  clearTimeout(debounceTimer)
  debounceTimer = setTimeout(() => {
    emit('search', value)
  }, 200)
}
</script>

<style scoped>
.note-list {
  height: 100%;
  display: flex;
  flex-direction: column;
}

.search-box {
  padding: 16px;
  flex-shrink: 0;
}

.search-input {
  width: 100%;
  padding: 8px 12px;
  background: rgba(0, 39, 128, 0.06);
  border: 1px solid rgba(26, 95, 255, 0.1);
  border-radius: 8px;
  color: #bfbfbf;
  font-size: 14px;
  outline: none;
  transition: border-color 0.2s ease;
  box-sizing: border-box;
}

.search-input:focus {
  border-color: rgba(26, 95, 255, 0.3);
}

.search-input::placeholder {
  color: #595959;
}

.list-items {
  flex: 1;
  overflow-y: auto;
  padding: 0 8px 8px;
}

/* folder headers */
.folder-header {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 8px 10px 4px;
  cursor: pointer;
  color: #8c8c8c;
  font-size: 12px;
  font-weight: 600;
  user-select: none;
  transition: color 0.15s;
}
.folder-header:hover {
  color: #bfbfbf;
}
.folder-arrow {
  font-size: 9px;
  width: 12px;
}
.folder-name {
  text-transform: uppercase;
  letter-spacing: 0.5px;
}
.folder-count {
  margin-left: auto;
  color: #595959;
  font-size: 11px;
}
.folder-notes {
  padding-left: 4px;
}

/* note items */
.list-item {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 10px 12px;
  border-radius: 8px;
  cursor: pointer;
  color: #bfbfbf;
  font-size: 14px;
  transition: all 0.2s ease;
  margin-bottom: 2px;
}

.list-item:hover {
  background: rgba(26, 95, 255, 0.06);
  color: #e0e0e0;
}

.list-item.active {
  background: rgba(26, 95, 255, 0.1);
  color: #ffffff;
}

.list-item.active .item-icon {
  color: #1a5fff;
}

.item-icon {
  color: #595959;
  font-size: 12px;
  flex-shrink: 0;
}

.item-title {
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.empty-text {
  color: #595959;
  text-align: center;
  padding: 32px 16px;
  font-size: 14px;
}

.list-items::-webkit-scrollbar {
  width: 6px;
}

.list-items::-webkit-scrollbar-track {
  background: transparent;
}

.list-items::-webkit-scrollbar-thumb {
  background: rgba(26, 95, 255, 0.2);
  border-radius: 3px;
}
</style>
