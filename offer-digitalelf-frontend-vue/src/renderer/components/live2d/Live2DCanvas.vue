<template>
  <div ref="rootRef" class="live2d-canvas"></div>
</template>

<!--
  Live2DCanvas.vue —— Live2D 虚拟数字人渲染容器
  使用 Live2D Cubism SDK for Web 初始化并运行 Live2D 模型

  关键依赖：
    Live2D Cubism SDK for Web —— 虚拟数字人渲染引擎（Live2D 专有许可）
-->
<script setup>
import { onBeforeUnmount, onMounted, ref } from 'vue'
// Live2D Cubism SDK for Web - 虚拟数字人渲染引擎
import { LAppDelegate } from '@/live2d/runtime/lappdelegate'

const rootRef = ref(null)

onMounted(() => {
  if (!rootRef.value) return

  const delegate = LAppDelegate.getInstance()

  if (delegate.initialize(rootRef.value)) {
    delegate.run()
  }
})

onBeforeUnmount(() => {
  LAppDelegate.releaseInstance()
})
</script>

<style scoped>
.live2d-canvas {
  width: 100%;
  height: 100%;
}
</style>
