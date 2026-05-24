<template>
  <div class="logo" data-node-id="213:156" data-name="logo">
    <img class="logo__img" src="@/assets/pngs/logo.png" alt="Logo" />
  </div>
</template>

<!-- Logo.vue —— 应用 Logo 图片组件 -->
<script>
export default {
  name: 'Logo',
};
</script>

<style scoped>
.logo {
  position: relative;
  width: 98px;
  height: 98px;
}

.logo__img {
  display: block;
  width: 100%;
  height: 100%;
  object-fit: cover;
}
</style>