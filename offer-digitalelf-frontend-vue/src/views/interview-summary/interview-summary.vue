<template>
  <div class="interview-summary-page">
    <div class="content">

      <!-- 加载中 -->
      <div v-if="loading" class="state-box">
        <div class="state-text">加载中...</div>
      </div>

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

        <!-- 图表区域 -->
        <div class="top-charts">
          <div class="chart-card">
            <div ref="barChartRef" class="chart"></div>
          </div>
          <div class="chart-card">
            <div ref="radarChartRef" class="chart"></div>
          </div>
        </div>

        <!-- 面试问答记录 -->
        <div class="records-card">
          <div class="section-title">面试问答记录</div>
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
                  <span
                    v-for="dim in dims"
                    :key="dim.key"
                    class="record-score-item"
                  >
                    {{ dim.label }}: {{ rec.scores[dim.scoreKey] }}
                  </span>
                </div>
              </div>
            </div>
          </div>
        </div>

        <!-- 情绪分析 -->
        <div class="emotion-card">
          <div class="section-title">情绪分析</div>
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
        <div class="report-card">
          <div class="section-title">综合评估报告</div>
          <div class="report-body">{{ summaryData.summary }}</div>
        </div>
      </template>

    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted, nextTick } from 'vue'
import { useRoute } from 'vue-router'
import * as echarts from 'echarts'
import { getSummaryById } from '@/services/api/summaries.js'

const route = useRoute()
const sessionId = route.query.id || ''

const loading = ref(true)
const notFound = ref(false)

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

function buildCharts() {
  const scores = summaryData.value.avg_scores
  const labels = dims.map(d => d.label)
  const values = dims.map(d => scores[d.key] || 0)

  if (barChartRef.value) {
    barChart = echarts.init(barChartRef.value)

    const barColors = [
      new echarts.graphic.LinearGradient(0, 0, 0, 1, [
        { offset: 0, color: '#3b82f6' }, { offset: 1, color: '#06b6d4' }
      ]),
      new echarts.graphic.LinearGradient(0, 0, 0, 1, [
        { offset: 0, color: '#6366f1' }, { offset: 1, color: '#818cf8' }
      ]),
      new echarts.graphic.LinearGradient(0, 0, 0, 1, [
        { offset: 0, color: '#10b981' }, { offset: 1, color: '#34d399' }
      ]),
      new echarts.graphic.LinearGradient(0, 0, 0, 1, [
        { offset: 0, color: '#f59e0b' }, { offset: 1, color: '#fbbf24' }
      ]),
      new echarts.graphic.LinearGradient(0, 0, 0, 1, [
        { offset: 0, color: '#a855f7' }, { offset: 1, color: '#c084fc' }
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
        axisLine: { lineStyle: { color: '#475569' } },
        axisLabel: { color: '#cbd5e1' }
      },
      yAxis: {
        min: 0,
        max: 100,
        axisLine: { lineStyle: { color: '#475569' } },
        splitLine: { lineStyle: { color: 'rgba(255,255,255,0.06)' } },
        axisLabel: { color: '#cbd5e1' }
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
            color: '#cbd5e1',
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
        axisName: { color: '#cbd5e1', fontSize: 12 },
        splitArea: {
          areaStyle: {
            color: ['rgba(59,130,246,0.06)', 'rgba(59,130,246,0.02)']
          }
        },
        splitLine: { lineStyle: { color: 'rgba(255,255,255,0.1)' } },
        axisLine: { lineStyle: { color: 'rgba(255,255,255,0.1)' } }
      },
      series: [
        {
          type: 'radar',
          data: [
            {
              value: values,
              name: '面试评分',
              areaStyle: { color: 'rgba(99,102,241,0.25)' },
              lineStyle: { color: '#818cf8', width: 2 },
              itemStyle: { color: '#c084fc' },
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
  width: 100%;
  min-height: 100vh;
  display: flex;
  flex-direction: column;
  background:
      radial-gradient(circle at top left, rgba(59,130,246,0.25), transparent 25%),
      radial-gradient(circle at bottom right, rgba(168,85,247,0.22), transparent 25%),
      #020617;
  overflow: hidden;
}

.content{
  flex: 1;
  padding: 24px;
  display: flex;
  flex-direction: column;
  gap: 24px;
}

/* 状态占位 */

.state-box{
  flex: 1;
  display: flex;
  align-items: center;
  justify-content: center;
}

.state-text{
  color: #94a3b8;
  font-size: 18px;
}

/* 候选人信息 */

.candidate-card{
  display: flex;
  align-items: center;
  gap: 20px;
  background: rgba(15,23,42,0.72);
  border: 1px solid rgba(255,255,255,0.08);
  backdrop-filter: blur(18px);
  border-radius: 24px;
  padding: 24px 28px;
  box-shadow: 0 0 30px rgba(59,130,246,0.12);
}

.candidate-avatar{
  font-size: 48px;
  width: 72px;
  height: 72px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: rgba(99,102,241,0.15);
  border-radius: 50%;
  flex-shrink: 0;
}

.candidate-name{
  color: #ffffff;
  font-size: 24px;
  font-weight: bold;
}

.candidate-role{
  color: #818cf8;
  font-size: 16px;
  margin-top: 2px;
}

.candidate-meta{
  color: #94a3b8;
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
  background: rgba(99,102,241,0.15);
  color: #a5b4fc;
  padding: 4px 14px;
  border-radius: 20px;
  font-size: 13px;
  border: 1px solid rgba(129,140,248,0.25);
}

/* 顶部统计 */

.stats-grid{
  display: grid;
  grid-template-columns: repeat(6, 1fr);
  gap: 16px;
}

.stat-card{
  position: relative;
  overflow: hidden;
  background: rgba(15,23,42,0.72);
  border: 1px solid rgba(255,255,255,0.08);
  backdrop-filter: blur(18px);
  border-radius: 22px;
  padding: 20px;
  box-shadow: 0 0 30px rgba(59,130,246,0.15);
  transition: all 0.3s ease;
}

.stat-card:hover{
  transform: translateY(-4px);
  box-shadow: 0 0 40px rgba(59,130,246,0.35);
}

.stat-card.featured{
  border-color: rgba(129,140,248,0.35);
  box-shadow: 0 0 36px rgba(99,102,241,0.28);
}

.stat-card.featured .stat-value{
  background: linear-gradient(135deg, #818cf8, #c084fc);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

.stat-title{
  color: #94a3b8;
  font-size: 14px;
}

.stat-value{
  margin-top: 10px;
  color: white;
  font-size: 34px;
  font-weight: bold;
}

.stat-sub{
  margin-top: 4px;
  color: #64748b;
  font-size: 12px;
  letter-spacing: 1px;
}

/* 图表区域 */

.top-charts{
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 24px;
}

.chart-card,
.report-card,
.records-card,
.emotion-card{
  background: rgba(15,23,42,0.72);
  border: 1px solid rgba(255,255,255,0.08);
  backdrop-filter: blur(18px);
  border-radius: 24px;
  padding: 20px;
  box-shadow: 0 0 30px rgba(59,130,246,0.08);
  transition: all 0.3s ease;
}

.chart-card:hover,
.report-card:hover,
.records-card:hover,
.emotion-card:hover{
  transform: translateY(-3px);
  box-shadow: 0 0 40px rgba(59,130,246,0.2);
}

.chart{
  width: 100%;
  height: 340px;
}

/* 通用 section 标题 */

.section-title{
  color: white;
  font-size: 18px;
  font-weight: bold;
  margin-bottom: 18px;
}

/* 问答记录 */

.record-list{
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.record-item{
  background: rgba(255,255,255,0.03);
  border: 1px solid rgba(255,255,255,0.06);
  border-radius: 14px;
  overflow: hidden;
  transition: border-color 0.2s ease;
}

.record-item--open{
  border-color: rgba(99,102,241,0.4);
  background: rgba(99,102,241,0.06);
}

.record-header{
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 16px 20px;
  cursor: pointer;
  user-select: none;
  transition: background 0.15s ease;
}

.record-header:hover{
  background: rgba(255,255,255,0.04);
}

.record-no{
  background: rgba(99,102,241,0.2);
  color: #a5b4fc;
  padding: 2px 10px;
  border-radius: 8px;
  font-size: 13px;
  font-weight: bold;
  flex-shrink: 0;
}

.record-question{
  color: #e2e8f0;
  font-size: 15px;
  font-weight: 600;
  line-height: 1.5;
  flex: 1;
}

.record-arrow{
  color: #64748b;
  font-size: 12px;
  flex-shrink: 0;
  transition: transform 0.25s ease;
}

.record-arrow.open{
  transform: rotate(180deg);
  color: #a5b4fc;
}

.record-detail{
  padding: 0 20px 18px 20px;
}

.record-answer{
  color: #94a3b8;
  font-size: 14px;
  line-height: 1.8;
  padding: 14px 16px;
  background: rgba(255,255,255,0.03);
  border-radius: 10px;
  border-left: 3px solid rgba(99,102,241,0.35);
}

.record-scores{
  display: flex;
  gap: 16px;
  margin-top: 14px;
  flex-wrap: wrap;
}

.record-score-item{
  color: #64748b;
  font-size: 12px;
  background: rgba(255,255,255,0.04);
  padding: 3px 10px;
  border-radius: 6px;
}

/* 情绪分析 */

.emotion-grid{
  display: flex;
  gap: 32px;
}

.emotion-main{
  flex-shrink: 0;
  min-width: 180px;
}

.emotion-label{
  color: #94a3b8;
  font-size: 14px;
}

.emotion-value{
  color: #ffffff;
  font-size: 32px;
  font-weight: bold;
  margin-top: 6px;
}

.emotion-comment{
  color: #64748b;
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
  color: #cbd5e1;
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
  background: linear-gradient(90deg, #6366f1, #818cf8);
}

.emotion-bar-fill.nervousness{
  background: linear-gradient(90deg, #f59e0b, #fbbf24);
}

.emotion-bar-fill.engagement{
  background: linear-gradient(90deg, #10b981, #34d399);
}

.emotion-bar-val{
  color: #94a3b8;
  font-size: 13px;
  width: 40px;
  text-align: right;
  flex-shrink: 0;
}

/* 综合报告 */

.report-body{
  color: #cbd5e1;
  font-size: 15px;
  line-height: 1.9;
  text-indent: 2em;
}

/* 滚动条 */

::-webkit-scrollbar{
  width: 6px;
}

::-webkit-scrollbar-thumb{
  background: rgba(255,255,255,0.15);
  border-radius: 10px;
}

</style>
