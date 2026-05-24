<template>
  <Teleport to="body">
    <div class="backend-loading">
      <div class="splash-content">
        <div class="splash-header">
          <img :src="logoSrc" alt="Logo" class="splash-logo" />
          <h1 class="splash-title">Offer DigitalElf</h1>
          <p class="splash-subtitle">智能面试助手</p>
        </div>

        <div class="status-list">
          <div
            v-for="item in serviceItems"
            :key="item.key"
            class="status-item"
            :class="{ done: item.done, error: item.error }"
          >
            <div class="status-icon">
              <span v-if="item.loading" class="spinner"></span>
              <span v-else-if="item.done" class="checkmark">&#10003;</span>
              <span v-else-if="item.error" class="cross">&#10007;</span>
              <span v-else class="pending-dot"></span>
            </div>
            <span class="status-label">{{ item.label }}</span>
            <span class="status-msg">{{ item.message }}</span>
          </div>
        </div>

        <div class="progress-bar-wrap">
          <div class="progress-bar-fill" :style="{ width: progress + '%' }"></div>
        </div>

        <p v-if="errorMessage" class="error-message">{{ errorMessage }}</p>
      </div>
    </div>
  </Teleport>
</template>

<!--
  BackendLoading.vue —— 后端服务启动加载页面
  显示 MongoDB、Express、FastAPI 三个服务的启动进度，所有服务就绪后触发 onReady 回调

  Props:
    onReady: Function —— 所有服务就绪后的回调函数
-->
<script setup>
import { ref, computed, onMounted, onUnmounted } from "vue";
import logoSrc from "@/assets/pngs/logo.png";

const props = defineProps({
  onReady: { type: Function, default: null },
});

const progress = ref(0);
const errorMessage = ref("");

const statuses = ref({
  mongodb: { loading: false, done: false, error: false, message: "" },
  express: { loading: false, done: false, error: false, message: "" },
  fastapi: { loading: false, done: false, error: false, message: "" },
});

const serviceItems = computed(() => [
  {
    key: "mongodb",
    label: "数据库服务",
    ...statuses.value.mongodb,
  },
  {
    key: "express",
    label: "API 服务",
    ...statuses.value.express,
  },
  {
    key: "fastapi",
    label: "AI 分析服务",
    ...statuses.value.fastapi,
  },
]);

let cleanup = null;

onMounted(() => {
  if (window.electronAPI && window.electronAPI.onBackendStatus) {
    cleanup = window.electronAPI.onBackendStatus((data) => {
      progress.value = data.progress || 0;

      if (data.status === "complete") {
        statuses.value.mongodb.done = true;
        statuses.value.mongodb.loading = false;
        statuses.value.express.done = true;
        statuses.value.express.loading = false;
        statuses.value.fastapi.done = true;
        statuses.value.fastapi.loading = false;
        setTimeout(() => {
          if (props.onReady) props.onReady();
        }, 600);
        return;
      }

      if (data.status === "error") {
        errorMessage.value = data.message;
        return;
      }

      if (statuses.value[data.status]) {
        statuses.value[data.status].loading = true;
        statuses.value[data.status].message = data.message;
        if (data.message && data.message.includes("已就绪")) {
          statuses.value[data.status].done = true;
          statuses.value[data.status].loading = false;
        }
      }
    });
  } else {
    // Running in browser (dev without Electron), skip splash after delay
    setTimeout(() => {
      if (props.onReady) props.onReady();
    }, 800);
  }
});

onUnmounted(() => {
  if (cleanup) cleanup();
});
</script>

<style scoped>
.backend-loading {
  position: fixed;
  inset: 0;
  z-index: 10000;
  display: flex;
  align-items: center;
  justify-content: center;
  background: #0a0a0a;
}

.splash-content {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 40px;
  width: 420px;
}

.splash-header {
  text-align: center;
}

.splash-logo {
  width: 80px;
  height: 80px;
  margin-bottom: 16px;
  object-fit: contain;
}

.splash-title {
  margin: 0;
  font-size: 28px;
  font-weight: 700;
  color: #ffffff;
  letter-spacing: 2px;
}

.splash-subtitle {
  margin: 8px 0 0;
  font-size: 14px;
  color: #8c8c8c;
  letter-spacing: 4px;
}

.status-list {
  display: flex;
  flex-direction: column;
  gap: 16px;
  width: 100%;
}

.status-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 14px 20px;
  border-radius: 12px;
  background: rgba(255, 255, 255, 0.04);
  border: 1px solid rgba(255, 255, 255, 0.08);
  transition: all 0.4s ease;
}

.status-item.done {
  border-color: rgba(3, 224, 227, 0.25);
  background: rgba(3, 224, 227, 0.06);
}

.status-item.error {
  border-color: rgba(255, 77, 79, 0.3);
  background: rgba(255, 77, 79, 0.06);
}

.status-icon {
  width: 20px;
  height: 20px;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.spinner {
  width: 18px;
  height: 18px;
  border: 2px solid rgba(26, 95, 255, 0.2);
  border-top-color: #1a5fff;
  border-radius: 50%;
  animation: spin 0.8s linear infinite;
}

.checkmark {
  color: #03e0e3;
  font-size: 16px;
  font-weight: 700;
}

.cross {
  color: #ff4d4f;
  font-size: 16px;
  font-weight: 700;
}

.pending-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: rgba(255, 255, 255, 0.15);
}

.status-label {
  color: #bfbfbf;
  font-size: 15px;
  min-width: 90px;
}

.status-msg {
  color: #737373;
  font-size: 13px;
}

.status-item.done .status-label {
  color: #03e0e3;
}

.status-item.done .status-msg {
  color: #027c7e;
}

.progress-bar-wrap {
  width: 100%;
  height: 3px;
  background: rgba(255, 255, 255, 0.08);
  border-radius: 2px;
  overflow: hidden;
}

.progress-bar-fill {
  height: 100%;
  background: linear-gradient(90deg, #1a5fff, #03e0e3);
  border-radius: 2px;
  transition: width 0.5s ease;
}

.error-message {
  color: #ff4d4f;
  font-size: 14px;
  text-align: center;
  margin: 0;
}

@keyframes spin {
  to {
    transform: rotate(360deg);
  }
}
</style>
