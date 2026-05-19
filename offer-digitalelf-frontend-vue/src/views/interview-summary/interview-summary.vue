<template>
  <div class="interview-summary-page">
    <div class="content">

      <!-- 顶部统计卡片 -->
      <div class="stats-grid">

        <div class="stat-card featured">
          <div class="stat-title">综合评分</div>
          <div class="stat-value">{{ summaryData.overall_score }}</div>
          <div class="stat-sub">Overall Score</div>
        </div>

        <div class="stat-card">
          <div class="stat-title">技术能力</div>
          <div class="stat-value">{{ summaryData.avg_scores.score_tech }}</div>
        </div>

        <div class="stat-card">
          <div class="stat-title">逻辑思维</div>
          <div class="stat-value">{{ summaryData.avg_scores.score_logic }}</div>
        </div>

        <div class="stat-card">
          <div class="stat-title">知识覆盖</div>
          <div class="stat-value">{{ summaryData.avg_scores.score_coverage }}</div>
        </div>

        <div class="stat-card">
          <div class="stat-title">语言表达</div>
          <div class="stat-value">{{ summaryData.avg_scores.score_fluency }}</div>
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

      <!-- 综合报告 -->
      <div class="report-card">
        <div class="report-title">综合评估报告</div>
        <div class="report-body">{{ summaryData.final_report }}</div>
      </div>

    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import * as echarts from 'echarts'

// ======================
// 模拟后端返回数据
// ======================
const summaryData = ref({
  avg_scores: {
    score_logic: 87.0,
    score_tech: 91.3,
    score_fluency: 84.3,
    score_coverage: 89.7
  },
  overall_score: 88.1,
  final_report: '候选人具备较强 Java 后端开发能力，在订单状态流转、支付回调、Redis 幂等控制等方面具有真实项目经验。整体回答逻辑清晰，技术正确性较高，能够结合工程实践进行分析，但在高并发极限场景、缓存一致性以及系统容灾设计方面仍有提升空间，综合表现良好，建议进入下一轮技术面试。'
})

// 维度映射
const dims = [
  { key: 'score_logic', label: '逻辑思维' },
  { key: 'score_tech', label: '技术能力' },
  { key: 'score_fluency', label: '语言表达' },
  { key: 'score_coverage', label: '知识覆盖' }
]

const barChartRef = ref(null)
const radarChartRef = ref(null)

onMounted(() => {
  const scores = summaryData.value.avg_scores
  const labels = dims.map(d => d.label)
  const values = dims.map(d => scores[d.key])

  // ======================
  // 柱状图 — 维度评分
  // ======================
  const barChart = echarts.init(barChartRef.value)

  const barColors = [
    new echarts.graphic.LinearGradient(0, 0, 0, 1, [
      { offset: 0, color: '#6366f1' }, { offset: 1, color: '#818cf8' }
    ]),
    new echarts.graphic.LinearGradient(0, 0, 0, 1, [
      { offset: 0, color: '#3b82f6' }, { offset: 1, color: '#06b6d4' }
    ]),
    new echarts.graphic.LinearGradient(0, 0, 0, 1, [
      { offset: 0, color: '#f59e0b' }, { offset: 1, color: '#fbbf24' }
    ]),
    new echarts.graphic.LinearGradient(0, 0, 0, 1, [
      { offset: 0, color: '#10b981' }, { offset: 1, color: '#34d399' }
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

  // ======================
  // 雷达图 — 能力画像
  // ======================
  const radarChart = echarts.init(radarChartRef.value)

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

  // 自适应
  const resize = () => {
    barChart.resize()
    radarChart.resize()
  }
  window.addEventListener('resize', resize)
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

/* 顶部统计 */

.stats-grid{
  display: grid;
  grid-template-columns: repeat(5, 1fr);
  gap: 20px;
}

.stat-card{
  position: relative;
  overflow: hidden;
  background: rgba(15,23,42,0.72);
  border: 1px solid rgba(255,255,255,0.08);
  backdrop-filter: blur(18px);
  border-radius: 22px;
  padding: 24px;
  box-shadow: 0 0 30px rgba(59,130,246,0.15);
  transition: all 0.3s ease;
}

.stat-card:hover{
  transform: translateY(-4px);
  box-shadow: 0 0 40px rgba(59,130,246,0.35);
}

/* 综合评分高亮卡片 */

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
.report-card{
  background: rgba(15,23,42,0.72);
  border: 1px solid rgba(255,255,255,0.08);
  backdrop-filter: blur(18px);
  border-radius: 24px;
  padding: 20px;
  box-shadow: 0 0 30px rgba(59,130,246,0.08);
  transition: all 0.3s ease;
}

.chart-card:hover,
.report-card:hover{
  transform: translateY(-3px);
  box-shadow: 0 0 40px rgba(59,130,246,0.2);
}

.chart{
  width: 100%;
  height: 340px;
}

/* 综合报告 */

.report-title{
  color: white;
  font-size: 18px;
  font-weight: bold;
  margin-bottom: 18px;
}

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
