/**
 * @file Vite 插件：虚拟 Obsidian Vault 模块
 * 构建时将 Obsidian 笔记库解析为虚拟模块 `virtual:obsidian-vault`
 * 供渲染进程直接导入使用，避免运行时文件系统访问
 *
 * 关键依赖：
 *   Vite (MIT) —— 构建工具插件 API
 */

import { readFileSync, readdirSync, statSync, existsSync } from 'node:fs'
import { join, extname, relative, dirname } from 'node:path'

const VIRTUAL_ID = 'virtual:obsidian-vault'
const RESOLVED_ID = '\0' + VIRTUAL_ID
const WIKILINK_RE = /\[\[([^\]]+?)(?:\|([^\]]+))?\]\]/g

const IMAGE_EXTS = new Set(['.png', '.jpg', '.jpeg', '.gif', '.webp', '.svg', '.bmp', '.ico'])

const MIME_MAP = {
  '.png': 'image/png',
  '.jpg': 'image/jpeg',
  '.jpeg': 'image/jpeg',
  '.gif': 'image/gif',
  '.webp': 'image/webp',
  '.svg': 'image/svg+xml',
  '.bmp': 'image/bmp',
  '.ico': 'image/x-icon'
}

function walkDir(dir, exts, basePath) {
  const files = []
  if (!existsSync(dir)) return files
  try {
    for (const entry of readdirSync(dir)) {
      const full = join(dir, entry)
      try {
        if (statSync(full).isDirectory()) {
          files.push(...walkDir(full, exts, basePath))
        } else if (exts.has(extname(entry).toLowerCase())) {
          files.push({ fullPath: full, relativePath: relative(basePath, full) })
        }
      } catch {
        // skip unreadable entries
      }
    }
  } catch {
    // skip unreadable directories
  }
  return files
}

function imageToDataUrl(filePath) {
  const ext = extname(filePath).toLowerCase()
  const mime = MIME_MAP[ext] || 'application/octet-stream'
  const buf = readFileSync(filePath)
  return `data:${mime};base64,${buf.toString('base64')}`
}

function extractWikilinks(content) {
  const links = []
  let match
  while ((match = WIKILINK_RE.exec(content)) !== null) {
    links.push(match[1].trim())
  }
  return [...new Set(links)]
}

function toPosix(p) {
  return p.replace(/\\/g, '/')
}

/**
 * 解析 Obsidian 笔记库：提取 Markdown 文件、Image 资源、Wiki 链接和知识图谱
 * @param {string} vaultPath - 笔记库根路径
 * @returns {{notes: Array, graph: {nodes: Array, links: Array}, images: Object, error: string|null}}
 */
function parseVault(vaultPath) {
  const mdEntries = walkDir(vaultPath, new Set(['.md']), vaultPath)
  const imageEntries = walkDir(vaultPath, IMAGE_EXTS, vaultPath)

  // Build image map: relative filename → data URL
  const images = {}
  for (const entry of imageEntries) {
    const fileName = toPosix(entry.relativePath).split('/').pop()
    images[fileName] = imageToDataUrl(entry.fullPath)
  }

  const notes = []
  const titleToIds = new Map() // title → [id1, id2, ...] for duplicate detection

  for (const entry of mdEntries) {
    const relPath = toPosix(entry.relativePath)
    const fileName = relPath.split('/').pop()
    const title = fileName.replace(/\.md$/i, '')
    const id = relPath.replace(/\.md$/i, '')
    const folder = toPosix(dirname(relPath))
    const content = readFileSync(entry.fullPath, 'utf-8')
    const links = extractWikilinks(content)

    notes.push({ id, title, folder, content, links })

    if (!titleToIds.has(title)) {
      titleToIds.set(title, [])
    }
    titleToIds.get(title).push(id)
  }

  // Build a title→id resolver (for wikilink targets)
  const titleToId = new Map()
  for (const note of notes) {
    const ids = titleToIds.get(note.title)
    if (ids.length === 1) {
      titleToId.set(note.title, note.id)
    } else {
      // Disambiguate: store folder-scoped mappings
      titleToId.set(note.id, note.id) // direct ID lookup
      titleToId.set(note.title + '\0' + note.folder, note.id) // folder-scoped
    }
  }

  // Resolve wikilink target to node id
  function resolveTarget(sourceNote, target) {
    // Try folder-scoped first
    const scoped = titleToId.get(target + '\0' + sourceNote.folder)
    if (scoped) return scoped
    // Try direct (only works for unique titles)
    const direct = titleToId.get(target)
    if (direct) return direct
    // Fallback: find any note with matching title
    const ids = titleToIds.get(target)
    if (ids && ids.length > 0) return ids[0]
    return null
  }

  // Build graph
  const idSet = new Set(notes.map(n => n.id))
  const seenEdges = new Set()
  const links_arr = []

  for (const note of notes) {
    for (const target of note.links) {
      const targetId = resolveTarget(note, target)
      if (targetId && idSet.has(targetId) && targetId !== note.id) {
        const key = [note.id, targetId].sort().join('|||')
        if (!seenEdges.has(key)) {
          seenEdges.add(key)
          links_arr.push({ source: note.id, target: targetId })
        }
      }
    }
  }

  const nodes = notes.map(n => ({ id: n.id, name: n.title }))

  return { notes, graph: { nodes, links: links_arr }, images, error: null }
}

/**
 * Vite 插件入口：创建虚拟模块 `virtual:obsidian-vault`
 * @param {Object} options - 插件选项
 * @param {string} [options.vaultPath] - Obsidian 笔记库路径（也可通过环境变量 VITE_OBSIDIAN_VAULT_PATH 提供）
 * @returns {Object} Vite 插件对象
 */
export default function vitePluginObsidian(options = {}) {
  let vaultData = { notes: [], graph: { nodes: [], links: [] }, images: {}, error: null }

  return {
    name: 'vite-plugin-obsidian',
    configResolved(config) {
      const vaultPath = options.vaultPath || config.env.VITE_OBSIDIAN_VAULT_PATH || ''
      if (!vaultPath) {
        vaultData = { notes: [], graph: { nodes: [], links: [] }, images: {}, error: 'Vault path not configured' }
      } else if (!existsSync(vaultPath)) {
        vaultData = { notes: [], graph: { nodes: [], links: [] }, images: {}, error: 'Vault directory not found: ' + vaultPath }
      } else {
        vaultData = parseVault(vaultPath)
      }
    },
    resolveId(id) {
      if (id === VIRTUAL_ID) return RESOLVED_ID
    },
    load(id) {
      if (id === RESOLVED_ID) {
        return `export default ${JSON.stringify(vaultData)}`
      }
    }
  }
}
