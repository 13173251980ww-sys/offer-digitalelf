<template>
  <div class="slider">
    <router-link to="/interview-summary">
    <ButtonPrimary/>
    </router-link>
    <ButtonPrimary/>
    <ButtonPrimary/>
    <ButtonPrimary/>
  </div>
</template>

<script setup>
import ButtonPrimary from "@/views/main-menu/components/ButtonPrimary.vue";
</script>

<style scoped>
  .slider{
    position: absolute;
    top: 61px;
    left: 0;
    width: 227px;
    height: 762px;
    background-color: rgba(0, 0, 0, 0.3);
    display: flex;
    flex-direction: column;
    gap: 55px;
    padding-top: 55px;
    align-items: center;
    background-image: url("@/assets/pngs/slider.png");
    background-size: cover;
    background-position: center;
  }
</style>
