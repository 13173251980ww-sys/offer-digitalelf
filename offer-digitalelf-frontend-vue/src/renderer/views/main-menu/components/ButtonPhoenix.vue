<template>
  <main class="stage">
    <section
        class="navigator-bird"
        :class="{ 'is-hover': currentState === 'Hover' }"
        :data-state="currentState"
        data-node-id="76:383"
        aria-label="角色管理导航鸟形组件"
        @mouseenter="setState('Hover')"
        @mouseleave="setState('Default')"
    >
      <div class="navigator-bird__base" data-node-id="76:255"></div>

      <!-- ellipse -->
      <div
          class="navigator-bird__ellipse navigator-bird__ellipse--default"
          data-node-id="76:256"
      >
        <img :src="ellipseDefault" alt="" />
      </div>

      <div
          class="navigator-bird__ellipse navigator-bird__ellipse--hover"
          data-node-id="76:386"
      >
        <img :src="ellipseHover" alt="" />
      </div>

      <!-- polygon -->
      <div
          class="navigator-bird__polygon navigator-bird__polygon--default"
          data-node-id="76:257"
      >
        <div class="navigator-bird__polygon-rotator">
          <div class="navigator-bird__polygon-inner">
            <img :src="polygonDefault" alt="" />
          </div>
        </div>
      </div>

      <div
          class="navigator-bird__polygon navigator-bird__polygon--hover"
          data-node-id="76:387"
      >
        <div class="navigator-bird__polygon-rotator">
          <div class="navigator-bird__polygon-inner">
            <img :src="polygonHover" alt="" />
          </div>
        </div>
      </div>

      <!-- text -->
      <p class="navigator-bird__label" data-node-id="76:306">
        角色管理
      </p>

      <!-- bird -->
      <div
          class="navigator-bird__bird navigator-bird__bird--default"
          data-node-id="144:243"
      >
        <img :src="birdDefault" alt="" />
      </div>

      <div
          class="navigator-bird__bird navigator-bird__bird--hover"
          data-node-id="144:242"
      >
        <img :src="birdHover" alt="" />
      </div>
    </section>

  </main>
</template>

<!--
  ButtonPhoenix.vue —— 智能规划入口按钮（凤形 SVG 组件，旧版）
  hover 切换 Default/Hover 视觉状态
-->
<script setup>
import { ref } from 'vue'

import birdDefault from '@/assets/svgs/button-phoenix/phoenix-default.svg'
import birdHover from '@/assets/svgs/button-phoenix/phoenix-hover.svg'

import ellipseDefault from '@/assets/svgs/button-phoenix/ellipse-default.svg'
import ellipseHover from '@/assets/svgs/button-phoenix/ellipse-hover.svg'

import polygonDefault from '@/assets/svgs/button-phoenix/polygon-default.svg'
import polygonHover from '@/assets/svgs/button-phoenix/polygon-hover.svg'

const currentState = ref('Default')

const setState = (state) => {
  currentState.value = state
}
</script>

<style scoped>
.stage {
  display: inline-block;
  font-family: Inter, "Noto Sans SC", "Microsoft YaHei", Arial, sans-serif;
}


.navigator-bird {
  --highlight-70: #02aeb0;
  --secondary-60: #737373;

  position: relative;
  width: 264.494px;
  height: 456.839px;
}

.navigator-bird__base {
  position: absolute;
  inset: 92.59% 16.54% -7.26% 6.33%;
  border: 3px solid var(--highlight-70);
  border-radius: 71px;
  background: #384346;
}

.navigator-bird__bird {
  position: absolute;
  inset: 10.07% 5.01% 10.07% -5.01%;
}

.navigator-bird__bird img,
.navigator-bird__ellipse img,
.navigator-bird__polygon img {
  display: block;
  width: 100%;
  height: 100%;
  max-width: none;
}

.navigator-bird__bird--hover {
  inset: 10.07% 11.34% 10.07% -11.34%;
  opacity: 0;
}

.navigator-bird__ellipse {
  position: absolute;
  left: 61.16%;
  top: 436px;
  width: 37px;
  height: 39px;
}

.navigator-bird__ellipse--hover {
  left: 52.55%;
  top: 429.16px;
  width: 50px;
  height: 52px;
  opacity: 0;
}

.navigator-bird__polygon {
  position: absolute;
  left: 63.8%;
  top: 97.63%;
  width: 22.99px;
  height: 21.01px;
  display: grid;
  place-items: center;
}

.navigator-bird__polygon-rotator {
  position: absolute;
  left: 50%;
  top: 50%;
  width: 21.01px;
  height: 22.99px;
  transform: translate(-50%, -50%) rotate(90deg) scaleX(-1);
}

.navigator-bird__polygon-inner {
  position: absolute;
  top: 0;
  right: 6.7%;
  bottom: 25%;
  left: 6.7%;
}

.navigator-bird__polygon--hover {
  left: 55.58%;
  top: calc(50% + 228.74px);
  width: 33px;
  height: 30px;
  transform: translateY(-50%);
  opacity: 0;
}

.navigator-bird__polygon--hover .navigator-bird__polygon-rotator {
  width: 30px;
  height: 33px;
}

.navigator-bird__label {
  position: absolute;
  left: 18.05%;
  top: 96.75%;
  margin: 0;
  color: var(--secondary-60);
  font-size: 24px;
  font-weight: 400;
  line-height: normal;
  white-space: nowrap;
}

.navigator-bird__base,
.navigator-bird__bird,
.navigator-bird__ellipse,
.navigator-bird__polygon,
.navigator-bird__label {
  transition:
      opacity 160ms ease,
      color 160ms ease,
      inset 160ms ease,
      left 160ms ease,
      top 160ms ease,
      transform 160ms ease;
}

/* hover state */
.navigator-bird.is-hover .navigator-bird__base {
  inset: 92.59% 22.87% -7.26% 0;
}

.navigator-bird.is-hover .navigator-bird__bird--default,
.navigator-bird.is-hover .navigator-bird__ellipse--default,
.navigator-bird.is-hover .navigator-bird__polygon--default {
  opacity: 0;
}

.navigator-bird.is-hover .navigator-bird__bird--hover,
.navigator-bird.is-hover .navigator-bird__ellipse--hover,
.navigator-bird.is-hover .navigator-bird__polygon--hover {
  opacity: 1;
}

.navigator-bird.is-hover .navigator-bird__label {
  left: 11.72%;
  color: var(--highlight-70);
}

/* controls */
.controls {
  display: inline-flex;
  gap: 6px;
  padding: 4px;
  border: 1px solid rgba(2, 174, 176, 0.35);
  background: rgba(2, 174, 176, 0.08);
}

.controls button {
  min-width: 76px;
  height: 32px;
  border: 0;
  color: rgba(230, 255, 255, 0.78);
  background: transparent;
  font-size: 13px;
  cursor: pointer;
}

.controls button.is-active {
  color: #06191d;
  background: #02aeb0;
}
</style>