<template>
  <div class="header">
    <Leave/>
  </div>
</template>

<script setup>
import Leave from "@/components/layout/Leave.vue";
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

