<template>
  <div ref="chartRef" class="graph-canvas"></div>
</template>

<!--
  KnowledgeGraph.vue —— 知识图谱组件
  使用 ECharts 力导向图展示 Obsidian 笔记之间的 Wiki 链接关系

  关键依赖：
    ECharts (Apache 2.0) —— 数据可视化图表库

  Props:
    graph: { nodes: Array, links: Array } —— 图谱数据
    visible: Boolean —— 是否可见（用于懒加载和 resize）
  Emits:
    select —— 点击节点时触发，传递节点 ID
-->
<script setup>
import { ref, onMounted, onUnmounted, nextTick, watch } from 'vue'
// ECharts - 数据可视化图表库 (Apache 2.0)
import * as echarts from 'echarts'

const props = defineProps({
  graph: { type: Object, default: () => ({ nodes: [], links: [] }) },
  visible: { type: Boolean, default: true }
})

const emit = defineEmits(['select'])

const chartRef = ref(null)
let chart = null
let resizeHandler = null

function buildChart() {
  if (!chartRef.value) return

  const { nodes, links } = props.graph
  if (nodes.length === 0) return

  if (!chart) {
    chart = echarts.init(chartRef.value)
    chart.on('click', (params) => {
      if (params.dataType === 'node') {
        emit('select', params.name)
      }
    })
  }

  const option = {
    backgroundColor: 'transparent',
    animationDuration: 1500,
    animationEasingUpdate: 'quinticInOut',
    tooltip: {
      trigger: 'item',
      formatter: (p) => p.data.displayName || p.name,
      backgroundColor: 'rgba(7,7,7,0.9)',
      borderColor: 'rgba(26,95,255,0.2)',
      textStyle: { color: '#bfbfbf', fontSize: 13 }
    },
    series: [{
      type: 'graph',
      layout: 'force',
      roam: true,
      draggable: true,
      force: {
        repulsion: 300,
        edgeLength: [100, 250],
        gravity: 0.1,
        friction: 0.6
      },
      data: nodes.map(n => ({
        name: n.id,
        displayName: n.name,
        symbolSize: 28,
        itemStyle: {
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: '#1a5fff' },
            { offset: 1, color: '#03e0e3' }
          ])
        },
        label: {
          show: true,
          color: '#bfbfbf',
          fontSize: 12,
          position: 'bottom',
          distance: 8,
          formatter: (p) => p.data.displayName || p.name
        }
      })),
      links: links.map(l => ({
        source: l.source,
        target: l.target,
        lineStyle: {
          color: 'rgba(26,95,255,0.5)',
          curveness: 0.2,
          width: 1.5
        }
      })),
      emphasis: {
        focus: 'adjacency',
        itemStyle: {
          borderColor: '#03e0e3',
          borderWidth: 2
        },
        lineStyle: {
          color: 'rgba(3,224,227,0.8)',
          width: 2.5
        },
        label: {
          color: '#ffffff'
        }
      }
    }]
  }

  // Link nodes that don't match won't render — log for diagnosis
  const nodeNames = new Set(nodes.map(n => n.id))
  const badLinks = links.filter(l => !nodeNames.has(l.source) || !nodeNames.has(l.target))
  if (badLinks.length > 0) {
    console.warn('Graph links with unmatched source/target:', badLinks.slice(0, 5))
  }

  chart.setOption(option, true)
}

watch(() => props.visible, async (val) => {
  if (val) {
    await nextTick()
    if (!chart) {
      buildChart()
    }
    chart?.resize()
  }
})

onMounted(async () => {
  await nextTick()
  if (props.visible) {
    buildChart()
  }
  resizeHandler = () => chart?.resize()
  window.addEventListener('resize', resizeHandler)
})

onUnmounted(() => {
  window.removeEventListener('resize', resizeHandler)
  chart?.dispose()
  chart = null
})
</script>

<style scoped>
.graph-canvas {
  width: 100%;
  height: 100%;
  min-height: 400px;
}
</style>
