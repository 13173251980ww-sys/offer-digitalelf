/**
 * @file 测试种子数据脚本
 * @description 向 MongoDB 插入示例用户（前端工程师）的 3 次模拟面试数据，供 Express 接口和前端调试使用
 * @usage node tests/seed.js
 * @uses mongoose - MongoDB ODM 数据插入（MIT License）
 * @uses dotenv - 环境变量加载
 */
import mongoose from "mongoose";
import "dotenv/config";
import { connectDB } from "../src/db/connection.js";
import { Interview } from "../src/models/interview.model.js";

// ========== 示例用户 - 前端开发工程师 - 3次面试模拟数据 ==========

const mockData = [
  // ========== 第1次面试 (2026-05-10) - 刚起步，各项偏弱 ==========
  {
    session_id: "cs-tree-20260510-a1b2",
    candidate: {
      name: "张明",
      target_role: "前端开发工程师",
      years_experience: 2,
      skills: ["Vue.js", "React", "TypeScript", "JavaScript", "CSS", "Node.js"],
    },
    interview_records: [
      {
        question_no: 1,
        question: "请介绍一下你做过的项目",
        answer:
          "我主要做后台管理系统，用 Vue3 + Element Plus 搭建。项目里负责了权限管理和动态表单模块，图表部分用 ECharts 做的，状态管理用的 Pinia。",
        scores: {
          score_logic: 72,
          score_tech: 68,
          score_fluency: 75,
          score_coverage: 60,
          score_confidence: 65,
        },
        emotion_notes: "回答略显紧张，项目描述不够深入",
      },
      {
        question_no: 2,
        question: "CSS 盒模型和 BFC 解释一下",
        answer:
          "盒模型分为标准盒模型和 IE 盒模型，标准盒模型的宽高只包含 content，IE 盒模型包含 content + padding + border。BFC 是块级格式化上下文，可以解决 margin 重叠和浮动塌陷的问题。",
        scores: {
          score_logic: 75,
          score_tech: 70,
          score_fluency: 72,
          score_coverage: 65,
          score_confidence: 68,
        },
        emotion_notes: "基础知识掌握尚可，但表述不够完整",
      },
      {
        question_no: 3,
        question: "JavaScript 闭包是什么？有什么应用场景？",
        answer:
          "闭包是函数内部可以访问外部函数作用域的变量。应用场景比如防抖节流、模块化封装、柯里化。会在循环中产生经典问题，用 let 或 IIFE 解决。",
        scores: {
          score_logic: 70,
          score_tech: 65,
          score_fluency: 68,
          score_coverage: 62,
          score_confidence: 60,
        },
        emotion_notes: "回答较犹豫，缺少实际项目案例",
      },
      {
        question_no: 4,
        question: "Vue 组件通信方式有哪些？",
        answer:
          "父子组件用 props 和 emit，兄弟组件可以用 EventBus 或者提升状态到父组件，跨层级用 provide/inject。Vuex 或 Pinia 做全局状态管理。",
        scores: {
          score_logic: 68,
          score_tech: 62,
          score_fluency: 70,
          score_coverage: 58,
          score_confidence: 66,
        },
        emotion_notes: "遗漏了 v-model、$refs 等方式",
      },
      {
        question_no: 5,
        question: "Promise 和 async/await 的区别？如何处理错误？",
        answer:
          "Promise 用 .then .catch 链式调用，async/await 是语法糖，写起来更像同步代码。错误处理可以用 .catch 或者 try catch 包裹 await。",
        scores: {
          score_logic: 68,
          score_tech: 60,
          score_fluency: 72,
          score_coverage: 55,
          score_confidence: 62,
        },
        emotion_notes: "对 Promise.all、race 等进阶用法不熟悉",
      },
      {
        question_no: 6,
        question: "前端性能优化有哪些手段？",
        answer:
          "减少 HTTP 请求，压缩图片，使用懒加载，雪碧图。还有减少 DOM 操作，使用虚拟列表。代码层面可以做 tree shaking 和 code splitting。",
        scores: {
          score_logic: 65,
          score_tech: 58,
          score_fluency: 68,
          score_coverage: 55,
          score_confidence: 58,
        },
        emotion_notes: "知识碎片化，缺乏系统性的优化思路",
      },
    ],
    avg_scores: {
      score_logic_avg: 69.7,
      score_tech_avg: 63.8,
      score_fluency_avg: 70.8,
      score_coverage_avg: 59.2,
      score_confidence_avg: 63.2,
    },
    overall_avg: 65.3,
    summary:
      "候选人具备 Vue 生态的基本使用能力，对 CSS 盒模型、闭包等基础概念有一定了解。但知识面覆盖不够全面，性能优化、异步编程等进阶话题掌握较弱，回答缺乏深度和项目实战案例。建议系统学习前端进阶知识体系。",
    emotion_analysis: {
      overall_dominant_emotion: "紧张",
      emotion_distribution: { 紧张: 0.55, 专注: 0.3, 自信: 0.15 },
      avg_confidence: 0.45,
      avg_nervousness: 0.55,
      avg_engagement: 0.7,
      comment: "整体较紧张，多次停顿思考，眼神回避，信心不足",
    },
    created_at: new Date("2026-05-10T09:00:00+08:00"),
  },

  // ========== 第2次面试 (2026-05-15) - 针对性练习后有所进步 ==========
  {
    session_id: "cs-tree-20260515-c3d4",
    candidate: {
      name: "张明",
      target_role: "前端开发工程师",
      years_experience: 2,
      skills: ["Vue.js", "React", "TypeScript", "JavaScript", "CSS", "Node.js"],
    },
    interview_records: [
      {
        question_no: 1,
        question: "Vue3 和 Vue2 的主要区别？Composition API 有什么优势？",
        answer:
          "Vue3 使用 Proxy 实现响应式，解决了 Vue2 defineProperty 不能检测数组索引和对象新增属性的问题。Composition API 比 Options API 更好做逻辑复用，通过 setup 函数可以把相关逻辑组织在一起，而不是分散在 data、methods、computed 里。还支持 Tree Shaking，打包体积更小。",
        scores: {
          score_logic: 80,
          score_tech: 78,
          score_fluency: 75,
          score_coverage: 72,
          score_confidence: 74,
        },
        emotion_notes: "回答较流畅，对版本差异有较深理解",
      },
      {
        question_no: 2,
        question: "跨域是什么？有哪些解决方案？",
        answer:
          "浏览器的同源策略限制了不同源之间的请求。解决方案包括 CORS 服务端设置 Access-Control-Allow-Origin，JSONP 利用 script 标签不受同源限制，还有开发环境的 proxy 代理。Nginx 反向代理也能解决跨域。",
        scores: {
          score_logic: 78,
          score_tech: 72,
          score_fluency: 76,
          score_coverage: 70,
          score_confidence: 75,
        },
        emotion_notes: "回答较完整，但未提及 postMessage 和 WebSocket",
      },
      {
        question_no: 3,
        question: "React Hooks 用过哪些？useEffect 的依赖数组怎么理解？",
        answer:
          "常用的有 useState、useEffect、useRef、useMemo、useCallback。useEffect 的依赖数组如果传空数组表示只在 mount 时执行一次，传依赖项则在依赖变化时执行，不传则每次渲染都执行。需要注意闭包陷阱，依赖项要写完整。",
        scores: {
          score_logic: 76,
          score_tech: 74,
          score_fluency: 78,
          score_coverage: 68,
          score_confidence: 72,
        },
        emotion_notes: "对 useEffect 理解到位，但缺少自定义 Hook 实践",
      },
      {
        question_no: 4,
        question: "Webpack 和 Vite 的区别？为什么 Vite 更快？",
        answer:
          "Webpack 是打包工具，开发时要把所有模块打包再启动，项目大了会很慢。Vite 利用浏览器原生 ES Module，开发时按需编译，只编译当前访问的模块，冷启动很快。Vite 底层用 esbuild 做预构建，Go 写的比 JS 快很多。",
        scores: {
          score_logic: 82,
          score_tech: 76,
          score_fluency: 78,
          score_coverage: 72,
          score_confidence: 76,
        },
        emotion_notes: "对构建工具有实际使用经验，思路清晰",
      },
      {
        question_no: 5,
        question: "TypeScript 的泛型和类型推断能举例说明吗？",
        answer:
          "泛型就是可以在定义时不指定具体类型，使用时再传入。比如写一个通用的数组反转函数 function reverse<T>(arr: T[]): T[]。类型推断是 TS 会根据赋值自动推导类型，不需要处处写类型注解。但复杂场景还是建议显式标注。",
        scores: {
          score_logic: 74,
          score_tech: 70,
          score_fluency: 72,
          score_coverage: 66,
          score_confidence: 68,
        },
        emotion_notes: "TS 使用经验尚浅，对高级类型不够熟悉",
      },
      {
        question_no: 6,
        question: "浏览器缓存机制说一下",
        answer:
          "强缓存用 Expires 和 Cache-Control，Cache-Control 的 max-age 优先级更高。协商缓存用 ETag/If-None-Match 和 Last-Modified/If-Modified-Since，ETag 更精确。强缓存命中不发请求直接 200，协商缓存会发请求返回 304。",
        scores: {
          score_logic: 78,
          score_tech: 74,
          score_fluency: 76,
          score_coverage: 74,
          score_confidence: 72,
        },
        emotion_notes: "对缓存理解比较系统，能区分强缓存和协商缓存",
      },
    ],
    avg_scores: {
      score_logic_avg: 78.0,
      score_tech_avg: 74.0,
      score_fluency_avg: 75.8,
      score_coverage_avg: 70.3,
      score_confidence_avg: 72.8,
    },
    overall_avg: 74.2,
    summary:
      "经过针对性练习后有明显进步，对 Vue3 响应式原理、构建工具差异、浏览器缓存等核心知识掌握扎实。TypeScript 和 React Hooks 方面还需加强，建议多做自定义 Hook 封装练习和 TypeScript 高级类型实战。表达比上次更自信流畅。",
    emotion_analysis: {
      overall_dominant_emotion: "专注",
      emotion_distribution: { 专注: 0.5, 自信: 0.3, 紧张: 0.2 },
      avg_confidence: 0.6,
      avg_nervousness: 0.3,
      avg_engagement: 0.78,
      comment: "专注度提高，紧张感明显下降，在某些擅长话题上表现出自信",
    },
    created_at: new Date("2026-05-15T14:00:00+08:00"),
  },

  // ========== 第3次面试 (2026-05-20) - 系统复习后整体提升 ==========
  {
    session_id: "cs-tree-20260520-e5f6",
    candidate: {
      name: "张明",
      target_role: "前端开发工程师",
      years_experience: 2,
      skills: ["Vue.js", "React", "TypeScript", "JavaScript", "CSS", "Node.js"],
    },
    interview_records: [
      {
        question_no: 1,
        question: "虚拟 DOM 的原理是什么？为什么要用虚拟 DOM？",
        answer:
          "虚拟 DOM 是用 JS 对象来描述真实 DOM 结构的一层抽象。当数据变化时，先生成新的虚拟 DOM 树，然后通过 Diff 算法与旧的虚拟 DOM 树对比找出差异，最后只更新变化的部分到真实 DOM。好处是减少直接 DOM 操作的性能开销，同时也为跨平台提供了可能，React Native 就是基于虚拟 DOM 映射到原生组件。",
        scores: {
          score_logic: 88,
          score_tech: 85,
          score_fluency: 82,
          score_coverage: 80,
          score_confidence: 84,
        },
        emotion_notes: "理解透彻，能延伸到跨平台原理",
      },
      {
        question_no: 2,
        question: "前端状态管理方案有哪些？什么时候用 Pinia，什么时候用全局状态？",
        answer:
          "组件级状态用 ref/reactive 就够了。跨组件共享用 Pinia，适合中大型项目，它支持模块化、DevTools 调试、插件机制。简单的全局状态也可以用 provide/inject，但不适合频繁更新的场景。服务端状态像接口数据用 TanStack Query 或 Pinia Colada 更合适，它们自带缓存、重试、去重请求。关键是根据状态的性质选择，而不是所有状态都丢到 Store 里。",
        scores: {
          score_logic: 86,
          score_tech: 82,
          score_fluency: 84,
          score_coverage: 82,
          score_confidence: 80,
        },
        emotion_notes: "状态管理思路成熟，能区分不同场景的最佳实践",
      },
      {
        question_no: 3,
        question: "前端工程化你做过哪些实践？",
        answer:
          "项目里配置过 ESLint + Prettier 统一代码风格，Husky + lint-staged 做 pre-commit 检查。CI/CD 用 GitHub Actions，提交代码后自动跑单元测试、构建、部署。还做过组件库的 Storybook 文档，用 Changesets 管理版本发布。Monorepo 用 pnpm workspace，代码复用很方便。",
        scores: {
          score_logic: 84,
          score_tech: 80,
          score_fluency: 86,
          score_coverage: 78,
          score_confidence: 82,
        },
        emotion_notes: "有较完整工程化实践经验，表达流畅自信",
      },
      {
        question_no: 4,
        question: "设计模式在前端有哪些应用？举例说明",
        answer:
          "观察者模式就是 Vue 的响应式系统，数据变化自动通知依赖更新。发布订阅模式在 EventEmitter 中常见，组件通信可以用。单例模式用于全局状态 Store 或弹窗管理。策略模式在表单校验里很实用，不同规则作为不同策略，避免大量 if-else。装饰器模式在 TypeScript 中可以用类装饰器做权限判断。",
        scores: {
          score_logic: 85,
          score_tech: 78,
          score_fluency: 82,
          score_coverage: 76,
          score_confidence: 80,
        },
        emotion_notes: "能将设计模式与框架原理结合，理解到位",
      },
      {
        question_no: 5,
        question: "Node.js 中间件原理了解吗？写过哪些中间件？",
        answer:
          "中间件其实就是请求处理管道中的一个环节，每个中间件接收 req、res 和 next 函数，可以选择处理请求后调用 next 交给下一个中间件，也可以直接返回响应。Express 和 Koa 的中间件模型略有不同，Koa 用 async/await 是洋葱模型。我写过 JWT 鉴权中间件、请求日志中间件、跨域中间件。",
        scores: {
          score_logic: 82,
          score_tech: 76,
          score_fluency: 80,
          score_coverage: 74,
          score_confidence: 78,
        },
        emotion_notes: "Node.js 有实践经验，能区分 Express 和 Koa 差异",
      },
      {
        question_no: 6,
        question: "如何保证前端代码质量？你是怎么做的？",
        answer:
          "首先是 TypeScript 做类型检查，编译阶段就拦截大部分类型错误。然后是 ESLint 做代码规范检查，Prettier 统一格式。单元测试用 Vitest，组件测试用 Vue Test Utils 或者 Testing Library，E2E 用 Playwright 覆盖核心流程。Code Review 也很重要，我们团队用 PR 模板 + Checklist 来规范 Review 流程。还有性能监控接入 Sentry，线上报错能第一时间定位。",
        scores: {
          score_logic: 86,
          score_tech: 82,
          score_fluency: 85,
          score_coverage: 80,
          score_confidence: 85,
        },
        emotion_notes: "回答全面系统，展现出良好的工程素养",
      },
    ],
    avg_scores: {
      score_logic_avg: 85.2,
      score_tech_avg: 80.5,
      score_fluency_avg: 83.2,
      score_coverage_avg: 78.3,
      score_confidence_avg: 81.5,
    },
    overall_avg: 81.7,
    summary:
      "候选人经过系统复习后有显著提升，对虚拟 DOM、状态管理、前端工程化等核心领域有深入理解和实践经验。能够将设计模式与框架原理融会贯通，代码质量意识强。Node.js 中间件和服务端基础是加分项。整体表现已达到中级前端工程师水准，建议继续深化性能优化和架构设计方向。",
    emotion_analysis: {
      overall_dominant_emotion: "自信",
      emotion_distribution: { 自信: 0.55, 专注: 0.35, 紧张: 0.1 },
      avg_confidence: 0.78,
      avg_nervousness: 0.15,
      avg_engagement: 0.85,
      comment: "明显更加自信，表达流畅节奏好，与面试官有良好互动，紧张感显著降低",
    },
    created_at: new Date("2026-05-20T10:00:00+08:00"),
  },
];

/**
 * 执行种子数据插入流程：
 * 连接数据库 -> 清空旧数据 -> 插入模拟数据 -> 打印摘要 -> 断开连接
 */
async function seed() {
  await connectDB();
  console.log("[seed] connected");

  await Interview.deleteMany({});
  console.log("[seed] cleared existing data");

  await Interview.insertMany(mockData);
  console.log(`[seed] inserted ${mockData.length} mock interviews for 张明`);

  // 打印每次面试的日期、评分和情绪摘要
  mockData.forEach((d, i) => {
    console.log(`  第${i + 1}次: ${d.created_at.toISOString().slice(0, 10)} | 综合评分 ${d.overall_avg} | ${d.emotion_analysis.overall_dominant_emotion}`);
  });

  await mongoose.disconnect();
  console.log("[seed] done");
}

seed().catch((err) => {
  console.error("[seed] error:", err);
  process.exit(1);
});
