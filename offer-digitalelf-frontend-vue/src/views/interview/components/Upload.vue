<template>
  <button
    class="rectangle"
    data-node-id="566:1037"
    data-name="Rectangle"
    :disabled="disabled"
    @click="emit('click')"
  >
    <img
        class="rectangle__img"
        src="@/assets/pngs/upload.png"
        alt=""
    />
  </button>
</template>

<script setup>
defineProps({
  disabled: {
    type: Boolean,
    default: false,
  },
});

const emit = defineEmits(["click"]);
</script>

<style scoped>
* {
  box-sizing: border-box;
}

.rectangle {
  position: relative;
  width: 150px;
  height: 150px;
  border-radius: 9999px;
  overflow: hidden;
  background: none;
  border: none;
  cursor: pointer;
  padding: 0;
}

.rectangle:disabled {
  cursor: default;
  opacity: 0.7;
}

.rectangle__img {
  display: block;
  width: 100%;
  height: 100%;
  object-fit: cover;
}
</style>