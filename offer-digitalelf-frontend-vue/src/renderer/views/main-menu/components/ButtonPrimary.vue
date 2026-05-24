<template>
  <button
      class="button-primary"
      :class="{ 'is-hover': isHover }"
      :data-state="isHover ? 'Hover' : 'Default'"
      type="button"
      @mouseenter="isHover = true"
      @mouseleave="isHover = false"
      @focus="isHover = true"
      @blur="isHover = false"
  >
    <span class="button-primary__base" aria-hidden="true">
      <img
          class="button-primary__asset"
          :src="isHover ? hoverBase : defaultBase"
          alt=""
      />
    </span>

    <span class="button-primary__label">
      {{ label }}
    </span>

    <span class="button-primary__pattern" aria-hidden="true">
      <img
          class="button-primary__asset"
          :src="isHover ? hoverPattern : defaultPattern"
          alt=""
      />
    </span>
  </button>
</template>

<!--
  ButtonPrimary.vue —— 左侧存档列表按钮
  hover 时切换背景/纹理图片，支持自定义 label 和图片资源

  Props:
    label: String     —— 按钮上显示的文字
    defaultBase: String, hoverBase: String       —— 背景图片（默认/悬浮）
    defaultPattern: String, hoverPattern: String  —— 纹理图片（默认/悬浮）
-->
<script setup>
import { ref } from 'vue'
import DefaultButton from '@/assets/svgs/button-primary/button.svg'
import DefaultButtonHover from '@/assets/svgs/button-primary/button-hover.svg'
import DefaultPattern from '@/assets/svgs/button-primary/pattern.svg'
import DefaultPatternHover from '@/assets/svgs/button-primary/pattern-hover.svg'

defineProps({
  label: {
    type: String,
    default: '面试存档',
  },

  defaultBase: {
    type: String,
    default: DefaultButton,
  },

  defaultPattern: {
    type: String,
    default: DefaultPattern,
  },

  hoverBase: {
    type: String,
    default: DefaultButtonHover,
  },

  hoverPattern: {
    type: String,
    default: DefaultPatternHover,
  },
})

const isHover = ref(false)
</script>

<style scoped>
* {
  box-sizing: border-box;
}

.button-primary {
  position: relative;
  display: block;
  width: 163px;
  height: 58px;
  padding: 0;
  overflow: visible;
  border: 0;
  background: transparent;
  cursor: pointer;
  font-family: Inter, "Noto Sans JP", "PingFang SC", "Microsoft YaHei", sans-serif;
}

.button-primary__base,
.button-primary__pattern,
.button-primary__label {
  position: absolute;
  pointer-events: none;
}

.button-primary__base {
  inset: -2.59% -3.22% -15.98% -3.16%;
}

.button-primary__pattern {
  inset: 6.9% 3.07% 4.31% 1.84%;
}

.button-primary__asset {
  display: block;
  width: 100%;
  height: 100%;
}

.button-primary__label {
  inset: 27.59% 53.99% 39.66% 16.56%;
  z-index: 1;
  white-space: nowrap;
  font-size: 16px;
  font-weight: 400;
  line-height: 1;
  letter-spacing: 0;
  color: transparent;
  background: linear-gradient(180deg, #154c53 0%, #10717d 100%);
  background-clip: text;
  -webkit-background-clip: text;
}

.button-primary.is-hover .button-primary__pattern {
  inset: 5.17% 2.45% 6.03% 2.45%;
}

.button-primary.is-hover .button-primary__label {
  inset: 29.31% 53.37% 37.93% 17.18%;
  background: linear-gradient(180deg, #027c7e 0%, #1cf9fc 100%);
  background-clip: text;
  -webkit-background-clip: text;
}
</style>