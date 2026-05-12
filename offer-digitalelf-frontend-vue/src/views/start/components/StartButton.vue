<template>
  <main class="stage">
    <div class="component-wrap" aria-label="Figma 节点 93:163 预览">
      <div
          class="figma-component"
          :class="{ 'is-timing': currentState === 'Timing' }"
          data-node-id="93:163"
          :data-state="currentState"
          @mouseenter="currentState = 'Timing'"
          @mouseleave="currentState = 'Default'"
      >
        <div class="figma-component__base" data-node-id="145:260">
          <img :src="vectorDefault" alt="" />
        </div>

        <div
            class="figma-component__timing"
            data-node-id="145:262"
            aria-hidden="true"
        >
          <img :src="vectorTiming" alt="" />
        </div>
      </div>
    </div>

  </main>
</template>

<script setup>
import { ref } from 'vue'

import vectorDefault from '../assets/start-button/vector-default.svg'
import vectorTiming from '../assets/start-button/vector-timing.svg'

const props = defineProps({
  initialState: {
    type: String,
    default: 'Default',
  },
})

const currentState = ref(props.initialState)

</script>

<style scoped>
* {
  box-sizing: border-box;
}

.stage {
  min-height: 100vh;
  display: grid;
  gap: 24px;
  justify-items: center;
  align-content: center;
  padding: 48px;
  background: #06191d;
  font-family: Arial, 'Microsoft YaHei', sans-serif;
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

.figma-component__base {
  position: absolute;
  inset: -0.28% -0.49% -0.29% -0.48%;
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
}

.figma-component img {
  display: block;
  width: 100%;
  height: 100%;
  max-width: none;
}

.figma-component.is-timing .figma-component__timing {
  opacity: 1;
  transform: scale(1);
}

</style>