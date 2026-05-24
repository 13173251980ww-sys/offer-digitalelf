<template>
  <div class="main-menu-page">
    <Header/>
    <SettingsButton/>
    <div class="middle-container">
      <Slider/>
      <div class="right-body">
        <video
          v-if="showAnimation"
          class="animation_02"
          :src="animation_02"
          autoplay
          muted
          playsinline
          @ended="showAnimation = false"
        ></video>
        <router-link to="/interview">
          <div class="dragon-wrap">
            <ButtonDragon2/>
          </div>
        </router-link>
        <router-link to="/intelligent-planning">
          <div class="phoenix-wrap">
            <ButtonPhoenix2/>
          </div>
        </router-link>
      </div>
    </div>
    <Footer/>
  </div>
</template>

<!--
  MainMenuPage.vue —— 主菜单页
  左侧：面试存档 Slider 列表
  右侧：面试入口（龙形按钮）+ 智能规划入口（凤形按钮），开场动画播放后显示
-->
<script setup>
import {ref} from "vue";

import Header from "@/components/layout/Header.vue";
import Slider from "@/views/main-menu/components/Slider.vue"
import Footer from "@/components/layout/Footer.vue"
import SettingsButton from "@/components/layout/SettingsButton.vue"
import ButtonDragon2 from "@/views/main-menu/components/ButtonDragon2.vue";
import ButtonPhoenix2 from "@/views/main-menu/components/ButtonPhoenix2.vue";
import animation_02 from "@/assets/videos/animation_02.mp4"

const showAnimation = ref(true);
</script>

<style scoped>
.animation_02{
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
  object-fit: cover;
  z-index: 0;
}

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
  background-image: url("@/assets/pngs/main_menu_bg.png");
}

.dragon-wrap {
  position: absolute;
  left: 21px;
  top: 223px;
  z-index: 1;
}

.phoenix-wrap {
  position: absolute;
  left: 800px;
  top: 52px;
  z-index: 1;
}
</style>
