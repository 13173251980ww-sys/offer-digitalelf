<!--
  <RouterLink to="">	template 模板	用户点击固定链接
  router.push()	script 逻辑	代码判断后跳转
  这里只是点击固定跳转，用routerLink to即可
-->

<template>
  <div class="start-page">
    <video
      class="start-page__bg"
      :src="startBgVideo"
      autoplay
      muted
      loop
      playsinline
    ></video>
    <router-link to="/main-menu">
      <div class="start-page__content">
        <div class="start-button-wrap">
          <ButtonStart />
        </div>
      </div>
    </router-link>
  </div>
</template>

<script setup>
import ButtonStart from "@/views/start/components/ButtonStart.vue";
import startBgVideo from "@/assets/videos/animation_01.mp4";
</script>

<style scoped>
.start-page {
  position: relative;
  width: 100%;
  height: 100%;
  overflow: hidden;
}

.start-page__bg {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.start-page__content {
  position: relative;
  z-index: 1;
  width: 100%;
  height: 100%;
  display: grid;
  place-items: center;
}

.start-button-wrap {
  position: absolute;
  z-index: 1;
  transform: translateY(190px);
}
</style>
