/**
 * @file Vue 渲染进程入口 —— 创建 Vue 应用实例，挂载路由、UI 组件库，处理小屏幕等比缩放
 *
 * 关键依赖：
 *   Vue 3 (MIT) —— 渐进式 JavaScript 框架
 *   Vue Router (MIT) —— Vue 官方路由
 *   Element Plus (MIT) —— Vue 3 UI 组件库
 */

import "./styles/index.css";
import { createApp } from "vue";
import App from "./App.vue";
import router from "@/router/index.js";
import ElementPlus from 'element-plus'

createApp(App).use(router).use(ElementPlus).mount("#app");

// ── 小屏幕整体等比缩放 + 居中 —— 设计基准 1440x900 ──
const DESIGN_W = 1440;
const DESIGN_H = 900;

function applyScale() {
  const el = document.querySelector(".app-scalable");
  if (!el) return;

  const scale = Math.min(window.innerWidth / DESIGN_W, window.innerHeight / DESIGN_H, 1);

  el.style.transform = `scale(${scale})`;
  el.style.left = `${(window.innerWidth - DESIGN_W * scale) / 2}px`;
  el.style.top = `${(window.innerHeight - DESIGN_H * scale) / 2}px`;
}

applyScale();
window.addEventListener("resize", applyScale);
