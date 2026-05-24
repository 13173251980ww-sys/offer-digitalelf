//配置好路由后记得在main.js挂载路由

import "./styles/index.css";
import { createApp } from "vue";
import App from "./App.vue";
import router from "@/router/index.js";
import ElementPlus from 'element-plus'

createApp(App).use(router).use(ElementPlus).mount("#app");

// ── 小屏幕整体等比缩放 + 居中 ──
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
