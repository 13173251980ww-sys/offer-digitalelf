<template>
  <div class="markdown-body" @click="onClick" v-html="renderedHtml"></div>
</template>

<!--
  MarkdownRenderer.vue —— Markdown 渲染组件
  将 Obsidian 笔记的 Markdown 内容渲染为 HTML，支持 Wiki 链接 [[link]] 和内嵌图片 ![[]]

  关键依赖：
    marked (MIT) —— Markdown 解析与渲染库

  Props:
    content: String   —— Markdown 原始文本
    allNotes: Array   —— 所有笔记列表（用于 Wiki 链接解析）
    images: Object    —— 图片映射表 { filename: dataURL }
  Emits:
    navigate —— 点击 Wiki 链接时触发，传递目标笔记标题
-->
<script setup>
import { computed } from 'vue'
// marked - Markdown 解析与渲染库 (MIT)
import { marked } from 'marked'

const props = defineProps({
  content: { type: String, default: '' },
  allNotes: { type: Array, default: () => [] },
  images: { type: Object, default: () => ({}) }
})

const emit = defineEmits(['navigate'])

const WIKILINK_RE = /\[\[([^\]]+?)(?:\|([^\]]+))?\]\]/g
const EMBED_RE = /!\[\[([^\]]+?)\]\]/g

function preprocessEmbeds(md) {
  return md.replace(EMBED_RE, (_, target) => {
    const url = props.images[target]
    if (url) {
      return `<img src="${url}" alt="${target}" class="embed-image" />`
    }
    return `<span class="embed-missing">[图片未找到: ${target}]</span>`
  })
}

function preprocessWikilinks(md) {
  const noteTitles = new Set(props.allNotes.map(n => n.title))
  return md.replace(WIKILINK_RE, (_, target, alias) => {
    const display = alias || target
    const exists = noteTitles.has(target)
    const cls = exists ? 'wikilink' : 'wikilink missing'
    return `<a class="${cls}" data-note="${target}" href="javascript:void(0)">${display}</a>`
  })
}

const renderedHtml = computed(() => {
  if (!props.content) return ''
  let md = preprocessEmbeds(props.content)
  md = preprocessWikilinks(md)
  return marked.parse(md)
})

function onClick(e) {
  const link = e.target.closest('.wikilink')
  if (link) {
    const note = link.dataset.note
    if (note) emit('navigate', note)
  }
}
</script>

<style scoped>
.markdown-body {
  font-family: Inter, sans-serif;
  font-size: 15px;
  line-height: 1.8;
  color: #bfbfbf;
  word-break: break-word;
}

.markdown-body :deep(h1) {
  font-size: 24px;
  font-weight: 400;
  color: #ffffff;
  margin: 24px 0 16px;
  padding-bottom: 8px;
  border-bottom: 1px solid rgba(26, 95, 255, 0.12);
}

.markdown-body :deep(h2) {
  font-size: 20px;
  font-weight: 400;
  color: #ffffff;
  margin: 20px 0 12px;
}

.markdown-body :deep(h3) {
  font-size: 18px;
  font-weight: 400;
  color: #e0e0e0;
  margin: 16px 0 10px;
}

.markdown-body :deep(h4) {
  font-size: 16px;
  font-weight: 400;
  color: #d0d0d0;
  margin: 14px 0 8px;
}

.markdown-body :deep(p) {
  margin: 8px 0;
  line-height: 1.8;
}

.markdown-body :deep(ul),
.markdown-body :deep(ol) {
  padding-left: 24px;
  margin: 8px 0;
}

.markdown-body :deep(li) {
  margin: 4px 0;
}

.markdown-body :deep(code) {
  background: rgba(26, 95, 255, 0.12);
  color: #80a6ff;
  padding: 2px 6px;
  border-radius: 4px;
  font-family: 'Consolas', 'Courier New', monospace;
  font-size: 13px;
}

.markdown-body :deep(pre) {
  background: rgba(0, 39, 128, 0.08);
  border-left: 3px solid rgba(26, 95, 255, 0.3);
  padding: 16px;
  border-radius: 8px;
  overflow-x: auto;
  margin: 12px 0;
}

.markdown-body :deep(pre code) {
  background: none;
  color: #bfbfbf;
  padding: 0;
  border-radius: 0;
}

.markdown-body :deep(blockquote) {
  border-left: 3px solid rgba(3, 224, 227, 0.35);
  padding: 8px 16px;
  margin: 12px 0;
  color: #a0a0a0;
  font-style: italic;
  background: rgba(3, 224, 227, 0.04);
  border-radius: 0 8px 8px 0;
}

.markdown-body :deep(a) {
  color: #4ffbfd;
  text-decoration: none;
}

.markdown-body :deep(a:hover) {
  text-decoration: underline;
}

.markdown-body :deep(a.wikilink) {
  color: #4ffbfd;
  cursor: pointer;
  text-decoration: none;
  transition: color 0.2s ease;
}

.markdown-body :deep(a.wikilink:hover) {
  text-decoration: underline;
}

.markdown-body :deep(a.wikilink.missing) {
  color: #8c8c8c;
  text-decoration: underline dashed;
}

.markdown-body :deep(img) {
  max-width: 100%;
  border-radius: 8px;
  margin: 8px 0;
}

.markdown-body :deep(hr) {
  border: none;
  border-top: 1px solid rgba(26, 95, 255, 0.08);
  margin: 20px 0;
}

.markdown-body :deep(table) {
  width: 100%;
  border-collapse: collapse;
  margin: 12px 0;
}

.markdown-body :deep(th),
.markdown-body :deep(td) {
  border: 1px solid rgba(26, 95, 255, 0.12);
  padding: 8px 12px;
  text-align: left;
}

.markdown-body :deep(th) {
  background: rgba(26, 95, 255, 0.08);
  color: #e0e0e0;
}

.markdown-body :deep(strong) {
  color: #e0e0e0;
}

/* embedded images from ![[...]] */
.markdown-body :deep(img.embed-image) {
  max-width: 100%;
  border-radius: 8px;
  margin: 8px 0;
  display: block;
}

.markdown-body :deep(.embed-missing) {
  color: #595959;
  font-size: 13px;
  font-style: italic;
  display: inline-block;
  padding: 4px 10px;
  border: 1px dashed rgba(255, 77, 79, 0.3);
  border-radius: 4px;
  margin: 4px 0;
}
</style>
