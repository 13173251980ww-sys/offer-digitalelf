//配置好路由后记得在main.js挂载路由

import "./styles/index.css";
import { createApp } from "vue";
import App from "./App.vue";
import router from "@/router/index.js";
import ElementPlus from 'element-plus'

createApp(App).use(router).use(ElementPlus).mount("#app");
