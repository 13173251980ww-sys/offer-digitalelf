<template>
  <BackendLoading v-if="!backendsReady" :onReady="handleReady" />
  <div v-if="backendsReady" class="app-scalable">
    <RouterView />
    <LoadingOverlay v-if="isRouteLoading" />
  </div>
</template>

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
