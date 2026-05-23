<!--
为了在页面中将路由对应的组件显示出来，需要在App.Vue中定义RouterView
-->

<template>
  <RouterView />
  <LoadingOverlay v-if="isRouteLoading" />
</template>

<script setup>
import { isRouteLoading } from "@/components/common/loadingState.js"
import LoadingOverlay from "@/components/common/LoadingOverlay.vue"
</script>

<style scoped></style>
