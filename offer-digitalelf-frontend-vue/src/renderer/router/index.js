/*
routes(路由)是指router(路由器)从一个接口收到数据，根据数据的目的地址将数据定向传送到另一个接口的行为和动作。
而路由器是执行行为和动作的硬件设备，主要用于连接网络，实现不同网络之间的通信和数据传递
 */

/* createWebHistory()
  理念：URL 是真实路径，服务器要配合前端路由。

  createWebHashHistory()
  理念：URL 的 # 后面是前端私有状态，服务器不用管。
  由于我们使用Electron
  Electron 里通常没有传统 Web 服务器，尤其生产环境 loadFile() 是本地文件加载，所以 hash 模式更省心。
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
