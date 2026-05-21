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
    overflow-y: auto;
    background-image: url("@/assets/pngs/slider.png");
    background-size: cover;
    background-position: center;
  }
</style>
