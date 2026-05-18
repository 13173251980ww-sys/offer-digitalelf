<template>
  <div class="interview-summary-page">
    <!-- 内容区域 -->
    <div class="content">

      <!-- 顶部统计 -->
      <div class="stats-grid">

        <div class="stat-card">
          <div class="stat-title">面试人数</div>
          <div class="stat-value">128</div>
        </div>

        <div class="stat-card">
          <div class="stat-title">平均评分</div>
          <div class="stat-value">89</div>
        </div>

        <div class="stat-card">
          <div class="stat-title">通过率</div>
          <div class="stat-value">78%</div>
        </div>

        <div class="stat-card">
          <div class="stat-title">AI分析数</div>
          <div class="stat-value">432</div>
        </div>

      </div>

      <!-- 图表区域 -->
      <div class="top-charts">

        <!-- 柱状图 -->
        <div class="chart-card">
          <div ref="barChartRef" class="chart"></div>
        </div>

        <!-- 饼状图 -->
        <div class="chart-card">
          <div ref="pieChartRef" class="chart"></div>
        </div>

      </div>

      <!-- 表格区域 -->
      <div class="table-card">

        <div class="table-title">
          面试结果分析
        </div>

        <el-table
            :data="tableData"
            style="width: 100%"
        >

          <el-table-column
              prop="name"
              label="姓名"
          />

          <el-table-column
              prop="score"
              label="分数"
          />

          <el-table-column
              prop="direction"
              label="方向"
          />

        </el-table>

      </div>

    </div>

  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import * as echarts from 'echarts'

// 图表 DOM
const barChartRef = ref(null)
const pieChartRef = ref(null)

// 表格数据
const tableData = [
  {
    name: '张三',
    score: 92,
    direction: '前端开发'
  },
  {
    name: '李四',
    score: 85,
    direction: '后端开发'
  },
  {
    name: '王五',
    score: 96,
    direction: 'AI算法'
  },
  {
    name: '赵六',
    score: 78,
    direction: '测试开发'
  }
]

onMounted(() => {
  // ======================
  // 柱状图
  // ======================

  const barChart = echarts.init(barChartRef.value)

  barChart.setOption({

    backgroundColor: 'transparent',

    title: {
      text: '技能评分',
      textStyle: {
        color: '#ffffff',
        fontSize: 18,
        fontWeight: 'bold'
      }
    },

    tooltip: {
      trigger: 'axis'
    },

    grid: {
      left: '8%',
      right: '5%',
      bottom: '10%',
      top: '20%'
    },

    xAxis: {
      data: ['Java', 'Vue', 'Python', 'AI'],

      axisLine: {
        lineStyle: {
          color: '#475569'
        }
      },

      axisLabel: {
        color: '#cbd5e1'
      }
    },

    yAxis: {

      axisLine: {
        lineStyle: {
          color: '#475569'
        }
      },

      splitLine: {
        lineStyle: {
          color: 'rgba(255,255,255,0.06)'
        }
      },

      axisLabel: {
        color: '#cbd5e1'
      }
    },

    series: [
      {
        type: 'bar',

        data: [90, 88, 95, 80],

        barWidth: 45,

        borderRadius: [10, 10, 0, 0],

        itemStyle: {
          color: new echarts.graphic.LinearGradient(
              0, 0, 0, 1,
              [
                {
                  offset: 0,
                  color: '#3b82f6'
                },
                {
                  offset: 1,
                  color: '#06b6d4'
                }
              ]
          )
        }
      }
    ]
  })

  // ======================
  // 饼状图
  // ======================

  const pieChart = echarts.init(pieChartRef.value)

  pieChart.setOption({

    backgroundColor: 'transparent',

    title: {
      text: '技术占比',

      left: 'center',

      textStyle: {
        color: '#ffffff',
        fontSize: 18,
        fontWeight: 'bold'
      }
    },

    tooltip: {
      trigger: 'item'
    },

    legend: {

      bottom: 0,

      textStyle: {
        color: '#cbd5e1'
      }
    },

    series: [
      {
        type: 'pie',

        radius: ['45%', '70%'],

        padAngle: 3,

        itemStyle: {

          borderRadius: 8,

          borderColor: '#020617',

          borderWidth: 3
        },

        label: {
          color: '#ffffff'
        },

        data: [
          { value: 40, name: 'Vue' },
          { value: 30, name: 'Python' },
          { value: 20, name: 'Java' },
          { value: 10, name: 'AI' }
        ]
      }
    ]
  })

  // 自适应
  window.addEventListener('resize', () => {
    barChart.resize()
    pieChart.resize()
  })

})
</script>

<style scoped>

.interview-summary-page{
  width: 100%;
  min-height: 100vh;

  display: flex;
  flex-direction: column;

  background:
      radial-gradient(circle at top left,
      rgba(59,130,246,0.25),
      transparent 25%),

      radial-gradient(circle at bottom right,
      rgba(168,85,247,0.22),
      transparent 25%),

      #020617;

  overflow: hidden;
}

/* 内容区域 */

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

  grid-template-columns: repeat(4, 1fr);

  gap: 20px;
}

/* 统计卡片 */

.stat-card{
  position: relative;

  overflow: hidden;

  background: rgba(15,23,42,0.72);

  border: 1px solid rgba(255,255,255,0.08);

  backdrop-filter: blur(18px);

  border-radius: 22px;

  padding: 24px;

  box-shadow:
      0 0 30px rgba(59,130,246,0.15);

  transition: all 0.3s ease;
}

.stat-card:hover{
  transform: translateY(-4px);

  box-shadow:
      0 0 40px rgba(59,130,246,0.35);
}

.stat-title{
  color: #94a3b8;

  font-size: 14px;
}

.stat-value{
  margin-top: 14px;

  color: white;

  font-size: 34px;

  font-weight: bold;
}

/* 图表区域 */

.top-charts{
  display: grid;

  grid-template-columns: 1fr 1fr;

  gap: 24px;
}

/* 图表卡片 */

.chart-card,
.table-card{
  background: rgba(15,23,42,0.72);

  border: 1px solid rgba(255,255,255,0.08);

  backdrop-filter: blur(18px);

  border-radius: 24px;

  padding: 20px;

  box-shadow:
      0 0 30px rgba(59,130,246,0.08);

  transition: all 0.3s ease;
}

.chart-card:hover,
.table-card:hover{
  transform: translateY(-3px);

  box-shadow:
      0 0 40px rgba(59,130,246,0.2);
}

/* 图表 */

.chart{
  width: 100%;
  height: 320px;
}

/* 表格标题 */

.table-title{
  color: white;

  font-size: 18px;

  font-weight: bold;

  margin-bottom: 20px;
}

/* 深色表格 */

:deep(.el-table){
  background: transparent !important;

  color: white;

  border-radius: 12px;

  overflow: hidden;
}

:deep(.el-table tr){
  background: transparent !important;
}

:deep(.el-table th){
  background: rgba(30,41,59,0.9) !important;

  color: #cbd5e1 !important;

  font-weight: 600;

  border-bottom: none !important;
}

:deep(.el-table td){
  background: transparent !important;

  color: #e2e8f0;

  border-bottom:
      1px solid rgba(255,255,255,0.05) !important;
}

:deep(.el-table__row:hover td){
  background:
      rgba(59,130,246,0.08) !important;
}

:deep(.el-table::before){
  display: none;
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