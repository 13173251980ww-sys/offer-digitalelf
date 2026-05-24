<!--
  <RouterLink to="">	template 模板	用户点击固定链接
  router.push()	script 逻辑	代码判断后跳转
  这里只是点击固定跳转，用routerLink to即可
-->

<template>
  <div class="start-page">
    <!-- 工作室 Logo 开场 -->
    <div v-if="showLogo" class="logo-intro" :class="{ 'logo-intro--out': logoOut }">
      <div class="logo-intro__box">
        <img class="logo-intro__img" src="@/assets/pngs/logo.png" alt="Logo" />
        <span class="logo-intro__text">Digital Elf Studio</span>
      </div>
    </div>

    <!-- 正常开始页面 -->
    <template v-else>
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
    </template>
  </div>
</template>

<!--
  StartPage.vue —— 应用启动/欢迎页
  先展示 Studio Logo 开场动画（2s 驻留 + 0.6s 淡出），然后显示主背景视频 + 开始按钮
-->
<script setup>
import { ref, onMounted } from 'vue'
import ButtonStart from "@/views/start/components/ButtonStart.vue";
import startBgVideo from "@/assets/videos/animation_01.mp4";

const showLogo = ref(true)
const logoOut = ref(false)

onMounted(() => {
  // 驻留 2s 后开始淡出，再 0.6s 后切到主页面
  setTimeout(() => {
    logoOut.value = true
    setTimeout(() => {
      showLogo.value = false
    }, 600)
  }, 2000)
})
</script>

<style scoped>
.start-page {
  position: relative;
  width: 100%;
  height: 100%;
  overflow: hidden;
}

/* ---- Logo 开场 ---- */
.logo-intro {
  position: absolute;
  inset: 0;
  z-index: 10;
  display: flex;
  align-items: center;
  justify-content: center;
  background: #000000;
  animation: fadeIn 0.6s ease-out;
}

.logo-intro--out {
  animation: fadeOut 0.6s ease-in forwards;
}

.logo-intro__box {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 20px;
  animation: logoScale 0.6s ease-out;
}

.logo-intro__img {
  width: 120px;
  height: 120px;
  object-fit: contain;
}

.logo-intro__text {
  color: #595959;
  font-size: 16px;
  letter-spacing: 6px;
}

@keyframes fadeIn {
  from { opacity: 0; }
  to { opacity: 1; }
}

@keyframes fadeOut {
  from { opacity: 1; }
  to { opacity: 0; }
}

@keyframes logoScale {
  from { transform: scale(0.8); opacity: 0; }
  to { transform: scale(1); opacity: 1; }
}

/* ---- 主页面 ---- */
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
