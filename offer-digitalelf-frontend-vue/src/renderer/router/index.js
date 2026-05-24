/**
 * @file Vue Router 路由配置 —— 定义应用的页面路由、路由守卫和加载状态
 *
 * 关键依赖：
 *   Vue Router (MIT) —— Vue 官方路由管理器
 *
 * 采用 createWebHashHistory() 模式，因为 Electron 生产环境使用 loadFile() 本地文件加载，
 * hash 模式不需要服务器端配置支持，更适合桌面应用场景。
 */

import { createRouter, createWebHashHistory } from "vue-router";
import { isRouteLoading, shouldShowLoading } from "@/components/common/loadingState.js";

const StartPage = () => import("@/views/start/StartPage.vue");
const MainMenuPage = () => import("@/views/main-menu/MainMenuPage.vue");
const Interview = () => import("@/views/interview/Interview.vue");
const InterviewSummary = () => import("@/views/interview-summary/interview-summary.vue");
const IntelligentPlanning = () => import("@/views/intelligent-planning/intelligent-planning.vue");
const SettingsPage = () => import("@/views/settings/SettingsPage.vue");

const routes = [
  {
    path: "/",
    component: StartPage,
    meta: {
      name: "start",
    },
  },
  {
    path: "/main-menu",
    component: MainMenuPage,
    meta: {
      name: "main-menu",
    },
  },
  {
    path: "/interview",
    component: Interview,
    meta: {
      name: "interview",
    }
  },
  {
    path: "/interview-summary",
    component: InterviewSummary,
    meta: {
      name: "interview-summary",
    }
  },
  {
    path: "/intelligent-planning",
    component: IntelligentPlanning,
    meta: {
      name: "intelligent-planning",
    }
  },
  {
    path: "/settings",
    component: SettingsPage,
    meta: {
      name: "settings",
    }
  }
];

const router = createRouter({
  history: createWebHashHistory(),
  routes: routes,
});

router.beforeEach((to, from) => {
  if (shouldShowLoading(from.path, to.path)) {
    isRouteLoading.value = true
  }
})

router.afterEach(() => {
  isRouteLoading.value = false
})

export default router;
