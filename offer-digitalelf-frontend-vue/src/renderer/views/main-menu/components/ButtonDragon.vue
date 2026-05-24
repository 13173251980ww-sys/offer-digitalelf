<template>
  <main class="stage">
    <section
        class="navigator-dragon"
        :class="{ 'is-hover': currentState === 'Hover' }"
        data-node-id="76:311"
        :data-state="currentState"
        aria-label="面试导航龙形组件"
        @mouseenter="setState('Hover')"
        @mouseleave="setState('Default')"
    >
      <div class="navigator-dragon__base" data-node-id="76:184"></div>

      <!-- ellipse -->
      <div
          class="navigator-dragon__ellipse navigator-dragon__ellipse--default"
          data-node-id="76:185"
      >
        <img src="@/assets/svgs/button-dragon/ellipse-default.svg" alt="" />
      </div>

      <div
          class="navigator-dragon__ellipse navigator-dragon__ellipse--hover"
          data-node-id="76:314"
      >
        <img src="@/assets/svgs/button-dragon/ellipse-hover.svg" alt="" />
      </div>

      <!-- polygon -->
      <div
          class="navigator-dragon__polygon navigator-dragon__polygon--default"
          data-node-id="76:186"
      >
        <div class="navigator-dragon__polygon-rotator">
          <div class="navigator-dragon__polygon-inner">
            <img src="@/assets/svgs/button-dragon/polygon-default.svg" alt="" />
          </div>
        </div>
      </div>

      <div
          class="navigator-dragon__polygon navigator-dragon__polygon--hover"
          data-node-id="76:315"
      >
        <div class="navigator-dragon__polygon-rotator">
          <div class="navigator-dragon__polygon-inner">
            <img src="@/assets/svgs/button-dragon/polygon-hover.svg" alt="" />
          </div>
        </div>
      </div>

      <!-- dragon -->
      <div
          class="navigator-dragon__dragon navigator-dragon__dragon--default"
          data-node-id="144:238"
      >
        <img src="@/assets/svgs/button-dragon/dragon-default.svg" alt="" />
      </div>

      <div
          class="navigator-dragon__dragon navigator-dragon__dragon--hover"
          data-node-id="144:239"
      >
        <img src="@/assets/svgs/button-dragon/dragon-hover.svg" alt="" />
      </div>

      <p class="navigator-dragon__label" data-node-id="76:253">
        {{ label }}
      </p>
    </section>

  </main>
</template>

<!--
  ButtonDragon.vue —— 面试入口按钮（龙形 SVG 组件，旧版）
  hover 切换 Default/Hover 视觉状态

  Props:
    label: String —— 按钮标签文字，默认 "面试"
-->
<script setup>
import { ref } from 'vue'

defineProps({
  label: {
    type: String,
    default: '面试',
  },
})

const currentState = ref('Default')

function setState(state) {
  currentState.value = state
}
</script>

<style scoped>
.stage {
  display: inline-block;
  font-family: Inter, "Noto Sans SC", "Microsoft YaHei", Arial, sans-serif;
}


.navigator-dragon {
  --highlight-70: #02aeb0;
  --secondary-60: #737373;

  position: relative;
  width: 293.584px;
  height: 473.355px;
}

.navigator-dragon__base {
  position: absolute;
  inset: 85.85% 7.38% 0 23.14%;
  border: 3px solid var(--highlight-70);
  border-radius: 71px;
  background: #384346;
}

.navigator-dragon__dragon {
  position: absolute;
  inset: 0 0 16.86% 0;
}

.navigator-dragon__dragon img,
.navigator-dragon__ellipse img,
.navigator-dragon__polygon img {
  display: block;
  width: 100%;
  height: 100%;
  max-width: none;
}

.navigator-dragon__dragon--hover {
  opacity: 0;
}

.navigator-dragon__ellipse {
  position: absolute;
  left: 71.5%;
  top: 420.35px;
  width: 37px;
  height: 39px;
}

.navigator-dragon__ellipse--hover {
  left: 69.49%;
  top: 413.65px;
  width: 50px;
  height: 52px;
  opacity: 0;
}

.navigator-dragon__polygon {
  position: absolute;
  left: 73.89%;
  top: 90.7%;
  width: 22.99px;
  height: 21.01px;
  display: grid;
  place-items: center;
}

.navigator-dragon__polygon-rotator {
  position: absolute;
  left: 50%;
  top: 50%;
  width: 21.01px;
  height: 22.99px;
  transform: translate(-50%, -50%) rotate(90deg) scaleX(-1);
}

.navigator-dragon__polygon-inner {
  position: absolute;
  top: 0;
  right: 6.7%;
  bottom: 25%;
  left: 6.7%;
}

.navigator-dragon__polygon--hover {
  left: 72.21%;
  top: calc(50% + 202.97px);
  width: 33px;
  height: 30px;
  transform: translateY(-50%);
  opacity: 0;
}

.navigator-dragon__polygon--hover .navigator-dragon__polygon-rotator {
  width: 30px;
  height: 33px;
}

.navigator-dragon__label {
  position: absolute;
  left: 39.49%;
  top: 89.86%;
  margin: 0;
  color: var(--secondary-60);
  font-size: 24px;
  font-weight: 400;
  line-height: normal;
  white-space: nowrap;
}

.navigator-dragon__dragon,
.navigator-dragon__ellipse,
.navigator-dragon__polygon,
.navigator-dragon__label {
  transition:
      opacity 160ms ease,
      color 160ms ease,
      transform 160ms ease;
}

/* hover state */
.navigator-dragon.is-hover .navigator-dragon__dragon--default,
.navigator-dragon.is-hover .navigator-dragon__ellipse--default,
.navigator-dragon.is-hover .navigator-dragon__polygon--default {
  opacity: 0;
}

.navigator-dragon.is-hover .navigator-dragon__dragon--hover,
.navigator-dragon.is-hover .navigator-dragon__ellipse--hover,
.navigator-dragon.is-hover .navigator-dragon__polygon--hover {
  opacity: 1;
}

.navigator-dragon.is-hover .navigator-dragon__label {
  color: var(--highlight-70);
}

</style>