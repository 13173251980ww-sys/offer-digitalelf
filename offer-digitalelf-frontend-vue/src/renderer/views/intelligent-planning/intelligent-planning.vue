<template>
  <div class="planning-page">
    <router-link to="/main-menu">
      <Logo class="top-left-logo" />
    </router-link>
    <SettingsButton/>

    <div class="page-container">
      <div class="page-title">智能规划</div>

      <div class="tab-bar">
        <button
          v-for="tab in tabs"
          :key="tab.key"
          class="tab-btn"
          :class="{ active: activeTab === tab.key }"
          @click="switchTab(tab.key)"
        >
          <span class="tab-icon">{{ tab.icon }}</span>
          <span>{{ tab.label }}</span>
        </button>
      </div>

      <div class="content-area notes-tab-content" v-if="activeTab === 'notes'">
        <aside class="notes-sidebar">
          <div v-if="vaultError" class="vault-error-banner">
            <span class="vault-error-icon">!</span>
            {{ vaultError }}
            <button class="vault-retry-btn" @click="loadVault">重试</button>
          </div>
          <div v-if="vaultLoading" class="vault-loading">正在加载笔记库...</div>
          <NoteList
            :notes="filteredNotes"
            :selectedId="selectedNote?.id"
            :searchQuery="noteSearchQuery"
            @select="onSelectNote"
            @search="onNoteSearch"
          />
        </aside>
        <main class="notes-main">
          <div class="notes-sub-tabs">
            <button
              class="notes-sub-tab-btn"
              :class="{ active: notesViewMode === 'viewer' }"
              @click="notesViewMode = 'viewer'"
            >笔记内容</button>
            <button
              class="notes-sub-tab-btn"
              :class="{ active: notesViewMode === 'graph' }"
              @click="notesViewMode = 'graph'"
            >知识图谱</button>
          </div>
          <div class="notes-sub-content">
            <NoteViewer
              v-show="notesViewMode === 'viewer'"
              :note="selectedNote"
              :allNotes="vaultData.notes"
              :images="vaultData.images"
              @navigate="onNoteNavigate"
            />
            <KnowledgeGraph
              v-show="notesViewMode === 'graph'"
              :graph="vaultData.graph"
              :visible="notesViewMode === 'graph'"
              @select="onGraphSelect"
            />
          </div>
        </main>
      </div>

      <div class="content-area" v-else>
        <!-- ==================== Tab 1: 岗位搜索 ==================== -->
        <div v-show="activeTab === 'job-search'" class="tab-panel">
          <div class="panel-left">
            <div class="upload-card">
              <div class="upload-title">上传简历</div>
              <div class="upload-desc">支持 JPG / PNG / WebP 格式，最大 10MB</div>
              <input
                ref="jobFileInputRef"
                type="file"
                accept="image/jpeg,image/png,image/webp"
                style="display:none"
                @change="onJobFileChange"
              />
              <div
                class="upload-zone"
                :class="{ 'has-file': jobFile, 'is-loading': jobLoading }"
                @click="!jobLoading && jobFileInputRef.click()"
              >
                <template v-if="!jobFile">
                  <img src="@/assets/pngs/upload.png" class="upload-icon" alt="upload" />
                  <span>点击上传简历图片</span>
                </template>
                <template v-else>
                  <div class="file-preview">
                    <img :src="jobPreviewUrl" class="preview-img" alt="preview" />
                    <div class="file-name">{{ jobFile.name }}</div>
                  </div>
                </template>
              </div>
              <button
                class="action-btn"
                :disabled="!jobFile || jobLoading"
                @click="startJobSearch"
              >
                <span v-if="jobLoading" class="btn-loading"></span>
                {{ jobLoading ? '分析中...' : '开始搜索' }}
              </button>
            </div>

            <div v-if="jobResult" class="resume-card">
              <div class="resume-card-title">简历解析</div>
              <div class="resume-info-grid">
                <div class="ri-item">
                  <span class="ri-label">姓名</span>
                  <span class="ri-value">{{ jobResult.resume_info?.name || '-' }}</span>
                </div>
                <div class="ri-item">
                  <span class="ri-label">目标岗位</span>
                  <span class="ri-value highlight">{{ jobResult.resume_info?.target_role || '-' }}</span>
                </div>
                <div class="ri-item">
                  <span class="ri-label">工作年限</span>
                  <span class="ri-value">{{ jobResult.resume_info?.years_experience ?? '-' }} 年</span>
                </div>
                <div class="ri-item">
                  <span class="ri-label">学历</span>
                  <span class="ri-value">{{ jobResult.resume_info?.education || '-' }}</span>
                </div>
              </div>
              <div v-if="jobResult.resume_info?.skills?.length" class="ri-skills">
                <span
                  v-for="s in jobResult.resume_info.skills"
                  :key="s"
                  class="ri-skill-tag"
                >{{ s }}</span>
              </div>
            </div>
          </div>

          <div class="panel-right">
            <div v-if="jobLoading" class="state-box">
              <div class="state-text">正在搜索匹配岗位...</div>
            </div>
            <div v-else-if="!jobResult" class="state-box">
              <div class="state-text">上传简历后点击「开始搜索」，为您匹配最佳岗位</div>
            </div>
            <template v-else>
              <div class="job-summary" v-if="jobResult.search_summary">
                <div class="summary-label">搜索总结</div>
                <div class="summary-text">{{ jobResult.search_summary }}</div>
              </div>
              <div class="job-list">
                <div
                  v-for="(job, idx) in jobResult.jobs"
                  :key="idx"
                  class="job-card"
                >
                  <div class="job-card-top">
                    <div class="job-title">{{ job.title }}</div>
                    <div class="job-score" :class="scoreClass(job.match_score)">
                      {{ job.match_score }}分
                    </div>
                  </div>
                  <div class="job-company">
                    <span>{{ job.company }}</span>
                    <span class="job-sep">|</span>
                    <span>{{ job.location }}</span>
                    <span class="job-sep">|</span>
                    <span class="job-salary">{{ job.salary }}</span>
                  </div>
                  <div class="job-source">来源：{{ job.source }}</div>
                  <div class="job-match-reason" v-if="job.match_reason">
                    <span class="reason-label">匹配理由：</span>{{ job.match_reason }}
                  </div>
                  <div class="job-requirements" v-if="job.requirements?.length">
                    <span
                      v-for="(req, ri) in job.requirements"
                      :key="ri"
                      class="req-tag"
                    >{{ req }}</span>
                  </div>
                  <div class="job-desc" v-if="job.description">{{ job.description }}</div>
                </div>
                <div v-if="!jobResult.jobs?.length" class="state-box" style="min-height:120px">
                  <div class="state-text">暂未找到匹配岗位</div>
                </div>
              </div>
            </template>
          </div>
        </div>

        <!-- ==================== Tab 2: 简历优化 ==================== -->
        <div v-show="activeTab === 'resume-optimize'" class="tab-panel">
          <div class="panel-left">
            <div class="upload-card">
              <div class="upload-title">上传简历</div>
              <div class="upload-desc">支持 JPG / PNG / WebP 格式，最大 10MB</div>
              <input
                ref="optimizeFileInputRef"
                type="file"
                accept="image/jpeg,image/png,image/webp"
                style="display:none"
                @change="onOptimizeFileChange"
              />
              <div
                class="upload-zone"
                :class="{ 'has-file': optimizeFile, 'is-loading': optimizeLoading }"
                @click="!optimizeLoading && optimizeFileInputRef.click()"
              >
                <template v-if="!optimizeFile">
                  <img src="@/assets/pngs/upload.png" class="upload-icon" alt="upload" />
                  <span>点击上传简历图片</span>
                </template>
                <template v-else>
                  <div class="file-preview">
                    <img :src="optimizePreviewUrl" class="preview-img" alt="preview" />
                    <div class="file-name">{{ optimizeFile.name }}</div>
                  </div>
                </template>
              </div>
              <button
                class="action-btn"
                :disabled="!optimizeFile || optimizeLoading"
                @click="startOptimize"
              >
                <span v-if="optimizeLoading" class="btn-loading"></span>
                {{ optimizeLoading ? '分析中...' : '开始优化' }}
              </button>
            </div>

            <div v-if="optimizeResult" class="resume-card">
              <div class="resume-card-title">原始简历</div>
              <div class="ri-skills" v-if="optimizeResult.original_resume?.skills?.length">
                <span
                  v-for="s in optimizeResult.original_resume.skills"
                  :key="s"
                  class="ri-skill-tag"
                >{{ s }}</span>
              </div>
              <div class="ri-text" v-if="optimizeResult.original_resume?.summary">
                {{ optimizeResult.original_resume.summary }}
              </div>
            </div>
          </div>

          <div class="panel-right">
            <div v-if="optimizeLoading" class="state-box">
              <div class="state-text">正在分析简历...</div>
            </div>
            <div v-else-if="!optimizeResult" class="state-box">
              <div class="state-text">上传简历后点击「开始优化」，获取专业优化建议</div>
            </div>
            <template v-else>
              <div class="optimize-score-row">
                <div class="optimize-score-card">
                  <div class="os-label">简历评分</div>
                  <div class="os-value" :class="scoreLevel(optimizeResult.score)">
                    {{ optimizeResult.score }}
                  </div>
                  <div class="os-sub">/ 100</div>
                </div>
                <div class="optimize-score-card" v-if="optimizeResult.overall_assessment">
                  <div class="os-label">综合评估</div>
                  <div class="os-assessment">{{ optimizeResult.overall_assessment }}</div>
                </div>
              </div>

              <div class="section-block" v-if="optimizeResult.improvements?.length">
                <div class="section-title">改进建议</div>
                <div class="improvement-list">
                  <div
                    v-for="(imp, i) in optimizeResult.improvements"
                    :key="i"
                    class="improvement-item"
                  >
                    <div class="imp-header">
                      <span class="imp-section-tag">{{ imp.section }}</span>
                      <span class="imp-title">{{ imp.title }}</span>
                    </div>
                    <div class="imp-body">
                      <div class="imp-original">
                        <span class="imp-label">原文</span>
                        <span>{{ imp.original }}</span>
                      </div>
                      <div class="imp-suggested">
                        <span class="imp-label">建议</span>
                        <span>{{ imp.suggested }}</span>
                      </div>
                      <div class="imp-reason" v-if="imp.reason">
                        <span class="imp-label">理由</span>
                        <span>{{ imp.reason }}</span>
                      </div>
                    </div>
                  </div>
                </div>
              </div>

              <div class="section-block" v-if="optimizeResult.skills_analysis">
                <div class="section-title">技能分析</div>
                <div class="skills-row">
                  <div class="skills-col" v-if="optimizeResult.skills_analysis.strengths?.length">
                    <div class="skills-subtitle good">优势</div>
                    <span
                      v-for="s in optimizeResult.skills_analysis.strengths"
                      :key="s"
                      class="skill-badge badge-good"
                    >{{ s }}</span>
                  </div>
                  <div class="skills-col" v-if="optimizeResult.skills_analysis.missing_keywords?.length">
                    <div class="skills-subtitle warn">缺失关键词</div>
                    <span
                      v-for="s in optimizeResult.skills_analysis.missing_keywords"
                      :key="s"
                      class="skill-badge badge-warn"
                    >{{ s }}</span>
                  </div>
                  <div class="skills-col" v-if="optimizeResult.skills_analysis.suggested_additions?.length">
                    <div class="skills-subtitle info">建议补充</div>
                    <span
                      v-for="s in optimizeResult.skills_analysis.suggested_additions"
                      :key="s"
                      class="skill-badge badge-info"
                    >{{ s }}</span>
                  </div>
                </div>
              </div>
            </template>
          </div>
        </div>

        <!-- ==================== Tab 3: 面试进度 ==================== -->
        <div v-show="activeTab === 'progress'" class="tab-panel tab-panel--single">
          <div class="progress-top">
            <div class="progress-form">
              <input
                v-model="progressName"
                class="name-input"
                placeholder="请输入候选人姓名"
                @keyup.enter="searchProgress"
              />
              <button
                class="action-btn"
                :disabled="!progressName.trim() || progressLoading"
                @click="searchProgress"
              >
                <span v-if="progressLoading" class="btn-loading"></span>
                {{ progressLoading ? '查询中...' : '查询进度' }}
              </button>
            </div>
          </div>

          <div class="progress-content">
            <div v-if="progressLoading" class="state-box">
              <div class="state-text">正在查询面试记录...</div>
            </div>
            <div v-else-if="!progressSearched" class="state-box">
              <div class="state-text">输入候选人姓名，查看面试趋势分析</div>
            </div>
            <div v-else-if="!progressResult" class="state-box">
              <div class="state-text">未找到该候选人的面试记录</div>
            </div>
            <template v-else>
              <div class="progress-header-row">
                <div class="candidate-brief">
                  <div class="cb-name">{{ progressResult.candidate_name }}</div>
                  <div class="cb-role">{{ progressResult.target_role }}</div>
                  <div class="cb-count">共 {{ progressResult.total_interviews }} 次面试</div>
                </div>
                <div class="trend-overview">
                  <div
                    v-for="dim in progressDims"
                    :key="dim.key"
                    class="trend-chip"
                    :class="'trend--' + (progressResult.trend?.[dim.trendKey]?.direction || 'stable')"
                  >
                    <span class="trend-chip-label">{{ dim.label }}</span>
                    <span class="trend-chip-value">{{ trendArrow(progressResult.trend?.[dim.trendKey]?.direction) }}</span>
                    <span class="trend-chip-change">{{ formatChange(progressResult.trend?.[dim.trendKey]?.change) }}</span>
                  </div>
                </div>
              </div>

              <div class="section-block" v-if="progressResult.interviews?.length">
                <div class="section-title">面试记录</div>
                <div class="interview-table-wrap">
                  <table class="interview-table">
                    <thead>
                      <tr>
                        <th>#</th>
                        <th>日期</th>
                        <th>综合</th>
                        <th v-for="d in progressDims" :key="d.key">{{ d.label }}</th>
                      </tr>
                    </thead>
                    <tbody>
                      <tr v-for="(iv, idx) in progressResult.interviews" :key="iv.session_id">
                        <td>{{ idx + 1 }}</td>
                        <td>{{ formatDate(iv.created_at) }}</td>
                        <td class="td-score">{{ iv.overall_avg }}</td>
                        <td
                          v-for="d in progressDims"
                          :key="d.key"
                          class="td-score"
                          :class="scoreCellClass(progressResult.trend?.[d.trendKey]?.values, idx)"
                        >
                          {{ iv.avg_scores?.[d.key] ?? '-' }}
                        </td>
                      </tr>
                    </tbody>
                  </table>
                </div>
              </div>

              <div class="section-block" v-if="progressResult.weakest_dimension">
                <div class="section-title">薄弱环节</div>
                <div class="weakest-card">
                  <div class="weakest-info">
                    <span class="weakest-name">{{ progressResult.weakest_dimension.name }}</span>
                    <span class="weakest-avg">平均 {{ progressResult.weakest_dimension.avg }} 分</span>
                    <span class="weakest-trend" :class="'trend--' + progressResult.weakest_dimension.trend">
                      {{ trendArrow(progressResult.weakest_dimension.trend) }} {{ trendLabel(progressResult.weakest_dimension.trend) }}
                    </span>
                  </div>
                  <div class="weakest-suggestion" v-if="progressResult.weakest_dimension.suggestion">
                    {{ progressResult.weakest_dimension.suggestion }}
                  </div>
                </div>
              </div>

              <div class="section-block" v-if="progressResult.summary">
                <div class="section-title">综合总结</div>
                <div class="summary-text-block">{{ progressResult.summary }}</div>
              </div>
            </template>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<!--
  IntelligentPlanning.vue —— 智能规划页面
  包含四个功能标签页：
  1. 岗位搜索  —— 上传简历，AI 匹配岗位
  2. 简历优化  —— 上传简历，AI 优化建议
  3. 面试进度  —— 查询候选人面试记录和趋势
  4. 知识笔记  —— Obsidian 笔记库阅览 + 知识图谱

  关键依赖：
    Axios (MIT) —— HTTP 请求
    marked (MIT) —— Markdown 渲染
    ECharts (Apache 2.0) —— 知识图谱可视化
    Vue Router (MIT) —— 路由管理
-->
<script setup>
import { ref, computed, nextTick, onMounted } from 'vue'
import Logo from '@/components/layout/Logo.vue'
import SettingsButton from '@/components/layout/SettingsButton.vue'
import NoteList from './components/NoteList.vue'
import NoteViewer from './components/NoteViewer.vue'
import KnowledgeGraph from './components/KnowledgeGraph.vue'
import { searchJobs } from '@/services/api/job-search.js'
import { optimizeResume } from '@/services/api/resume-optimize.js'
import { getProgress } from '@/services/api/progress.js'
import vaultDataRaw from 'virtual:obsidian-vault'

// ── notes state ──
const vaultData = ref(vaultDataRaw)
const vaultError = ref(null)
const vaultLoading = ref(false)
const selectedNote = ref(vaultData.value.notes[0] || null)

// In Electron, reload vault at runtime via IPC so the user-configured path is used
async function loadVault() {
  if (!window.electronAPI) return // not running in Electron
  if (!window.electronAPI.obsidian) {
    vaultError.value = "应用版本较旧，不支持运行时加载笔记库。请重新打包应用。"
    console.warn("[Vault] electronAPI.obsidian not available — main process may be outdated")
    return
  }
  vaultLoading.value = true
  vaultError.value = null
  try {
    const data = await window.electronAPI.obsidian.readVault()
    console.log("[Vault] IPC result:", data)
    if (data && !data.error) {
      vaultData.value = data
      selectedNote.value = data.notes[0] || null
    } else if (data?.error) {
      vaultError.value = data.error
      console.warn("[Vault] Error:", data.error)
    }
  } catch (err) {
    vaultError.value = err.message || String(err)
    console.error("[Vault] IPC failed:", err)
  } finally {
    vaultLoading.value = false
  }
}

onMounted(() => {
  loadVault()
})
const noteSearchQuery = ref('')
const notesViewMode = ref('viewer')

const filteredNotes = computed(() => {
  const q = noteSearchQuery.value.trim().toLowerCase()
  if (!q) return vaultData.value.notes
  return vaultData.value.notes.filter(n =>
    n.title.toLowerCase().includes(q)
  )
})

function onSelectNote(note) {
  selectedNote.value = note
}

function onNoteSearch(query) {
  noteSearchQuery.value = query
}

function onNoteNavigate(title) {
  // Prefer note in the same folder as current, then fallback to any match
  let note = null
  if (selectedNote.value?.folder) {
    note = vaultData.value.notes.find(n => n.title === title && n.folder === selectedNote.value.folder)
  }
  if (!note) {
    note = vaultData.value.notes.find(n => n.title === title)
  }
  if (note) {
    selectedNote.value = note
    notesViewMode.value = 'viewer'
  }
}

function onGraphSelect(id) {
  const note = vaultData.value.notes.find(n => n.id === id)
  if (note) {
    selectedNote.value = note
    notesViewMode.value = 'viewer'
  }
}

const tabs = [
  { key: 'job-search', label: '岗位搜索', icon: '🔍' },
  { key: 'resume-optimize', label: '简历优化', icon: '📝' },
  { key: 'progress', label: '面试进度', icon: '📈' },
  { key: 'notes', label: '知识笔记', icon: '📓' }
]

const activeTab = ref('job-search')

const progressDims = [
  { key: 'score_tech_avg', trendKey: 'score_tech_avg', label: '技术' },
  { key: 'score_logic_avg', trendKey: 'score_logic_avg', label: '逻辑' },
  { key: 'score_coverage_avg', trendKey: 'score_coverage_avg', label: '覆盖' },
  { key: 'score_fluency_avg', trendKey: 'score_fluency_avg', label: '表达' },
  { key: 'score_confidence_avg', trendKey: 'score_confidence_avg', label: '自信' }
]

const jobFileInputRef = ref(null)
const jobFile = ref(null)
const jobPreviewUrl = ref('')
const jobLoading = ref(false)
const jobResult = ref(null)

const optimizeFileInputRef = ref(null)
const optimizeFile = ref(null)
const optimizePreviewUrl = ref('')
const optimizeLoading = ref(false)
const optimizeResult = ref(null)

const progressName = ref('')
const progressLoading = ref(false)
const progressSearched = ref(false)
const progressResult = ref(null)

function scoreClass(score) {
  if (score >= 80) return 'score-high'
  if (score >= 60) return 'score-mid'
  return 'score-low'
}

function scoreLevel(score) {
  if (score >= 80) return 'score-high'
  if (score >= 60) return 'score-mid'
  return 'score-low'
}

function formatChange(change) {
  if (change == null) return ''
  return change > 0 ? `+${change}` : `${change}`
}

function formatDate(dateStr) {
  if (!dateStr) return '-'
  return dateStr.slice(0, 10)
}

function trendArrow(direction) {
  if (direction === 'up') return '↑'
  if (direction === 'down') return '↓'
  return '→'
}

function trendLabel(direction) {
  if (direction === 'up') return '上升'
  if (direction === 'down') return '下降'
  return '稳定'
}

function scoreCellClass(values, idx) {
  if (!values || idx >= values.length || idx === 0) return ''
  const prev = values[idx - 1]
  const curr = values[idx]
  if (curr > prev) return 'cell-up'
  if (curr < prev) return 'cell-down'
  return ''
}

function switchTab(key) {
  activeTab.value = key
  if (key === 'notes') {
    nextTick(() => { window.dispatchEvent(new Event('resize')) })
  }
}

function readPreviewUrl(file) {
  return URL.createObjectURL(file)
}

function onJobFileChange(e) {
  const file = e.target.files[0]
  if (!file) return
  jobFile.value = file
  if (jobPreviewUrl.value) URL.revokeObjectURL(jobPreviewUrl.value)
  jobPreviewUrl.value = readPreviewUrl(file)
  jobResult.value = null
}

function startJobSearch() {
  if (!jobFile.value || jobLoading.value) return
  jobLoading.value = true
  jobResult.value = null

  const formData = new FormData()
  formData.append('resume', jobFile.value)

  searchJobs(formData, (res) => {
    jobLoading.value = false
    jobResult.value = res.data || res
  }, () => {
    jobLoading.value = false
  })
}

function onOptimizeFileChange(e) {
  const file = e.target.files[0]
  if (!file) return
  optimizeFile.value = file
  if (optimizePreviewUrl.value) URL.revokeObjectURL(optimizePreviewUrl.value)
  optimizePreviewUrl.value = readPreviewUrl(file)
  optimizeResult.value = null
}

function startOptimize() {
  if (!optimizeFile.value || optimizeLoading.value) return
  optimizeLoading.value = true
  optimizeResult.value = null

  const formData = new FormData()
  formData.append('resume', optimizeFile.value)

  optimizeResume(formData, (res) => {
    optimizeLoading.value = false
    optimizeResult.value = res.data || res
  }, () => {
    optimizeLoading.value = false
  })
}

function searchProgress() {
  const name = progressName.value.trim()
  if (!name || progressLoading.value) return

  progressLoading.value = true
  progressSearched.value = true
  progressResult.value = null

  getProgress(name, (res) => {
    progressLoading.value = false
    progressResult.value = res.data || res
  }, () => {
    progressLoading.value = false
  })
}
</script>

<style scoped>
.planning-page {
  position: relative;
  width: 100%;
  height: 100vh;
  display: flex;
  flex-direction: column;
  background:
    radial-gradient(circle at top left, rgba(0,70,230,0.18), transparent 30%),
    radial-gradient(circle at bottom right, rgba(3,224,227,0.10), transparent 25%),
    #070707;
  overflow: hidden;
}

.top-left-logo {
  position: absolute;
  top: 20px;
  left: 28px;
  z-index: 10;
}

.page-container {
  flex: 1;
  display: flex;
  flex-direction: column;
  padding: 20px 32px 0;
  min-height: 0;
}

.page-title {
  color: #ffffff;
  font-size: 24px;
  font-weight: bold;
  text-align: center;
  flex-shrink: 0;
}

/* Tab Bar */

.tab-bar {
  display: flex;
  justify-content: center;
  gap: 8px;
  margin-top: 20px;
  flex-shrink: 0;
}

.tab-btn {
  display: flex;
  align-items: center;
  gap: 8px;
  background: rgba(0,39,128,0.08);
  border: 1px solid rgba(26,95,255,0.12);
  color: #8c8c8c;
  font-size: 14px;
  font-weight: 600;
  padding: 10px 28px;
  border-radius: var(--radius-8);
  cursor: pointer;
  transition: all 0.25s ease;
  font-family: inherit;
}

.tab-btn:hover {
  color: #bfbfbf;
  border-color: rgba(26,95,255,0.3);
  background: rgba(0,39,128,0.14);
}

.tab-btn.active {
  color: #ffffff;
  background: rgba(26,95,255,0.18);
  border-color: rgba(3,224,227,0.45);
  box-shadow: 0 0 20px rgba(0,70,230,0.15);
}

.tab-icon {
  font-size: 16px;
}

/* Content Area */

.content-area {
  flex: 1;
  margin-top: 18px;
  min-height: 0;
  overflow: hidden;
}

.tab-panel {
  display: flex;
  gap: 20px;
  height: 100%;
}

.tab-panel--single {
  flex-direction: column;
}

.panel-left {
  width: 330px;
  flex-shrink: 0;
  display: flex;
  flex-direction: column;
  gap: 14px;
  overflow-y: auto;
}

.panel-right {
  flex: 1;
  overflow-y: auto;
  min-width: 0;
}

/* Upload Card */

.upload-card {
  background: rgba(0,39,128,0.08);
  border: 1px solid rgba(26,95,255,0.12);
  backdrop-filter: blur(18px);
  border-radius: var(--radius-16);
  padding: 20px;
  box-shadow: 0 0 30px rgba(0,70,230,0.05);
}

.upload-title {
  color: #ffffff;
  font-size: 16px;
  font-weight: bold;
}

.upload-desc {
  color: #595959;
  font-size: 12px;
  margin-top: 4px;
}

.upload-zone {
  margin-top: 14px;
  border: 2px dashed rgba(26,95,255,0.2);
  border-radius: var(--radius-16);
  height: 160px;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 10px;
  color: #595959;
  font-size: 13px;
  cursor: pointer;
  transition: all 0.25s ease;
  overflow: hidden;
}

.upload-zone:hover {
  border-color: rgba(3,224,227,0.4);
  background: rgba(26,95,255,0.04);
}

.upload-zone.has-file {
  border-color: rgba(3,224,227,0.35);
  border-style: solid;
}

.upload-zone.is-loading {
  pointer-events: none;
  opacity: 0.6;
}

.upload-icon {
  width: 40px;
  height: 40px;
  opacity: 0.5;
}

.file-preview {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 6px;
}

.preview-img {
  width: 80px;
  height: 80px;
  object-fit: cover;
  border-radius: var(--radius-8);
  border: 1px solid rgba(26,95,255,0.15);
}

.file-name {
  color: #bfbfbf;
  font-size: 12px;
  max-width: 240px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

/* Action Button */

.action-btn {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  margin-top: 14px;
  width: 100%;
  padding: 12px 0;
  background: linear-gradient(135deg, #1a5fff, #0046e6);
  border: none;
  border-radius: var(--radius-8);
  color: #ffffff;
  font-size: 15px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.25s ease;
  font-family: inherit;
}

.action-btn:hover:not(:disabled) {
  background: linear-gradient(135deg, #2a6fff, #1056f6);
  box-shadow: 0 0 20px rgba(26,95,255,0.3);
}

.action-btn:disabled {
  opacity: 0.4;
  cursor: not-allowed;
}

.btn-loading {
  width: 16px;
  height: 16px;
  border: 2px solid rgba(255,255,255,0.3);
  border-top-color: #ffffff;
  border-radius: 50%;
  animation: spin 0.7s linear infinite;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

/* Resume Info Card */

.resume-card {
  background: rgba(0,39,128,0.06);
  border: 1px solid rgba(26,95,255,0.1);
  border-radius: var(--radius-16);
  padding: 16px 20px;
}

.resume-card-title {
  color: #ffffff;
  font-size: 14px;
  font-weight: bold;
  margin-bottom: 12px;
}

.resume-info-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 10px;
}

.ri-item {
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.ri-label {
  color: #595959;
  font-size: 11px;
}

.ri-value {
  color: #bfbfbf;
  font-size: 13px;
}

.ri-value.highlight {
  color: #4ffbfd;
  font-weight: 600;
}

.ri-skills {
  display: flex;
  gap: 6px;
  flex-wrap: wrap;
  margin-top: 12px;
}

.ri-skill-tag {
  background: rgba(26,95,255,0.12);
  color: #80a6ff;
  padding: 3px 10px;
  border-radius: var(--radius-full);
  font-size: 12px;
  border: 1px solid rgba(26,95,255,0.2);
}

.ri-text {
  color: #8c8c8c;
  font-size: 12px;
  line-height: 1.6;
  margin-top: 8px;
}

/* State Box */

.state-box {
  flex: 1;
  display: flex;
  align-items: center;
  justify-content: center;
  min-height: 200px;
}

.state-text {
  color: #595959;
  font-size: 15px;
}

/* Job Search Results */

.job-summary {
  background: rgba(0,39,128,0.08);
  border: 1px solid rgba(26,95,255,0.1);
  border-radius: var(--radius-16);
  padding: 14px 18px;
  margin-bottom: 14px;
}

.summary-label {
  color: #4ffbfd;
  font-size: 13px;
  font-weight: 600;
  margin-bottom: 6px;
}

.summary-text {
  color: #bfbfbf;
  font-size: 13px;
  line-height: 1.7;
}

.job-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
  padding-bottom: 8px;
}

.job-card {
  background: rgba(0,39,128,0.06);
  border: 1px solid rgba(26,95,255,0.1);
  border-radius: var(--radius-16);
  padding: 16px 20px;
  transition: all 0.25s ease;
}

.job-card:hover {
  border-color: rgba(3,224,227,0.3);
  background: rgba(0,39,128,0.1);
}

.job-card-top {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 12px;
}

.job-title {
  color: #ffffff;
  font-size: 16px;
  font-weight: bold;
}

.job-score {
  flex-shrink: 0;
  padding: 4px 14px;
  border-radius: var(--radius-full);
  font-size: 13px;
  font-weight: bold;
}

.score-high {
  background: rgba(16,185,129,0.15);
  color: #34d399;
}

.score-mid {
  background: rgba(3,224,227,0.12);
  color: #4ffbfd;
}

.score-low {
  background: rgba(255,77,79,0.12);
  color: #ff7875;
}

.job-company {
  color: #8c8c8c;
  font-size: 13px;
  margin-top: 8px;
  display: flex;
  align-items: center;
  gap: 8px;
}

.job-sep {
  color: #404040;
}

.job-salary {
  color: #f5222d;
  font-weight: 600;
}

.job-source {
  color: #595959;
  font-size: 12px;
  margin-top: 4px;
}

.job-match-reason {
  color: #8c8c8c;
  font-size: 13px;
  line-height: 1.6;
  margin-top: 10px;
  padding: 10px 14px;
  background: rgba(0,70,230,0.06);
  border-radius: var(--radius-8);
  border-left: 3px solid rgba(3,224,227,0.35);
}

.reason-label {
  color: #4ffbfd;
  font-weight: 600;
}

.job-requirements {
  display: flex;
  gap: 6px;
  flex-wrap: wrap;
  margin-top: 10px;
}

.req-tag {
  background: rgba(26,95,255,0.1);
  color: #80a6ff;
  padding: 3px 10px;
  border-radius: var(--radius-8);
  font-size: 12px;
}

.job-desc {
  color: #8c8c8c;
  font-size: 12px;
  line-height: 1.6;
  margin-top: 10px;
}

/* Optimize Results */

.optimize-score-row {
  display: flex;
  gap: 16px;
  margin-bottom: 16px;
}

.optimize-score-card {
  background: rgba(0,39,128,0.08);
  border: 1px solid rgba(26,95,255,0.12);
  border-radius: var(--radius-16);
  padding: 16px 20px;
  flex: 1;
}

.os-label {
  color: #8c8c8c;
  font-size: 13px;
}

.os-value {
  margin-top: 8px;
  font-size: 40px;
  font-weight: bold;
}

.os-value.score-high { color: #34d399; }
.os-value.score-mid { color: #4ffbfd; }
.os-value.score-low { color: #ff7875; }

.os-sub {
  color: #595959;
  font-size: 13px;
}

.os-assessment {
  color: #bfbfbf;
  font-size: 14px;
  line-height: 1.8;
  margin-top: 8px;
}

/* Section Block */

.section-block {
  margin-bottom: 16px;
}

.section-title {
  color: #ffffff;
  font-size: 15px;
  font-weight: bold;
  margin-bottom: 10px;
  padding-left: 12px;
  border-left: 3px solid #03e0e3;
}

.improvement-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.improvement-item {
  background: rgba(0,39,128,0.06);
  border: 1px solid rgba(26,95,255,0.08);
  border-radius: var(--radius-16);
  padding: 14px 18px;
}

.imp-header {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 10px;
}

.imp-section-tag {
  background: rgba(26,95,255,0.15);
  color: #80a6ff;
  padding: 2px 10px;
  border-radius: var(--radius-8);
  font-size: 11px;
  text-transform: uppercase;
}

.imp-title {
  color: #ffffff;
  font-size: 14px;
  font-weight: 600;
}

.imp-body {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.imp-original,
.imp-suggested,
.imp-reason {
  display: flex;
  gap: 10px;
  font-size: 13px;
  line-height: 1.6;
}

.imp-original { color: #8c8c8c; }
.imp-suggested { color: #34d399; }
.imp-reason { color: #595959; font-size: 12px; }

.imp-label {
  flex-shrink: 0;
  width: 32px;
  font-weight: 600;
  font-size: 11px;
  padding-top: 1px;
}

.imp-original .imp-label { color: #8c8c8c; }
.imp-suggested .imp-label { color: #34d399; }
.imp-reason .imp-label { color: #595959; }

/* Skills Analysis */

.skills-row {
  display: flex;
  gap: 16px;
}

.skills-col {
  flex: 1;
  background: rgba(0,39,128,0.06);
  border: 1px solid rgba(26,95,255,0.08);
  border-radius: var(--radius-16);
  padding: 14px 18px;
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.skills-subtitle {
  font-size: 13px;
  font-weight: 600;
}

.skills-subtitle.good { color: #34d399; }
.skills-subtitle.warn { color: #faad14; }
.skills-subtitle.info { color: #4ffbfd; }

.skill-badge {
  font-size: 12px;
  padding: 3px 10px;
  border-radius: var(--radius-8);
}

.badge-good {
  background: rgba(16,185,129,0.1);
  color: #34d399;
}

.badge-warn {
  background: rgba(250,173,20,0.1);
  color: #faad14;
}

.badge-info {
  background: rgba(3,224,227,0.1);
  color: #4ffbfd;
}

/* Progress Tab */

.progress-top {
  flex-shrink: 0;
}

.progress-form {
  display: flex;
  gap: 12px;
}

.name-input {
  flex: 1;
  max-width: 360px;
  padding: 12px 18px;
  background: rgba(0,39,128,0.08);
  border: 1px solid rgba(26,95,255,0.15);
  border-radius: var(--radius-8);
  color: #ffffff;
  font-size: 14px;
  font-family: inherit;
  outline: none;
  transition: border-color 0.25s ease;
}

.name-input::placeholder {
  color: #595959;
}

.name-input:focus {
  border-color: rgba(3,224,227,0.5);
  box-shadow: 0 0 12px rgba(0,70,230,0.1);
}

.progress-form .action-btn {
  margin-top: 0;
  width: auto;
  padding: 12px 32px;
}

.progress-content {
  flex: 1;
  margin-top: 18px;
  overflow-y: auto;
  min-height: 0;
}

/* Progress Header */

.progress-header-row {
  display: flex;
  gap: 24px;
  margin-bottom: 18px;
}

.candidate-brief {
  flex-shrink: 0;
  background: rgba(0,39,128,0.08);
  border: 1px solid rgba(26,95,255,0.12);
  border-radius: var(--radius-16);
  padding: 16px 24px;
}

.cb-name {
  color: #ffffff;
  font-size: 20px;
  font-weight: bold;
}

.cb-role {
  color: #4ffbfd;
  font-size: 14px;
  margin-top: 4px;
}

.cb-count {
  color: #8c8c8c;
  font-size: 13px;
  margin-top: 6px;
}

.trend-overview {
  flex: 1;
  display: flex;
  gap: 10px;
  flex-wrap: wrap;
  align-items: flex-start;
}

.trend-chip {
  background: rgba(0,39,128,0.08);
  border: 1px solid rgba(26,95,255,0.12);
  border-radius: var(--radius-8);
  padding: 10px 16px;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 2px;
  min-width: 72px;
}

.trend-chip-label {
  color: #8c8c8c;
  font-size: 11px;
}

.trend-chip-value {
  font-size: 20px;
}

.trend-chip-change {
  font-size: 12px;
  font-weight: 600;
}

.trend--up { border-color: rgba(16,185,129,0.3); }
.trend--up .trend-chip-value { color: #34d399; }
.trend--up .trend-chip-change { color: #34d399; }

.trend--down { border-color: rgba(255,77,79,0.3); }
.trend--down .trend-chip-value { color: #ff7875; }
.trend--down .trend-chip-change { color: #ff7875; }

.trend--stable { border-color: rgba(26,95,255,0.15); }
.trend--stable .trend-chip-value { color: #bfbfbf; }
.trend--stable .trend-chip-change { color: #8c8c8c; }

/* Interview Table */

.interview-table-wrap {
  overflow-x: auto;
}

.interview-table {
  width: 100%;
  border-collapse: collapse;
  font-size: 13px;
}

.interview-table th {
  color: #595959;
  font-weight: 600;
  padding: 10px 12px;
  text-align: left;
  white-space: nowrap;
  border-bottom: 1px solid rgba(26,95,255,0.1);
}

.interview-table td {
  color: #bfbfbf;
  padding: 10px 12px;
  white-space: nowrap;
  border-bottom: 1px solid rgba(255,255,255,0.03);
}

.td-score {
  font-weight: 600;
  color: #ffffff;
}

.cell-up { color: #34d399 !important; }
.cell-down { color: #ff7875 !important; }

.interview-table tbody tr:hover td {
  background: rgba(26,95,255,0.04);
}

/* Weakest Dimension */

.weakest-card {
  background: rgba(0,39,128,0.06);
  border: 1px solid rgba(26,95,255,0.08);
  border-radius: var(--radius-16);
  padding: 16px 20px;
}

.weakest-info {
  display: flex;
  align-items: center;
  gap: 14px;
}

.weakest-name {
  color: #ffffff;
  font-size: 16px;
  font-weight: bold;
}

.weakest-avg {
  color: #8c8c8c;
  font-size: 13px;
}

.weakest-trend {
  font-size: 13px;
  font-weight: 600;
}

.weakest-suggestion {
  color: #bfbfbf;
  font-size: 13px;
  line-height: 1.7;
  margin-top: 10px;
  padding: 10px 14px;
  background: rgba(0,70,230,0.06);
  border-radius: var(--radius-8);
  border-left: 3px solid rgba(250,173,20,0.4);
}

/* Summary */

.summary-text-block {
  color: #bfbfbf;
  font-size: 14px;
  line-height: 1.9;
  background: rgba(0,39,128,0.06);
  border: 1px solid rgba(26,95,255,0.08);
  border-radius: var(--radius-16);
  padding: 18px 22px;
}

/* ── Vault status ── */

.vault-error-banner {
  display: flex;
  align-items: center;
  gap: 8px;
  margin: 8px;
  padding: 10px 14px;
  background: rgba(255, 77, 79, 0.12);
  border: 1px solid rgba(255, 77, 79, 0.3);
  border-radius: var(--radius-8);
  color: #ff7875;
  font-size: 12px;
  line-height: 1.5;
}

.vault-error-icon {
  flex-shrink: 0;
  width: 18px;
  height: 18px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: rgba(255, 77, 79, 0.2);
  border-radius: 50%;
  font-size: 11px;
  font-weight: bold;
  color: #ff7875;
}

.vault-retry-btn {
  flex-shrink: 0;
  margin-left: auto;
  padding: 3px 12px;
  background: rgba(255, 77, 79, 0.15);
  border: 1px solid rgba(255, 77, 79, 0.25);
  border-radius: var(--radius-8);
  color: #ff7875;
  font-size: 12px;
  cursor: pointer;
  font-family: inherit;
  transition: all 0.2s;
}

.vault-retry-btn:hover {
  background: rgba(255, 77, 79, 0.25);
}

.vault-loading {
  margin: 8px;
  padding: 10px 14px;
  color: #8c8c8c;
  font-size: 12px;
  text-align: center;
}

/* ── Notes Tab ── */

.notes-tab-content {
  display: flex;
  gap: 0;
  height: 100%;
}

.notes-sidebar {
  width: 260px;
  flex-shrink: 0;
  background: rgba(0,39,128,0.06);
  border: 1px solid rgba(26,95,255,0.1);
  border-radius: var(--radius-16);
  overflow: hidden;
}

.notes-main {
  flex: 1;
  display: flex;
  flex-direction: column;
  margin-left: 16px;
  min-width: 0;
  background: rgba(0,39,128,0.06);
  border: 1px solid rgba(26,95,255,0.1);
  border-radius: var(--radius-16);
  overflow: hidden;
}

.notes-sub-tabs {
  display: flex;
  gap: 4px;
  padding: 12px 20px;
  border-bottom: 1px solid rgba(26,95,255,0.08);
  flex-shrink: 0;
}

.notes-sub-tab-btn {
  background: transparent;
  border: 1px solid rgba(26,95,255,0.08);
  color: #8c8c8c;
  font-size: 13px;
  font-weight: 600;
  padding: 6px 20px;
  border-radius: var(--radius-8);
  cursor: pointer;
  transition: all 0.2s ease;
  font-family: inherit;
}

.notes-sub-tab-btn:hover {
  color: #bfbfbf;
  border-color: rgba(26,95,255,0.2);
}

.notes-sub-tab-btn.active {
  color: #ffffff;
  background: rgba(26,95,255,0.15);
  border-color: rgba(3,224,227,0.35);
}

.notes-sub-content {
  flex: 1;
  overflow: hidden;
  min-height: 0;
}

/* Scrollbar */

::-webkit-scrollbar {
  width: 5px;
}

::-webkit-scrollbar-thumb {
  background: rgba(26,95,255,0.18);
  border-radius: 10px;
}

::-webkit-scrollbar-track {
  background: transparent;
}
</style>
