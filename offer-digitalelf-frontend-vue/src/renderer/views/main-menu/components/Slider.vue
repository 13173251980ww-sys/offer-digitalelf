<template>
  <div class="slider">
    <router-link
      v-for="item in archives"
      :key="item.id"
      :to="'/interview-summary?id=' + item.id"
    >
      <ButtonPrimary :label="item.name" />
    </router-link>
  </div>
</template>

<!--
  Slider.vue —— 面试存档侧边列表
  从后端获取存档列表，渲染为可点击的 ButtonPrimary 按钮，点击跳转至面试总结页
-->
<script setup>
import { ref, onMounted } from "vue";
import ButtonPrimary from "@/views/main-menu/components/ButtonPrimary.vue";
import { getArchives } from "@/services/api/archives.js";

const archives = ref([]);

onMounted(() => {
  getArchives((res) => {
    if (res.data && res.data.namelist) {
      archives.value = res.data.namelist;
    }
  });
});
</script>

<style scoped>
.slider{
  position: absolute;
  top: 61px;
  left: 0;
  width: 227px;
  height: 762px;
  background-color: rgba(0, 0, 0, 0.3);

  display: flex;
  flex-direction: column;
  gap: 55px;
  padding-top: 55px;
  align-items: center;

  overflow: auto;

  background-image: url("@/assets/pngs/slider.png");
  background-size: cover;
  background-position: center;

  /* 隐藏滚动条 */
  scrollbar-width: none;      /* Firefox */
  -ms-overflow-style: none;   /* IE/Edge */
}

.slider::-webkit-scrollbar{
  width: 0;
  height: 0;
  display: none;
}
</style>
