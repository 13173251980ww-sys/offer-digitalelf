<template>
  <div class="header">
    <Logo/>
  </div>
</template>

<!-- Header.vue —— 顶部导航栏，包含 Logo 组件 -->
<script setup>
import Logo from "@/components/layout/Logo.vue";
</script>

<style scoped>
  .header{
    position: absolute;
    top: 0;
    left: 0;
    width: 100%;
    height: 63px;
    background-color: #070707;
    border-bottom: 1px solid #565858;
    display: flex;
    align-items: center;
    padding-left: 36px;
    z-index: 100;
  }
</style>

