# 开源软件声明 / Open Source Acknowledgments

本项目使用了以下开源软件，感谢所有开源贡献者的努力。

This project uses the following open source software. We are grateful to all open source contributors.

---

## 前端 (Frontend) - offer-digitalelf-frontend-vue

| 依赖 / Dependency | 版本 / Version | 许可证 / License | 用途 / Usage |
|---|---|---|---|
| [Vue 3](https://github.com/vuejs/core) | 3.5.34 | MIT | 渐进式 UI 框架，组件系统核心 |
| [Vite](https://github.com/vitejs/vite) | 8.0.11 | MIT | 前端构建工具，开发服务器 |
| [Electron](https://github.com/electron/electron) | 41.5.0 | MIT | 跨平台桌面应用容器 |
| [Element Plus](https://github.com/element-plus/element-plus) | 2.14.0 | MIT | Vue 3 UI 组件库，提供按钮/表单/对话框等 |
| [ECharts](https://github.com/apache/echarts) | 6.0.0 | Apache 2.0 | 数据可视化图表库，知识图谱/成长趋势图 |
| [Pinia](https://github.com/vuejs/pinia) | 3.0.4 | MIT | Vue 3 状态管理库 |
| [Vue Router](https://github.com/vuejs/router) | 5.0.4 | MIT | Vue 前端路由（Hash 模式） |
| [Axios](https://github.com/axios/axios) | 1.15.2 | MIT | HTTP 客户端，API 请求封装 |
| [marked](https://github.com/markedjs/marked) | 18.0.4 | MIT | Markdown 解析器，面试报告/笔记渲染 |
| [Tailwind CSS](https://github.com/tailwindlabs/tailwindcss) | 4.2.1 | MIT | 原子化 CSS 框架，页面样式 |
| [electron-builder](https://github.com/electron-userland/electron-builder) | 26.0.12 | MIT | Electron 打包工具，生成 NSIS 安装包 |
| [concurrently](https://github.com/open-cli-tools/concurrently) | 9.2.1 | MIT | 并行运行多个开发命令 |
| [wait-on](https://github.com/jeffbski/wait-on) | 9.0.3 | MIT | 等待端口就绪后启动 Electron |
| [mongodb-memory-server](https://github.com/typegoose/mongodb-memory-server) | 11.1.0 | MIT | 内嵌 MongoDB 实例，桌面端离线数据库 |

---

## 数据后端 (Express Backend) - offer-digitalelf-backend-express

| 依赖 / Dependency | 版本 / Version | 许可证 / License | 用途 / Usage |
|---|---|---|---|
| [Express](https://github.com/expressjs/express) | 5.2.1 | MIT | Node.js Web 框架，RESTful API |
| [Mongoose](https://github.com/Automattic/mongoose) | 8.24.0 | MIT | MongoDB ODM，Schema 定义与数据校验 |
| [cors](https://github.com/expressjs/cors) | 2.8.6 | MIT | 跨域资源共享中间件 |
| [dotenv](https://github.com/motdotla/dotenv) | 17.4.2 | BSD-2-Clause | 环境变量加载 |
| [mongodb-memory-server](https://github.com/typegoose/mongodb-memory-server) | 11.1.0 | MIT | 内嵌 MongoDB，持久化存储 (WiredTiger) |
| [Jest](https://github.com/jestjs/jest) | 30.3.0 | MIT | JavaScript 测试框架 |
| [Supertest](https://github.com/ladjs/supertest) | 7.2.2 | MIT | HTTP 集成测试工具 |
| [nodemon](https://github.com/remy/nodemon) | 3.1.14 | MIT | 开发环境热重载 |

---

## AI 后端 (FastAPI Backend) - offer-digitalelf-backend-fast

| 依赖 / Dependency | 版本 / Version | 许可证 / License | 用途 / Usage |
|---|---|---|---|
| [FastAPI](https://github.com/fastapi/fastapi) | latest | MIT | 异步 Python Web 框架，REST + WebSocket |
| [LangGraph](https://github.com/langchain-ai/langgraph) | 0.2+ | MIT | 状态机驱动的 AI Agent 编排框架 |
| [LangChain](https://github.com/langchain-ai/langchain) | 0.3+ | MIT | LLM 应用开发框架，Agent 抽象 |
| [DashScope SDK](https://github.com/aliyun/alibabacloud-dashscope-sdk) | 1.25+ | Apache 2.0 | 阿里云灵积 AI 模型服务 SDK（LLM/VL/TTS/ASR） |
| [ChromaDB](https://github.com/chroma-core/chroma) | 1.5.9 | Apache 2.0 | 向量数据库，语义检索 |
| [PyAudio](https://people.csail.mit.edu/hubert/pyaudio/) | 0.2+ | MIT | 跨平台音频 I/O，麦克风采集 |
| [OpenCV](https://github.com/opencv/opencv) | (隐式依赖) | Apache 2.0 | 计算机视觉库，摄像头画面采集 |
| [python-dotenv](https://github.com/theskumar/python-dotenv) | 1.2.2 | BSD-3-Clause | 环境变量加载 |
| [PyYAML](https://github.com/yaml/pyyaml) | 6.0.3 | MIT | YAML 配置文件解析 |
| [pytest](https://github.com/pytest-dev/pytest) | 9.0.3 | MIT | Python 测试框架 |
| [uvicorn](https://github.com/encode/uvicorn) | (FastAPI 依赖) | BSD-3-Clause | ASGI 服务器 |

---

## 第三方 SDK 与专有软件

| 名称 / Name | 许可证 / License | 用途 / Usage |
|---|---|---|
| [Live2D Cubism SDK for Web](https://www.live2d.com/en/download/cubism-sdk/) | Live2D 专有许可 | 虚拟数字人渲染引擎，WebGL 实时渲染 2D 模型 |
| [Live2D Cubism Core](https://www.live2d.com/) | Live2D 专有许可 | Live2D 模型核心运行时库 |

> **Live2D 使用声明：** 本项目使用了 Live2D Cubism SDK for Web。Live2D 是 Live2D Inc. 的专有软件，其 SDK 可免费用于非商业/教育用途。本项目为山东省软件设计大赛参赛作品（教育/非商业用途）。Live2D 模型文件和 SDK 文件版权归 Live2D Inc. 所有。

---

## AI 模型服务

本项目通过阿里云 DashScope API 调用以下 AI 模型：

| 模型 / Model | 提供商 / Provider | 用途 / Usage |
|---|---|---|
| qwen3-vl-plus | 阿里云 / Alibaba Cloud | 简历 OCR 解析、面部表情分析 |
| qwen-plus | 阿里云 / Alibaba Cloud | 问题生成、答案评分、追问生成、简历优化、岗位搜索 |
| qwen-turbo | 阿里云 / Alibaba Cloud | 最终面试报告生成 |
| sambert-zhiqi-v1 | 阿里云 / Alibaba Cloud | 文本转语音（TTS） |
| qwen3-asr-flash-realtime | 阿里云 / Alibaba Cloud | 实时语音识别（ASR） |

---

## 完整许可证文本

各开源项目的完整许可证文本可在以下位置获取：

- [MIT License](https://opensource.org/licenses/MIT)
- [Apache License 2.0](https://www.apache.org/licenses/LICENSE-2.0)
- [BSD 2-Clause License](https://opensource.org/licenses/BSD-2-Clause)
- [BSD 3-Clause License](https://opensource.org/licenses/BSD-3-Clause)

---

## 声明

本项目（Offer DigitalElf）采用 MIT 许可证发布。项目中包含的第三方开源组件各自保留其原始许可证。上述所有商标和版权均为其各自所有者的财产。

This project (Offer DigitalElf) is released under the MIT License. All third-party open source components included in this project retain their original licenses. All trademarks and copyrights listed above are the property of their respective owners.
