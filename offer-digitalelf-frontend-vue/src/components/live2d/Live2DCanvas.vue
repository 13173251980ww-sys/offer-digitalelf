<template>
  <div ref="rootRef" class="live2d-canvas"></div>
</template>

<script setup>
import { onBeforeUnmount, onMounted, ref } from 'vue'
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
