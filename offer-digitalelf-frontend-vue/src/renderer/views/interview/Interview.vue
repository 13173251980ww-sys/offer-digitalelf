<template>
  <div class="interview-page">
    <router-link to="/main-menu">
      <Logo class="top-left-logo"/>
    </router-link>
    <SettingsButton/>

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

    <!-- 面试完成弹窗 -->
    <div class="completion-overlay" v-if="interviewEnded">
      <div class="completion-card">
        <div class="completion-icon">&#10003;</div>
        <div class="completion-title">面试已完成</div>
        <div class="completion-subtitle">报告已生成，即将返回主菜单</div>
        <div class="completion-countdown">{{ countdown }} 秒后自动跳转</div>
        <button class="completion-btn" @click="goMainMenu">返回主菜单</button>
      </div>
    </div>

    <!-- 底部回答输入区 -->
    <div class="answer-input-bar" v-if="sessionId && !interviewEnded">
      <textarea
        ref="answerInputRef"
        v-model="answerText"
        class="answer-textarea"
        placeholder="在此输入你的回答..."
        :disabled="sending || !waitingForAnswer"
        rows="2"
        @keydown.enter.exact.prevent="sendAnswer"
      ></textarea>
      <button
        class="answer-send-btn"
        :disabled="sending || !answerText.trim() || !waitingForAnswer"
        @click="sendAnswer"
      >
        <span v-if="sending" class="sending-spinner"></span>
        <span v-else>发送</span>
      </button>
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
        <div v-else-if="cameraError" class="camera-error-text">{{ cameraError }}</div>
        <div v-else class="placeholder-text">等待情绪数据...</div>
      </div>
    </div>
  </div>
</template>

<!--
  Interview.vue —— AI 面试页面
  核心面试流程：上传简历 -> 启动面试 -> WebSocket 实时通信 -> 问答/评分/情绪分析 -> 面试结束弹窗

  关键依赖：
    Live2D Cubism SDK for Web —— 虚拟数字人渲染引擎（Live2D 专有许可）
    Vue Router (MIT) —— 路由跳转
    WebSocket 原生 API —— 实时双向通信
    Axios (MIT) —— HTTP 文件上传
-->
<script setup>
import { ref, reactive, nextTick, onBeforeUnmount } from 'vue'
import { useRouter } from 'vue-router'
import Live2DCanvas from '@/components/live2d/Live2DCanvas.vue'
import Upload from '@/views/interview/components/Upload.vue'
import wsClient from '@/services/websocket/websocket'
import { pythonHttp } from '@/services/http/http'
// Live2D Cubism SDK for Web - 口型同步桥接
import { LipSyncBridge } from '@/live2d/runtime/lipsyncbridge'
import Logo from "@/components/layout/Logo.vue";
import SettingsButton from "@/components/layout/SettingsButton.vue";

const router = useRouter()

const fileInputRef = ref(null)
const qaListRef = ref(null)
const answerInputRef = ref(null)

const connecting = ref(false)
const sessionId = ref(null)
const interviewEnded = ref(false)

const qaList = reactive([])
const currentScore = ref(null)
const emotionData = ref(null)
const cameraError = ref(null)

// 文本输入相关
const answerText = ref('')
const sending = ref(false)
const waitingForAnswer = ref(false)

// 面试完成倒计时跳转
const countdown = ref(5)
let countdownTimer = null

function startCountdown() {
  countdown.value = 5
  countdownTimer = setInterval(() => {
    countdown.value--
    if (countdown.value <= 0) {
      clearInterval(countdownTimer)
      router.push('/main-menu')
    }
  }, 1000)
}

function goMainMenu() {
  if (countdownTimer) clearInterval(countdownTimer)
  router.push('/main-menu')
}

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
        cameraError.value = null
        answerText.value = ''
        waitingForAnswer.value = false
        connectWs(sid)
      }
      connecting.value = false
    },
    () => {
      connecting.value = false
    }
  )
}

// --- 发送文本回答 ---
function sendAnswer() {
  const text = answerText.value.trim()
  if (!text || sending.value || !waitingForAnswer.value) return

  sending.value = true
  waitingForAnswer.value = false

  // 立即在本地展示回答
  const lastQ = qaList.filter(item => item.type === 'question').pop()
  const qNo = lastQ ? lastQ.question_no : 0
  qaList.push({ type: 'answer', question_no: qNo, text })
  scrollQaBottom()

  // 通过 WebSocket 发送到服务端
  wsClient.send({ type: 'answer', text })

  answerText.value = ''
  sending.value = false
}

// --- WebSocket ---
function connectWs(sid) {
  wsClient.close()
  wsClient.connect(sid)

  wsClient.on('question', (data) => {
    qaList.push({ type: 'question', question_no: data.question_no, text: data.question })
    waitingForAnswer.value = true
    answerText.value = ''
    scrollQaBottom()
    // 自动聚焦输入框
    nextTick(() => {
      answerInputRef.value?.focus()
    })
  })

  wsClient.on('speaking', (data) => {
    if (data.frames && data.frames.length > 0) {
      LipSyncBridge.getInstance().speak(data.frames, data.frame_duration_ms || 100)
    }
  })

  wsClient.on('answer', (data) => {
    // 服务端回传的语音识别结果（语音输入时）——避免与本地已展示的文本重复
    const lastAnswer = qaList.filter(item => item.type === 'answer').pop()
    if (!lastAnswer || lastAnswer.text !== data.text) {
      qaList.push({ type: 'answer', question_no: data.question_no, text: data.text })
      scrollQaBottom()
    }
    waitingForAnswer.value = false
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

  wsClient.on('camera_error', (data) => {
    cameraError.value = data.message || '摄像头启动失败'
    console.warn('[Interview] camera error:', data.message)
  })

  wsClient.on('report', (data) => {
    // 保存最终报告数据（可在 summary 页面使用）
    console.log('[Interview] final report received:', data)
  })

  wsClient.on('end', () => {
    interviewEnded.value = true
    waitingForAnswer.value = false
    startCountdown()
  })

  wsClient.on('error', (data) => {
    console.error('[Interview] server error:', data?.message)
  })
}

onBeforeUnmount(() => {
  if (countdownTimer) clearInterval(countdownTimer)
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

.camera-error-text {
  color: #ff7875;
  font-size: 12px;
  text-align: left;
  padding: 10px 12px;
  background: rgba(255, 77, 79, 0.08);
  border: 1px solid rgba(255, 77, 79, 0.2);
  border-radius: 8px;
  line-height: 1.5;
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

/* ====== 底部回答输入区 ====== */
.answer-input-bar {
  position: fixed;
  bottom: 16px;
  left: 50%;
  transform: translateX(-50%);
  z-index: 30;
  display: flex;
  align-items: flex-end;
  gap: 10px;
  width: min(600px, 90vw);
  background: rgba(15, 23, 42, 0.9);
  border: 1px solid rgba(129, 140, 248, 0.25);
  backdrop-filter: blur(16px);
  -webkit-backdrop-filter: blur(16px);
  border-radius: 16px;
  padding: 10px 14px;
  box-shadow: 0 4px 32px rgba(99, 102, 241, 0.2);
  animation: slideUp 0.35s ease;
}

@keyframes slideUp {
  from { opacity: 0; transform: translateX(-50%) translateY(20px); }
  to { opacity: 1; transform: translateX(-50%) translateY(0); }
}

.answer-textarea {
  flex: 1;
  background: rgba(255, 255, 255, 0.04);
  border: 1px solid rgba(255, 255, 255, 0.08);
  border-radius: 10px;
  padding: 10px 14px;
  color: #e2e8f0;
  font-size: 14px;
  font-family: inherit;
  line-height: 1.5;
  resize: none;
  outline: none;
  transition: border-color 0.25s;
}

.answer-textarea::placeholder {
  color: #64748b;
}

.answer-textarea:focus {
  border-color: rgba(129, 140, 248, 0.5);
}

.answer-textarea:disabled {
  opacity: 0.4;
  cursor: not-allowed;
}

.answer-send-btn {
  flex-shrink: 0;
  display: flex;
  align-items: center;
  justify-content: center;
  min-width: 72px;
  height: 42px;
  padding: 0 20px;
  background: linear-gradient(135deg, #6366f1, #8b5cf6);
  border: none;
  border-radius: 10px;
  color: #fff;
  font-size: 14px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.25s;
  box-shadow: 0 4px 16px rgba(99, 102, 241, 0.35);
}

.answer-send-btn:hover:not(:disabled) {
  box-shadow: 0 6px 24px rgba(99, 102, 241, 0.55);
  transform: translateY(-1px);
}

.answer-send-btn:disabled {
  opacity: 0.4;
  cursor: not-allowed;
}

.sending-spinner {
  width: 18px;
  height: 18px;
  border: 2px solid rgba(255, 255, 255, 0.3);
  border-top-color: #fff;
  border-radius: 50%;
  animation: spin 0.6s linear infinite;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

/* ====== 面试完成弹窗 ====== */
.completion-overlay {
  position: fixed;
  inset: 0;
  z-index: 100;
  display: flex;
  align-items: center;
  justify-content: center;
  background: rgba(0, 0, 0, 0.6);
  backdrop-filter: blur(8px);
  -webkit-backdrop-filter: blur(8px);
  animation: fadeIn 0.4s ease;
}

@keyframes fadeIn {
  from { opacity: 0; }
  to { opacity: 1; }
}

.completion-card {
  background: rgba(15, 23, 42, 0.95);
  border: 1px solid rgba(16, 185, 129, 0.3);
  border-radius: 24px;
  padding: 40px 48px;
  text-align: center;
  box-shadow: 0 8px 48px rgba(16, 185, 129, 0.2);
  animation: popIn 0.4s cubic-bezier(0.22, 1, 0.36, 1);
  max-width: 420px;
  width: 90vw;
}

@keyframes popIn {
  from { opacity: 0; transform: scale(0.85); }
  to { opacity: 1; transform: scale(1); }
}

.completion-icon {
  width: 56px;
  height: 56px;
  margin: 0 auto 16px;
  background: linear-gradient(135deg, #10b981, #34d399);
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 28px;
  color: #fff;
  font-weight: 700;
}

.completion-title {
  font-size: 22px;
  font-weight: 700;
  color: #f1f5f9;
  margin-bottom: 8px;
}

.completion-subtitle {
  font-size: 14px;
  color: #94a3b8;
  margin-bottom: 16px;
}

.completion-countdown {
  font-size: 13px;
  color: #64748b;
  margin-bottom: 24px;
}

.completion-btn {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  padding: 12px 32px;
  background: linear-gradient(135deg, #6366f1, #8b5cf6);
  border: none;
  border-radius: 12px;
  color: #fff;
  font-size: 15px;
  font-weight: 600;
  cursor: pointer;
  box-shadow: 0 4px 20px rgba(99, 102, 241, 0.4);
  transition: all 0.25s;
}

.completion-btn:hover {
  box-shadow: 0 6px 28px rgba(99, 102, 241, 0.6);
  transform: translateY(-1px);
}
</style>
