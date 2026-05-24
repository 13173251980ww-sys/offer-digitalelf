<template>
  <div class="interview-summary-page">
    <router-link to="/main-menu">
      <Logo class="top-right-logo" />
    </router-link>
    <SettingsButton/>
    <div class="content">

      <!-- 加载中 -->
      <LoadingOverlay v-if="loading" />

      <!-- 无 id -->
      <div v-else-if="!sessionId" class="state-box">
        <div class="state-text">请从面试存档列表进入</div>
      </div>

      <!-- 查询无结果 -->
      <div v-else-if="notFound" class="state-box">
        <div class="state-text">暂无该面试记录</div>
      </div>

      <!-- 正常数据 -->
      <template v-else>
        <!-- 候选人信息 -->
        <div class="candidate-card">
          <div class="candidate-avatar">👤</div>
          <div class="candidate-info">
            <div class="candidate-name">{{ summaryData.candidate.name }}</div>
            <div class="candidate-role">{{ summaryData.candidate.target_role }}</div>
            <div class="candidate-meta">
              <span>{{ summaryData.candidate.years_experience }} 年经验</span>
            </div>
            <div class="skill-tags">
              <span
                v-for="skill in summaryData.candidate.skills"
                :key="skill"
                class="skill-tag"
              >{{ skill }}</span>
            </div>
          </div>
        </div>

        <!-- 顶部统计卡片 -->
        <div class="stats-grid">
          <div class="stat-card featured">
            <div class="stat-title">综合评分</div>
            <div class="stat-value">{{ summaryData.overall_avg }}</div>
            <div class="stat-sub">Overall Score</div>
          </div>
          <div class="stat-card" v-for="dim in dims" :key="dim.key">
            <div class="stat-title">{{ dim.label }}</div>
            <div class="stat-value">{{ summaryData.avg_scores[dim.key] }}</div>
          </div>
        </div>

        <!-- 全局 Tab 切换 -->
        <div class="tab-card">
          <div class="tab-header">
            <button class="tab-btn" :class="{ active: activeTab === 'charts'  }" @click="switchTab('charts')" >图表分析</button>
            <button class="tab-btn" :class="{ active: activeTab === 'records' }" @click="switchTab('records')">面试问答</button>
            <button class="tab-btn" :class="{ active: activeTab === 'emotion' }" @click="switchTab('emotion')">情绪分析</button>
            <button class="tab-btn" :class="{ active: activeTab === 'report'  }" @click="switchTab('report')" >综合报告</button>
          </div>

          <!-- 图表分析 -->
          <div class="tab-body" v-show="activeTab === 'charts'">
            <div class="top-charts">
              <div class="chart-card">
                <div ref="barChartRef" class="chart"></div>
              </div>
              <div class="chart-card">
                <div ref="radarChartRef" class="chart"></div>
              </div>
            </div>
          </div>

          <!-- 面试问答 -->
          <div class="tab-body tab-body--scroll" v-show="activeTab === 'records'">
            <div class="record-list">
              <div
                class="record-item"
                v-for="rec in summaryData.interview_records"
                :key="rec.question_no"
                :class="{ 'record-item--open': expandedItems[rec.question_no] }"
              >
                <div class="record-header" @click="toggleRecord(rec.question_no)">
                  <span class="record-no">Q{{ rec.question_no }}</span>
                  <span class="record-question">{{ rec.question }}</span>
                  <span class="record-arrow" :class="{ open: expandedItems[rec.question_no] }">&#9660;</span>
                </div>
                <div class="record-detail" v-show="expandedItems[rec.question_no]">
                  <div class="record-answer">{{ rec.answer }}</div>
                  <div class="record-scores">
                    <span v-for="dim in dims" :key="dim.key" class="record-score-item">
                      {{ dim.label }}: {{ rec.scores[dim.scoreKey] }}
                    </span>
                  </div>
                </div>
              </div>
            </div>
          </div>

          <!-- 情绪分析 -->
          <div class="tab-body tab-body--scroll" v-show="activeTab === 'emotion'">
            <div class="emotion-grid">
              <div class="emotion-main">
                <div class="emotion-label">主要情绪</div>
                <div class="emotion-value">{{ summaryData.emotion_analysis.overall_dominant_emotion }}</div>
                <div class="emotion-comment">{{ summaryData.emotion_analysis.comment }}</div>
              </div>
              <div class="emotion-bars">
                <div class="emotion-bar-item">
                  <div class="emotion-bar-label">自信度</div>
                  <div class="emotion-bar-track">
                    <div
                      class="emotion-bar-fill confidence"
                      :style="{ width: (summaryData.emotion_analysis.avg_confidence * 100) + '%' }"
                    ></div>
                  </div>
                  <span class="emotion-bar-val">{{ (summaryData.emotion_analysis.avg_confidence * 100).toFixed(0) }}%</span>
                </div>
                <div class="emotion-bar-item">
                  <div class="emotion-bar-label">紧张度</div>
                  <div class="emotion-bar-track">
                    <div
                      class="emotion-bar-fill nervousness"
                      :style="{ width: (summaryData.emotion_analysis.avg_nervousness * 100) + '%' }"
                    ></div>
                  </div>
                  <span class="emotion-bar-val">{{ (summaryData.emotion_analysis.avg_nervousness * 100).toFixed(0) }}%</span>
                </div>
                <div class="emotion-bar-item">
                  <div class="emotion-bar-label">参与度</div>
                  <div class="emotion-bar-track">
                    <div
                      class="emotion-bar-fill engagement"
                      :style="{ width: (summaryData.emotion_analysis.avg_engagement * 100) + '%' }"
                    ></div>
                  </div>
                  <span class="emotion-bar-val">{{ (summaryData.emotion_analysis.avg_engagement * 100).toFixed(0) }}%</span>
                </div>
              </div>
            </div>
          </div>

          <!-- 综合报告 -->
          <div class="tab-body tab-body--scroll" v-show="activeTab === 'report'">
            <div class="report-body">{{ summaryData.summary }}</div>
          </div>
        </div>
      </template>

    </div>
  </div>
</template>

<!--
  InterviewSummary.vue —— 面试总结/报告页
  展示候选人信息、综合评分、ECharts 图表分析、问答记录、情绪分析、综合报告
  通过 URL query 参数 id 获取面试会话数据

  关键依赖：
    ECharts (Apache 2.0) —— 数据可视化图表库（柱状图、雷达图）
    ECharts —— 数据可视化图表库 (Apache 2.0)
    Vue Router (MIT) —— 路由参数获取
    Axios (MIT) —— HTTP 数据请求
-->
<script setup>
import { ref, onMounted, onUnmounted, nextTick, watch } from 'vue'
import { useRoute } from 'vue-router'
// ECharts - 数据可视化图表库 (Apache 2.0)
import * as echarts from 'echarts'
import { getSummaryById } from '@/services/api/summaries.js'
import Logo from '@/components/layout/Logo.vue'
import SettingsButton from '@/components/layout/SettingsButton.vue'
import LoadingOverlay from '@/components/common/LoadingOverlay.vue'

const route = useRoute()
const sessionId = route.query.id || ''

const loading = ref(true)
const notFound = ref(false)
const activeTab = ref('charts')

const summaryData = ref({
  candidate: { name: '', target_role: '', years_experience: 0, skills: [] },
  avg_scores: {},
  overall_avg: 0,
  interview_records: [],
  summary: '',
  emotion_analysis: { overall_dominant_emotion: '', avg_confidence: 0, avg_nervousness: 0, avg_engagement: 0, comment: '' }
})

const dims = [
  { key: 'score_tech_avg', scoreKey: 'score_tech', label: '技术能力' },
  { key: 'score_logic_avg', scoreKey: 'score_logic', label: '逻辑思维' },
  { key: 'score_coverage_avg', scoreKey: 'score_coverage', label: '知识覆盖' },
  { key: 'score_fluency_avg', scoreKey: 'score_fluency', label: '语言表达' },
  { key: 'score_confidence_avg', scoreKey: 'score_confidence', label: '自信程度' }
]

const barChartRef = ref(null)
const radarChartRef = ref(null)

const expandedItems = ref({})

let barChart = null
let radarChart = null

function toggleRecord(no) {
  expandedItems.value[no] = !expandedItems.value[no]
}

function switchTab(tab) {
  activeTab.value = tab
}

function buildCharts() {
  const scores = summaryData.value.avg_scores
  const labels = dims.map(d => d.label)
  const values = dims.map(d => scores[d.key] || 0)

  if (barChartRef.value) {
    barChart = echarts.init(barChartRef.value)

    const barColors = [
      new echarts.graphic.LinearGradient(0, 0, 0, 1, [
        { offset: 0, color: '#1a5fff' }, { offset: 1, color: '#03e0e3' }
      ]),
      new echarts.graphic.LinearGradient(0, 0, 0, 1, [
        { offset: 0, color: '#0036b3' }, { offset: 1, color: '#02aeb0' }
      ]),
      new echarts.graphic.LinearGradient(0, 0, 0, 1, [
        { offset: 0, color: '#0046e6' }, { offset: 1, color: '#4ffbfd' }
      ]),
      new echarts.graphic.LinearGradient(0, 0, 0, 1, [
        { offset: 0, color: '#002780' }, { offset: 1, color: '#027c7e' }
      ]),
      new echarts.graphic.LinearGradient(0, 0, 0, 1, [
        { offset: 0, color: '#1a5fff' }, { offset: 1, color: '#81fcfd' }
      ])
    ]

    barChart.setOption({
      backgroundColor: 'transparent',
      title: {
        text: '维度评分对比',
        textStyle: { color: '#ffffff', fontSize: 18, fontWeight: 'bold' }
      },
      tooltip: { trigger: 'axis' },
      grid: { left: '8%', right: '5%', bottom: '10%', top: '20%' },
      xAxis: {
        data: labels,
        axisLine: { lineStyle: { color: '#404040' } },
        axisLabel: { color: '#8c8c8c' }
      },
      yAxis: {
        min: 0,
        max: 100,
        axisLine: { lineStyle: { color: '#404040' } },
        splitLine: { lineStyle: { color: 'rgba(255,255,255,0.06)' } },
        axisLabel: { color: '#8c8c8c' }
      },
      series: [
        {
          type: 'bar',
          data: values.map((v, i) => ({
            value: v,
            itemStyle: { color: barColors[i] }
          })),
          barWidth: 45,
          borderRadius: [10, 10, 0, 0],
          label: {
            show: true,
            position: 'top',
            color: '#bfbfbf',
            fontSize: 13,
            fontWeight: 'bold'
          }
        }
      ]
    })
  }

  if (radarChartRef.value) {
    radarChart = echarts.init(radarChartRef.value)

    radarChart.setOption({
      backgroundColor: 'transparent',
      title: {
        text: '能力画像',
        left: 'center',
        textStyle: { color: '#ffffff', fontSize: 18, fontWeight: 'bold' }
      },
      tooltip: { trigger: 'item' },
      radar: {
        center: ['50%', '55%'],
        radius: '62%',
        indicator: dims.map(d => ({ name: d.label, max: 100 })),
        axisName: { color: '#bfbfbf', fontSize: 12 },
        splitArea: {
          areaStyle: {
            color: ['rgba(26,95,255,0.06)', 'rgba(26,95,255,0.02)']
          }
        },
        splitLine: { lineStyle: { color: 'rgba(255,255,255,0.08)' } },
        axisLine: { lineStyle: { color: 'rgba(255,255,255,0.08)' } }
      },
      series: [
        {
          type: 'radar',
          data: [
            {
              value: values,
              name: '面试评分',
              areaStyle: { color: 'rgba(0,70,230,0.22)' },
              lineStyle: { color: '#03e0e3', width: 2 },
              itemStyle: { color: '#1cf9fc' },
              symbol: 'circle',
              symbolSize: 6
            }
          ]
        }
      ]
    })
  }
}

function onResize() {
  if (barChart) barChart.resize()
  if (radarChart) radarChart.resize()
}

watch(activeTab, (tab) => {
  if (tab === 'charts') {
    nextTick().then(() => {
      if (barChart) barChart.resize()
      if (radarChart) radarChart.resize()
    })
  }
})

onMounted(() => {
  if (!sessionId) {
    loading.value = false
    return
  }

  getSummaryById(sessionId, (res) => {
    loading.value = false
    if (res.data) {
      summaryData.value = res.data
      notFound.value = false
      nextTick().then(() => {
        buildCharts()
        window.addEventListener('resize', onResize)
      })
    } else {
      notFound.value = true
    }
  }, () => {
    loading.value = false
    notFound.value = true
  })
})

onUnmounted(() => {
  window.removeEventListener('resize', onResize)
  if (barChart) {
    barChart.dispose()
    barChart = null
  }
  if (radarChart) {
    radarChart.dispose()
    radarChart = null
  }
})
</script>

<style scoped>

.interview-summary-page{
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

.top-right-logo{
  position: absolute;
  top: 20px;
  right: 28px;
  z-index: 10;
}

.content{
  flex: 1;
  padding: 24px;
  display: flex;
  flex-direction: column;
  gap: 16px;
  min-height: 0;
}

/* ===== 状态占位 ===== */

.state-box{
  flex: 1;
  display: flex;
  align-items: center;
  justify-content: center;
}

.state-text{
  color: #8c8c8c;
  font-size: 18px;
}

/* ===== 候选人信息 ===== */

.candidate-card{
  display: flex;
  align-items: center;
  gap: 20px;
  background: rgba(0,39,128,0.10);
  border: 1px solid rgba(26,95,255,0.15);
  backdrop-filter: blur(18px);
  border-radius: var(--radius-16);
  padding: 20px 28px;
  box-shadow: 0 0 30px rgba(0,70,230,0.08);
  flex-shrink: 0;
}

.candidate-avatar{
  font-size: 48px;
  width: 72px;
  height: 72px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: rgba(26,95,255,0.12);
  border-radius: 50%;
  flex-shrink: 0;
}

.candidate-name{
  color: #ffffff;
  font-size: 24px;
  font-weight: bold;
}

.candidate-role{
  color: #4ffbfd;
  font-size: 16px;
  margin-top: 2px;
}

.candidate-meta{
  color: #8c8c8c;
  font-size: 14px;
  margin-top: 4px;
}

.skill-tags{
  display: flex;
  gap: 8px;
  margin-top: 8px;
  flex-wrap: wrap;
}

.skill-tag{
  background: rgba(26,95,255,0.12);
  color: #80a6ff;
  padding: 4px 14px;
  border-radius: var(--radius-full);
  font-size: 13px;
  border: 1px solid rgba(26,95,255,0.25);
}

/* ===== 统计卡片 ===== */

.stats-grid{
  display: grid;
  grid-template-columns: repeat(6, 1fr);
  gap: 16px;
  flex-shrink: 0;
}

.stat-card{
  position: relative;
  overflow: hidden;
  background: rgba(0,39,128,0.08);
  border: 1px solid rgba(26,95,255,0.12);
  backdrop-filter: blur(18px);
  border-radius: var(--radius-16);
  padding: 16px 20px;
  box-shadow: 0 0 20px rgba(0,70,230,0.06);
  transition: all 0.3s ease;
}

.stat-card:hover{
  transform: translateY(-4px);
  border-color: rgba(26,95,255,0.35);
  box-shadow: 0 0 30px rgba(0,70,230,0.18);
}

.stat-card.featured{
  border-color: rgba(3,224,227,0.45);
  box-shadow: 0 0 24px rgba(3,224,227,0.12);
}

.stat-card.featured .stat-value{
  background: linear-gradient(135deg, #1a5fff, #03e0e3);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

.stat-title{
  color: #8c8c8c;
  font-size: 13px;
}

.stat-value{
  margin-top: 6px;
  color: #ffffff;
  font-size: 30px;
  font-weight: bold;
}

.stat-sub{
  margin-top: 2px;
  color: #595959;
  font-size: 11px;
  letter-spacing: 1px;
}

/* ===== Tab 卡片 ===== */

.tab-card{
  background: rgba(0,39,128,0.08);
  border: 1px solid rgba(26,95,255,0.12);
  backdrop-filter: blur(18px);
  border-radius: var(--radius-16);
  box-shadow: 0 0 30px rgba(0,70,230,0.05);
  overflow: hidden;
  display: flex;
  flex-direction: column;
  flex: 1;
  min-height: 0;
}

.tab-header{
  display: flex;
  gap: 4px;
  padding: 12px 20px 0 20px;
  border-bottom: 1px solid rgba(26,95,255,0.08);
  flex-shrink: 0;
}

.tab-btn{
  background: transparent;
  border: none;
  color: #595959;
  font-size: 14px;
  font-weight: 600;
  padding: 10px 22px;
  border-radius: var(--radius-8) var(--radius-8) 0 0;
  cursor: pointer;
  transition: all 0.2s ease;
  position: relative;
}

.tab-btn::after{
  content: '';
  position: absolute;
  bottom: 0;
  left: 50%;
  transform: translateX(-50%);
  width: 0;
  height: 2px;
  background: #03e0e3;
  border-radius: 2px;
  transition: width 0.25s ease;
}

.tab-btn:hover{
  color: #bfbfbf;
  background: rgba(26,95,255,0.06);
}

.tab-btn.active{
  color: #ffffff;
}

.tab-btn.active::after{
  width: 60%;
}

.tab-body{
  flex: 1;
  min-height: 0;
  padding: 20px;
}

.tab-body--scroll{
  overflow-y: auto;
  padding-top: 12px;
}

/* ===== 图表 ===== */

.top-charts{
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 20px;
  height: 100%;
}

.chart-card{
  background: rgba(0,39,128,0.06);
  border: 1px solid rgba(26,95,255,0.08);
  border-radius: var(--radius-16);
  padding: 16px;
}

.chart{
  width: 100%;
  height: 100%;
  min-height: 280px;
}

/* ===== 问答记录 ===== */

.record-list{
  display: flex;
  flex-direction: column;
  gap: 12px;
  padding-right: 4px;
}

.record-item{
  background: rgba(0,39,128,0.06);
  border: 1px solid rgba(26,95,255,0.08);
  border-radius: 14px;
  overflow: hidden;
  transition: border-color 0.2s ease;
}

.record-item--open{
  border-color: rgba(3,224,227,0.35);
  background: rgba(0,70,230,0.08);
}

.record-header{
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 14px 18px;
  cursor: pointer;
  user-select: none;
  transition: background 0.15s ease;
}

.record-header:hover{
  background: rgba(26,95,255,0.06);
}

.record-no{
  background: rgba(26,95,255,0.15);
  color: #80a6ff;
  padding: 2px 10px;
  border-radius: var(--radius-8);
  font-size: 13px;
  font-weight: bold;
  flex-shrink: 0;
}

.record-question{
  color: #d9d9d9;
  font-size: 15px;
  font-weight: 600;
  line-height: 1.5;
  flex: 1;
}

.record-arrow{
  color: #595959;
  font-size: 12px;
  flex-shrink: 0;
  transition: transform 0.25s ease;
}

.record-arrow.open{
  transform: rotate(180deg);
  color: #03e0e3;
}

.record-detail{
  padding: 0 18px 16px 18px;
}

.record-answer{
  color: #8c8c8c;
  font-size: 14px;
  line-height: 1.8;
  padding: 14px 16px;
  background: rgba(0,39,128,0.06);
  border-radius: 10px;
  border-left: 3px solid rgba(3,224,227,0.35);
}

.record-scores{
  display: flex;
  gap: 16px;
  margin-top: 14px;
  flex-wrap: wrap;
}

.record-score-item{
  color: #595959;
  font-size: 12px;
  background: rgba(26,95,255,0.06);
  padding: 3px 10px;
  border-radius: var(--radius-8);
}

/* ===== 情绪分析 ===== */

.emotion-grid{
  display: flex;
  gap: 32px;
  padding-top: 6px;
}

.emotion-main{
  flex-shrink: 0;
  min-width: 180px;
}

.emotion-label{
  color: #8c8c8c;
  font-size: 14px;
}

.emotion-value{
  color: #ffffff;
  font-size: 32px;
  font-weight: bold;
  margin-top: 6px;
}

.emotion-comment{
  color: #595959;
  font-size: 13px;
  margin-top: 6px;
}

.emotion-bars{
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 16px;
  justify-content: center;
}

.emotion-bar-item{
  display: flex;
  align-items: center;
  gap: 12px;
}

.emotion-bar-label{
  color: #bfbfbf;
  font-size: 13px;
  width: 56px;
  flex-shrink: 0;
}

.emotion-bar-track{
  flex: 1;
  height: 10px;
  background: rgba(255,255,255,0.06);
  border-radius: 10px;
  overflow: hidden;
}

.emotion-bar-fill{
  height: 100%;
  border-radius: 10px;
  transition: width 0.6s ease;
}

.emotion-bar-fill.confidence{
  background: linear-gradient(90deg, #0046e6, #03e0e3);
}

.emotion-bar-fill.nervousness{
  background: linear-gradient(90deg, #0036b3, #027c7e);
}

.emotion-bar-fill.engagement{
  background: linear-gradient(90deg, #002780, #02aeb0);
}

.emotion-bar-val{
  color: #8c8c8c;
  font-size: 13px;
  width: 40px;
  text-align: right;
  flex-shrink: 0;
}

/* ===== 综合报告 ===== */

.report-body{
  color: #bfbfbf;
  font-size: 15px;
  line-height: 1.9;
  text-indent: 2em;
}

/* ===== 滚动条 ===== */

::-webkit-scrollbar{
  width: 6px;
}

::-webkit-scrollbar-thumb{
  background: rgba(26,95,255,0.20);
  border-radius: 10px;
}

::-webkit-scrollbar-track{
  background: transparent;
}

</style>
