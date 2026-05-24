<template>
  <section
      class="navigator-bird2"
      :class="{ 'is-hover': isHover }"
      data-node-id="223:174"
      :data-state="isHover ? 'Hover' : 'Default'"
      aria-label="导航鸟形组件2"
      @mouseenter="isHover = true"
      @mouseleave="isHover = false"
  >
    <img
        class="navigator-bird2__img navigator-bird2__img--default"
        src="@/assets/pngs/button-phoenix2/bird2-default.png"
        alt=""
        data-node-id="223:173"
    />

    <img
        class="navigator-bird2__img navigator-bird2__img--hover"
        src="@/assets/pngs/button-phoenix2/bird2-hover.png"
        alt=""
        data-node-id="224:179"
    />
  </section>
</template>

<!--
  ButtonPhoenix2.vue —— 智能规划入口按钮（凤形 PNG 组件，新版）
  hover 切换 Default/Hover 图片，带缩放动画，路由至 /intelligent-planning
-->
<script setup>
import { ref } from "vue";

const isHover = ref(false);
</script>

<style scoped>
* {
  box-sizing: border-box;
}

.navigator-bird2 {
  position: relative;
  width: 374px;
  height: 374px;
  cursor: pointer;
  transition:
      width 160ms ease,
      height 160ms ease;
}

.navigator-bird2.is-hover {
  width: 470px;
  height: 470px;
}

.navigator-bird2__img {
  position: absolute;
  inset: 0;
  display: block;
  width: 100%;
  height: 100%;
  object-fit: cover;
  pointer-events: none;
  transition: opacity 160ms ease;
}

.navigator-bird2__img--hover {
  opacity: 0;
}

.navigator-bird2.is-hover .navigator-bird2__img--default {
  opacity: 0;
}

.navigator-bird2.is-hover .navigator-bird2__img--hover {
  opacity: 1;
}
</style>