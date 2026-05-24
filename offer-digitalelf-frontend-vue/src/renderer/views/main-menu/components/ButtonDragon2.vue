<template>
  <section
      class="navigator-dragon2"
      :class="{ 'is-hover': isHover }"
      data-node-id="210:158"
      :data-state="isHover ? 'Hover' : 'Default'"
      aria-label="导航龙形组件2"
      @mouseenter="isHover = true"
      @mouseleave="isHover = false"
  >
    <img
        class="navigator-dragon2__img navigator-dragon2__img--default"
        src="@/assets/pngs/button-dragon2/dragon2-default.png"
        alt=""
        data-node-id="210:157"
    />

    <img
        class="navigator-dragon2__img navigator-dragon2__img--hover"
        src="@/assets/pngs/button-dragon2/dragon2-hover.png"
        alt=""
        data-node-id="210:162"
    />
  </section>
</template>

<!--
  ButtonDragon2.vue —— 面试入口按钮（龙形 PNG 组件，新版）
  hover 切换 Default/Hover 图片，路由至 /interview
-->
<script setup>
import { ref } from "vue";

const isHover = ref(false);
</script>

<style scoped>
* {
  box-sizing: border-box;
}

.navigator-dragon2 {
  position: relative;
  width: 460px;
  height: 460px;
  cursor: pointer;
}

.navigator-dragon2__img {
  position: absolute;
  inset: 0;
  display: block;
  width: 100%;
  height: 100%;
  object-fit: cover;
  pointer-events: none;
  transition: opacity 160ms ease;
}

.navigator-dragon2__img--hover {
  opacity: 0;
}

.navigator-dragon2.is-hover .navigator-dragon2__img--default {
  opacity: 0;
}

.navigator-dragon2.is-hover .navigator-dragon2__img--hover {
  opacity: 1;
}
</style>