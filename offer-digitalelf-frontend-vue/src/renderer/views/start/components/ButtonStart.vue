<template>
  <button
    class="stage"
    :disabled="disabled"
    @click="emit('click')"
  >
    <div class="component-wrap" aria-label="Figma 节点 93:163 预览">
      <div
        class="figma-component"
        :class="{ 'is-timing': currentState === 'Timing' || disabled }"
        data-node-id="93:163"
        :data-state="disabled ? 'Timing' : currentState"
      >
        <div
          class="figma-component__timing"
          data-node-id="145:262"
          aria-hidden="true"
        >
          <img :src="vectorTiming" alt="" />
        </div>

        <div class="figma-component__base" data-node-id="145:260">
          <img :src="vectorDefault" alt="" />
        </div>
      </div>
    </div>
  </button>
</template>

<!--
  ButtonStart.vue —— "开始"按钮组件
  循环切换 Default / Timing 两态（1.5s Default -> 0.5s Timing），模拟呼吸灯效果

  Props:
    disabled: Boolean —— 是否禁用按钮
  Emits:
    click —— 点击事件
-->
<script setup>
import { onMounted, onUnmounted, ref } from "vue";

import vectorDefault from "@/assets/svgs/button-start/vector-default.svg";
import vectorTiming from "@/assets/svgs/button-start/vector-timing.svg";

defineProps({
  disabled: {
    type: Boolean,
    default: false,
  },
});

const emit = defineEmits(["click"]);

const currentState = ref("Default");

let timer = null;

function runLoop() {
  currentState.value = "Default";

  timer = window.setTimeout(() => {
    currentState.value = "Timing";

    timer = window.setTimeout(() => {
      runLoop();
    }, 500);
  }, 1500);
}

onMounted(() => {
  runLoop();
});

onUnmounted(() => {
  if (timer) {
    window.clearTimeout(timer);
  }
});
</script>

<style scoped>
* {
  box-sizing: border-box;
}

.stage {
  display: grid;
  gap: 24px;
  justify-items: center;
  align-content: center;
  padding: 48px;
  font-family: Arial, "Microsoft YaHei", sans-serif;
  background: none;
  border: none;
  cursor: pointer;
  outline: none;
}

.stage:disabled {
  cursor: default;
  opacity: 0.7;
}

.component-wrap {
  width: 160px;
  height: 190px;
  display: grid;
  place-items: center;
}

.figma-component {
  position: relative;
  width: 82px;
  height: 107px;
}

.figma-component__timing {
  position: absolute;
  left: -18.4px;
  top: -21.3px;
  width: 117.021px;
  height: 145.99px;
  opacity: 0;
  transform: scale(0.985);
  transition:
    opacity 180ms ease,
    transform 180ms ease;
  pointer-events: none;
  z-index: 1;
}

.figma-component__base {
  position: absolute;
  inset: -0.28% -0.49% -0.29% -0.48%;
  z-index: 2;
}

.figma-component.is-timing .figma-component__timing {
  opacity: 1;
  transform: scale(1);
}

.figma-component img {
  display: block;
  width: 100%;
  height: 100%;
  max-width: none;
}
</style>
