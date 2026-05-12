<template>
  <div class="main-menu-page">
    <Header/>
    <div class="middle-container">
      <Slider/>
      <div class="right-body"></div>
    </div>
    <Footer/>
  </div>
</template>

<script setup>
import Header from "@/components/layout/Header.vue";
import Slider from "@/views/main-menu/components/Slider.vue"
import Footer from "@/components/layout/Footer.vue"
</script>

<style scoped>
.main-menu-page {
  position: relative;
  width: 100%;
  height: 100%;
  overflow: hidden;
}

.middle-container{
  display: flex;
}

.right-body{
  position: absolute;
  left:227px;
  top:63px;
  width: 1213px;
  height: 760px;
  background-image: url("@/assets/pngs/role_01.png");
}
</style>
