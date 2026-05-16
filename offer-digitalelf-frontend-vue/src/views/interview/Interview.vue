<template>
  <div class="interview-page">
    <Header/>
    <div class="live2d-container">
      <Live2DCanvas />
    </div>
  </div>

</template>

<script setup>
import Header from "@/components/layout/Header.vue";
import Live2DCanvas from "@/components/live2d/Live2DCanvas.vue";
</script>

<style scoped>
  .live2d-container{
    position: absolute;
    left: 50%;
    bottom: 0;
    transform: translateX(-50%);
    width: min(42vw, 420px);
    height: min(78vh, 680px);
    max-width: 100%;
    max-height: calc(100vh - 72px);
    overflow: hidden;
    z-index: 2;
  }

  .interview-page{
    position: relative;
    width: 100%;
    height: 100vh;
    overflow: hidden;
    background-image: url("@/assets/pngs/interview_bg.png");
    background-size: cover;
    background-position: center;
    background-repeat: no-repeat;
  }
</style>