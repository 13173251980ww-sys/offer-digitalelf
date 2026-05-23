<template>
  <div class="interview-page">
    <router-link to="/main-menu">
      <Logo class="top-left-logo"/>
    </router-link>

    <div class="live2d-container">
      <Live2DCanvas />
    </div>

    <!-- 左下角：开始面试按钮区 -->
    <div class="start-zone">
      <input
        ref="fileInputRef"
        type="file"
        accept="image/jpeg,image/png,image/webp"
        style="display:none"
        @change="onFileChange"
      />
      <Upload
        :disabled="connecting"
        @click="fileInputRef.click()"
      />
      <div class="btn-label">{{ connecting ? '面试启动中...' : '上传简历，开始面试' }}</div>
      <div class="session-badge" v-if="sessionId">
        会话: {{ sessionId.slice(0, 16) }}...
      </div>
      <div class="session-badge" v-if="interviewEnded" style="color:#34d399;background:rgba(16,185,129,.12)">
        面试已结束
      </div>
    </div>

    <!-- 右侧面板 -->
    <div class="right-panel" v-if="sessionId">
      <!-- 问答面板 -->
      <div class="panel-card qa-panel">
        <div class="panel-card__title">
          <span class="dot dot--qa"></span> 面试问答
        </div>
        <div class="qa-list" ref="qaListRef">
          <div
            v-for="(item, idx) in qaList"
            :key="idx"
            :class="['qa-item', item.type === 'question' ? 'qa-item--question' : 'qa-item--answer']"
          >
            <div class="qa-no">{{ item.type === 'question' ? `第 ${item.question_no} 题` : '回答' }}</div>
            <div>{{ item.text }}</div>
          </div>
          <div v-if="qaList.length === 0" class="qa-empty">等待面试题目...</div>
        </div>
      </div>

      <!-- 评分面板 -->
      <div class="panel-card">
        <div class="panel-card__title">
          <span class="dot dot--score"></span>
          当前题评分
          <span v-if="currentScore">— 第 {{ currentScore.question_no }} 题</span>
        </div>

        <template v-if="currentScore">
          <div class="score-grid">
            <div class="score-item" v-for="s in scoreBars" :key="s.key">
              <div class="score-item__label">{{ s.label }}</div>
              <div class="score-item__bar">
                <div class="score-item__fill" :class="s.fillClass" :style="{ width: s.value + '%' }"></div>
              </div>
              <div class="score-item__val" :class="s.colorClass">{{ s.value }}</div>
            </div>
          </div>
          <div class="pros-cons">
            <div class="pros">
              <div class="label">+ 优点</div>
              <span class="tag tag--pro" v-for="(p, i) in currentScore.pros" :key="'p'+i">{{ p }}</span>
            </div>
            <div class="cons">
              <div class="label">- 不足</div>
              <span class="tag tag--con" v-for="(c, i) in currentScore.cons" :key="'c'+i">{{ c }}</span>
            </div>
          </div>
        </template>
        <div v-else class="placeholder-text">等待评分...</div>
      </div>

      <!-- 情绪面板 -->
      <div class="panel-card">
        <div class="panel-card__title">
          <span class="dot dot--emotion"></span> 实时情绪分析
        </div>

        <template v-if="emotionData">
          <div class="emotion-header">
            <div class="emotion-tag">{{ emotionEmoji }} {{ emotionData.emotion }}</div>
            <div class="emotion-conf">置信度 {{ (emotionData.confidence * 100).toFixed(0) }}%</div>
          </div>
          <div class="emotion-bars">
            <div class="emotion-row">
              <span class="emotion-row__label">紧张</span>
              <div class="emotion-row__track">
                <div class="emotion-row__fill fill--nervous" :style="{ width: (emotionData.nervousness_level * 100) + '%' }"></div>
              </div>
              <span class="emotion-row__val">{{ emotionData.nervousness_level.toFixed(1) }}</span>
            </div>
            <div class="emotion-row">
              <span class="emotion-row__label">自信</span>
              <div class="emotion-row__track">
                <div class="emotion-row__fill fill--confident" :style="{ width: (emotionData.confidence_level * 100) + '%' }"></div>
              </div>
              <span class="emotion-row__val">{{ emotionData.confidence_level.toFixed(1) }}</span>
            </div>
            <div class="emotion-row">
              <span class="emotion-row__label">参与</span>
              <div class="emotion-row__track">
                <div class="emotion-row__fill fill--engaged" :style="{ width: (emotionData.engagement_level * 100) + '%' }"></div>
              </div>
              <span class="emotion-row__val">{{ emotionData.engagement_level.toFixed(1) }}</span>
            </div>
          </div>
        </template>
        <div v-else class="placeholder-text">等待情绪数据...</div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, nextTick, onBeforeUnmount } from 'vue'
import Live2DCanvas from '@/components/live2d/Live2DCanvas.vue'
import Upload from '@/views/interview/components/Upload.vue'
import wsClient from '@/services/websocket/websocket'
import { pythonHttp } from '@/services/http/http'
import { LipSyncBridge } from '@/live2d/runtime/lipsyncbridge'
import Logo from "@/components/layout/Logo.vue";

const fileInputRef = ref(null)
const qaListRef = ref(null)

const connecting = ref(false)
const sessionId = ref(null)
const interviewEnded = ref(false)

const qaList = reactive([])
const currentScore = ref(null)
const emotionData = ref(null)

const scoreBars = [
  { key: 'score_logic', label: '逻辑性', fillClass: 'fill--logic', colorClass: 'color--logic' },
  { key: 'score_tech', label: '技术', fillClass: 'fill--tech', colorClass: 'color--tech' },
  { key: 'score_fluency', label: '流畅度', fillClass: 'fill--fluency', colorClass: 'color--fluency' },
  { key: 'score_coverage', label: '覆盖度', fillClass: 'fill--coverage', colorClass: 'color--coverage' },
  { key: 'score_confidence', label: '自信', fillClass: 'fill--confidence', colorClass: 'color--confidence' },
]

const emotionEmojiMap = {
  '专注': '🧠', '紧张': '😰', '自信': '😊', '平静': '😌',
  '兴奋': '🤩', '困惑': '🤔', '满意': '😄', '失望': '😞',
  '思考': '💭', '愉悦': '😁'
}
const emotionEmoji = ref('😊')

// --- 滚动到问答底部 ---
function scrollQaBottom() {
  nextTick(() => {
    const el = qaListRef.value
    if (el) el.scrollTop = el.scrollHeight
  })
}

// --- 文件选择 → 上传 ---
function onFileChange(e) {
  const file = e.target.files[0]
  if (!file) return

  connecting.value = true
  const formData = new FormData()
  formData.append('resume', file)

  pythonHttp.post(
    '/interview/start',
    formData,
    (res) => {
      const sid = res.data?.session_id
      if (sid) {
        sessionId.value = sid
        interviewEnded.value = false
        qaList.length = 0
        currentScore.value = null
        emotionData.value = null
        connectWs(sid)
      }
      connecting.value = false
    },
    () => {
      connecting.value = false
    }
  )
}

// --- WebSocket ---
function connectWs(sid) {
  wsClient.close()
  wsClient.connect(sid)

  wsClient.on('question', (data) => {
    qaList.push({ type: 'question', question_no: data.question_no, text: data.question })
    scrollQaBottom()
  })

  wsClient.on('speaking', (data) => {
    if (data.frames && data.frames.length > 0) {
      LipSyncBridge.getInstance().speak(data.frames, data.frame_duration_ms || 100)
    }
  })

  wsClient.on('answer', (data) => {
    qaList.push({ type: 'answer', question_no: data.question_no, text: data.text })
    scrollQaBottom()
  })

  wsClient.on('score', (data) => {
    currentScore.value = {
      question_no: data.question_no,
      ...data.scores,
      pros: data.pros || [],
      cons: data.cons || []
    }
  })

  wsClient.on('emotion', (data) => {
    emotionData.value = data
    const emoji = emotionEmojiMap[data.emotion]
    if (emoji) emotionEmoji.value = emoji
  })

  wsClient.on('end', () => {
    interviewEnded.value = true
  })

  wsClient.on('error', (data) => {
    console.error('[Interview] server error:', data?.message)
  })
}

onBeforeUnmount(() => {
  wsClient.close()
  LipSyncBridge.getInstance().stop()
})
</script>

<style scoped>
.top-left-logo{
  position: absolute;
  top: 20px;
  left: 28px;
  z-index: 10;
}


.interview-page {
  position: relative;
  width: 100%;
  height: 100vh;
  overflow: hidden;
  background-image: url("@/assets/pngs/interview_bg.png");
  background-size: cover;
  background-position: center;
  background-repeat: no-repeat;
}

.live2d-container {
  position: absolute;
  left: 50%;
  bottom: 0;
  transform: translateX(-50%);
  width: min(42vw, 420px);
  height: min(78vh, 680px);
  max-width: 100%;
  max-height: calc(100vh - 72px);
  overflow: hidden;
  z-index: 2;
}

/* ====== 左下角按钮区 ====== */
.start-zone {
  position: absolute;
  left: 30px;
  bottom: 2px;
  z-index: 20;
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.btn-start {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 14px 24px;
  background: linear-gradient(135deg, #6366f1, #8b5cf6);
  border: none;
  border-radius: 14px;
  color: #fff;
  font-size: 15px;
  font-weight: 600;
  cursor: pointer;
  box-shadow: 0 4px 24px rgba(99, 102, 241, 0.4);
  transition: all 0.25s;
}

.btn-start:hover:not(:disabled) {
  box-shadow: 0 6px 32px rgba(99, 102, 241, 0.6);
  transform: translateY(-1px);
}

.btn-start:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.session-badge {
  font-size: 11px;
  color: #818cf8;
  background: rgba(99, 102, 241, 0.12);
  padding: 6px 12px;
  border-radius: 8px;
  max-width: 200px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

/* ====== 右侧面板 ====== */
.right-panel {
  position: absolute;
  right: 16px;
  top: 72px;
  bottom: 90px;
  width: 380px;
  z-index: 20;
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.panel-card {
  background: rgba(15, 23, 42, 0.78);
  border: 1px solid rgba(255, 255, 255, 0.08);
  backdrop-filter: blur(16px);
  -webkit-backdrop-filter: blur(16px);
  border-radius: 18px;
  padding: 16px;
  overflow: hidden;
}

.panel-card__title {
  font-size: 12px;
  font-weight: 600;
  color: #94a3b8;
  text-transform: uppercase;
  letter-spacing: 0.5px;
  margin-bottom: 10px;
  display: flex;
  align-items: center;
  gap: 6px;
}

.dot {
  width: 7px;
  height: 7px;
  border-radius: 50%;
  display: inline-block;
  flex-shrink: 0;
}
.dot--qa { background: #3b82f6; }
.dot--score { background: #f59e0b; }
.dot--emotion { background: #10b981; }

.placeholder-text {
  color: #64748b;
  font-size: 13px;
  text-align: center;
  padding: 16px 0;
}

/* ---- 问答区 ---- */
.qa-panel {
  flex: 1;
  min-height: 160px;
  display: flex;
  flex-direction: column;
}

.qa-list {
  flex: 1;
  overflow-y: auto;
  display: flex;
  flex-direction: column;
  gap: 8px;
  padding-right: 4px;
}

.qa-list::-webkit-scrollbar { width: 4px; }
.qa-list::-webkit-scrollbar-thumb {
  background: rgba(255, 255, 255, 0.12);
  border-radius: 4px;
}

.qa-empty {
  color: #64748b;
  font-size: 13px;
  text-align: center;
  padding: 16px 0;
}

.qa-item {
  animation: fadeInUp 0.35s ease;
  padding: 10px 12px;
  border-radius: 0 10px 10px 0;
  font-size: 13px;
  line-height: 1.5;
}

.qa-item--question {
  background: rgba(59, 130, 246, 0.1);
  border-left: 3px solid #3b82f6;
  color: #e2e8f0;
}

.qa-item--answer {
  background: rgba(99, 102, 241, 0.06);
  border-left: 3px solid #818cf8;
  color: #cbd5e1;
}

.qa-no {
  font-size: 11px;
  font-weight: 600;
  margin-bottom: 2px;
}

.qa-item--question .qa-no { color: #3b82f6; }
.qa-item--answer .qa-no { color: #818cf8; }

@keyframes fadeInUp {
  from { opacity: 0; transform: translateY(10px); }
  to { opacity: 1; transform: translateY(0); }
}

/* ---- 评分区 ---- */
.score-grid {
  display: grid;
  grid-template-columns: repeat(5, 1fr);
  gap: 8px;
}

.score-item { text-align: center; }

.score-item__label {
  font-size: 10px;
  color: #64748b;
  margin-bottom: 4px;
}

.score-item__bar {
  height: 4px;
  background: rgba(255, 255, 255, 0.08);
  border-radius: 2px;
  overflow: hidden;
  margin-bottom: 3px;
}

.score-item__fill {
  height: 100%;
  border-radius: 2px;
  transition: width 0.5s ease;
}

.score-item__val {
  font-size: 14px;
  font-weight: 700;
}

.fill--logic { background: linear-gradient(90deg, #6366f1, #818cf8); }
.fill--tech { background: linear-gradient(90deg, #3b82f6, #06b6d4); }
.fill--fluency { background: linear-gradient(90deg, #f59e0b, #fbbf24); }
.fill--coverage { background: linear-gradient(90deg, #10b981, #34d399); }
.fill--confidence { background: linear-gradient(90deg, #ec4899, #f472b6); }

.color--logic { color: #818cf8; }
.color--tech { color: #06b6d4; }
.color--fluency { color: #fbbf24; }
.color--coverage { color: #34d399; }
.color--confidence { color: #f472b6; }

.pros-cons {
  display: flex;
  gap: 8px;
  margin-top: 10px;
  font-size: 11px;
}

.pros, .cons { flex: 1; }

.pros .label, .cons .label {
  font-weight: 600;
  margin-bottom: 4px;
}

.pros .label { color: #10b981; }
.cons .label { color: #ef4444; }

.tag {
  display: inline-block;
  padding: 2px 8px;
  margin: 2px 4px 2px 0;
  border-radius: 4px;
  font-size: 10px;
}

.tag--pro { background: rgba(16, 185, 129, 0.12); color: #34d399; }
.tag--con { background: rgba(239, 68, 68, 0.12); color: #f87171; }

/* ---- 情绪区 ---- */
.emotion-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 10px;
}

.emotion-tag {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  font-size: 18px;
  font-weight: 700;
  padding: 4px 14px;
  border-radius: 20px;
  background: rgba(16, 185, 129, 0.12);
  color: #34d399;
}

.emotion-conf {
  font-size: 12px;
  color: #64748b;
}

.emotion-bars {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.emotion-row {
  display: flex;
  align-items: center;
  gap: 10px;
}

.emotion-row__label {
  width: 32px;
  font-size: 11px;
  color: #94a3b8;
  text-align: right;
  flex-shrink: 0;
}

.emotion-row__track {
  flex: 1;
  height: 6px;
  background: rgba(255, 255, 255, 0.06);
  border-radius: 3px;
  overflow: hidden;
}

.emotion-row__fill {
  height: 100%;
  border-radius: 3px;
  transition: width 0.6s cubic-bezier(0.22, 1, 0.36, 1);
}

.emotion-row__val {
  width: 32px;
  font-size: 11px;
  color: #64748b;
  text-align: left;
  flex-shrink: 0;
}

.fill--nervous { background: linear-gradient(90deg, #f59e0b, #ef4444); }
.fill--confident { background: linear-gradient(90deg, #3b82f6, #10b981); }
.fill--engaged { background: linear-gradient(90deg, #6366f1, #a78bfa); }
</style>
