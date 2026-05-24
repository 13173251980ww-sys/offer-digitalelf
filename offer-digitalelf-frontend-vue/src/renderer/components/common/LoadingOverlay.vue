<template>
  <Teleport to="body">
    <div class="loading-overlay">
      <div class="loading-content">
        <div class="loader">
          <div class="ring ring-1"></div>
          <div class="ring ring-2"></div>
          <div class="ring ring-3"></div>
          <div class="core"></div>
        </div>
        <div class="loading-text">
          <span v-for="(ch, i) in chars" :key="i" class="char" :style="{ animationDelay: i * 0.1 + 's' }">{{ ch }}</span>
        </div>
      </div>
    </div>
  </Teleport>
</template>

<!--
  LoadingOverlay.vue —— 全局加载遮罩层
  路由切换时显示，包含旋转环动画和文字波浪效果
-->
<script setup>
const chars = ['加', '载', '中', '.', '.', '.']
</script>

<style scoped>
.loading-overlay {
  position: fixed;
  inset: 0;
  z-index: 9999;
  display: flex;
  align-items: center;
  justify-content: center;
  background: rgba(7, 7, 7, 0.85);
  backdrop-filter: blur(12px);
}

.loading-content {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 32px;
}

/* ---- loader rings ---- */
.loader {
  position: relative;
  width: 80px;
  height: 80px;
}

.ring {
  position: absolute;
  inset: 0;
  border-radius: 50%;
  border: 2px solid transparent;
}

.ring-1 {
  border-top-color: #1a5fff;
  border-right-color: rgba(26, 95, 255, 0.4);
  animation: spin 1.2s linear infinite;
}

.ring-2 {
  inset: 10px;
  border-top-color: #03e0e3;
  border-left-color: rgba(3, 224, 227, 0.4);
  animation: spin 1.8s linear infinite reverse;
}

.ring-3 {
  inset: 20px;
  border-top-color: #4ffbfd;
  border-bottom-color: rgba(79, 251, 253, 0.4);
  animation: spin 2.4s linear infinite;
}

.core {
  position: absolute;
  inset: 30px;
  border-radius: 50%;
  background: linear-gradient(135deg, rgba(26, 95, 255, 0.6), rgba(3, 224, 227, 0.6));
  box-shadow: 0 0 20px rgba(3, 224, 227, 0.4), 0 0 60px rgba(26, 95, 255, 0.2);
  animation: pulse 1.5s ease-in-out infinite;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

@keyframes pulse {
  0%, 100% { transform: scale(0.85); opacity: 0.7; }
  50% { transform: scale(1.15); opacity: 1; }
}

/* ---- text wave ---- */
.loading-text {
  display: flex;
  gap: 2px;
}

.char {
  color: #8c8c8c;
  font-size: 16px;
  animation: wave 1.2s ease-in-out infinite;
}

@keyframes wave {
  0%, 100% { transform: translateY(0); color: #8c8c8c; }
  30% { transform: translateY(-8px); color: #03e0e3; }
  60% { transform: translateY(0); color: #8c8c8c; }
}
</style>
