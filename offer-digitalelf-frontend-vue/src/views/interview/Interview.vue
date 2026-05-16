<template>
  <div class="interview-page">
    <Header/>
  </div>

</template>

<script setup>
import Header from "@/components/layout/Header.vue";
</script>

<style scoped>
  .interview-page{
    position: relative;
    width: 100%;
    height: 100%;
    overflow: hidden;
    background-image: url("@/assets/pngs/interview_bg.png");
  }
</style>