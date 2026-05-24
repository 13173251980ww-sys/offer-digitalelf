<template>
  <BackendLoading v-if="!backendsReady" :onReady="handleReady" />
  <div v-if="backendsReady" class="app-scalable">
    <RouterView />
    <LoadingOverlay v-if="isRouteLoading" />
  </div>
</template>

<!--
  App.vue —— 根组件
  负责后端服务启动加载页面的显示/隐藏控制，以及路由切换时的全局 Loading 效果
-->
<script setup>
import { ref } from "vue";
import { isRouteLoading } from "@/components/common/loadingState.js";
import LoadingOverlay from "@/components/common/LoadingOverlay.vue";
import BackendLoading from "@/components/common/BackendLoading.vue";

const backendsReady = ref(false);

function handleReady() {
  backendsReady.value = true;
}
</script>

<style scoped></style>
