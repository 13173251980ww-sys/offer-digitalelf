# Offer DigitalElf —— AI 模拟面试系统

> 山东省软件设计大赛参赛作品

**Offer DigitalElf** 是一个基于 AI 的全流程模拟面试桌面应用，融合 **大语言模型、实时语音识别/合成、面部表情分析、Live2D 虚拟数字人** 等技术，为求职者提供从简历解析、AI 面试、能力评估到岗位推荐的完整闭环体验。

---

## 项目架构

```
┌──────────────────────────────────────────────────────────────┐
│               Electron Desktop App (1440×900)                 │
│  ┌────────────────────────────────────────────────────────┐  │
│  │              Vue 3 Frontend (Vite)                      │  │
│  │  StartPage → MainMenu → Interview / Summary / Planning │  │
│  │  ┌──────────┐  ┌──────────────┐  ┌──────────────────┐ │  │
│  │  │ Live2D   │  │  ECharts     │  │  Obsidian Vault  │ │  │
│  │  │ Avatar   │  │  Dashboard   │  │  Knowledge Graph │ │  │
│  │  └──────────┘  └──────────────┘  └──────────────────┘ │  │
│  └────────────────────────────────────────────────────────┘  │
│                          │  HTTP / WebSocket                  │
│  ┌───────────────────────┼────────────────────────────────┐  │
│  │          Electron Main Process                          │  │
│  │  • 内嵌 MongoDB (mongodb-memory-server, wiredTiger)      │  │
│  │  • 启动 Express 后端 (child_process.fork)               │  │
│  │  • ConfigStore (IPC 配置管理)                            │  │
│  └───────────────────────┼────────────────────────────────┘  │
└──────────────────────────┼───────────────────────────────────┘
                           │
          ┌────────────────┴────────────────┐
          ▼                                  ▼
┌──────────────────────┐       ┌──────────────────────────┐
│  Express Backend     │       │  FastAPI Backend          │
│  (Node.js :3001)     │◄──────│  (Python :5000)           │
│                      │       │                           │
│  • 档案管理 CRUD     │       │  • LangGraph 面试状态机   │
│  • 面试报告持久化    │       │  • 简历解析/优化/岗位搜索 │
│  • 候选人进度追踪    │       │  • TTS 语音合成 + 口型同步│
│  • Mongoose ODM      │       │  • ASR 实时语音识别       │
│                      │       │  • 摄像头面部表情分析     │
└──────────────────────┘       └──────────────────────────┘
                                           │
                                    ┌──────┴──────┐
                                    ▼              ▼
                              Alibaba Cloud    OpenCV
                              DashScope Qwen   摄像头
                              (LLM/VL/TTS/ASR)
```

---

## 技术亮点

### 1. LangGraph 状态机驱动的面试流水线

面试流程不是简单的线性脚本，而是基于 **LangGraph StateGraph** 构建的状态机，支持条件分支、循环回退和人工中断介入。

```
START → 简历解析 → 情绪分析启动 → 问题生成 → 提问
                ↙                          ↓
          追问生成 ←── 评分分析 ←── 等待回答 (Interrupt)
           (最多3次)       ↓                ↑
                ↘    无需追问 → 下一题 ────┘
                            (循环至题库耗尽)
                                ↓
                          最终报告 → 情绪停止 → END
```

**关键设计：**

- **Interrupt 机制**：每个问题回答阶段，图在 `answer_wait` 节点暂停，等待真实用户输入（前端文本 或 服务端麦克风 ASR），通过 `Command(resume=answer)` 恢复执行。这是 LangGraph 人机协作模式的核心应用。
- **并行取答案**：服务端 ASR 和前端 WebSocket 输入以 `asyncio.wait(first_completed)` 竞速，任一通道先返回即采纳，避免单通道阻塞。
- **程序化分数覆写**：最终报告中 AI 生成的各项平均分会被真实数学计算值覆盖，防止 LLM 的数值幻觉。
- **追问保护**：追问最多 3 次，且禁止追问的再次追问（防止无限循环）。

### 2. 实时多模态交互管道

面试过程中同时运行 **4 条实时管道**，在同一个 WebSocket 连接上并发协作：

| 管道 | 方向 | 协议/技术 | 说明 |
|------|------|-----------|------|
| **问题下发** | 服务端→客户端 | WebSocket JSON | 题目文本 + 编号 |
| **语音合成 + 口型同步** | 服务端→客户端 | TTS + WebSocket | 文字→WAV→100ms 帧能量→Live2D 嘴部参数 |
| **语音识别** | 服务端←麦克风 | DashScope ASR WebSocket | 16kHz PCM 实时流式识别，800ms VAD 静音检测 |
| **表情分析** | 摄像头→分析→客户端 | OpenCV + VL 模型 → WebSocket | 每 3s 抓取一帧，Qwen3-VL 分析，推送情绪时间线 |

Live2D 口型同步链路：

```
TTS 生成 WAV → compute_volume_frames() 按 100ms 分片计算 RMS 能量
→ 归一化到 [0, 1] → WebSocket "speaking" 消息
→ LipSyncBridge.speak(frames) → Live2D Cubism Parameter Blend
→ 角色嘴部开合与语音节奏同步
```

### 3. 双后端分离架构

| | Express (Node.js) | FastAPI (Python) |
|---|---|---|
| **定位** | 数据持久层 | AI 计算层 |
| **端口** | 3001 | 5000 |
| **核心功能** | 档案 CRUD、进度追踪 | 面试编排、AI Agent 调用 |
| **数据库** | MongoDB (内嵌式) | 无状态，通过 Express API 持久化 |
| **部署** | Electron 内嵌启动 | 独立 Python 进程 |

**设计意图**：将 AI 重计算（Python 生态的 LangChain/LangGraph/DashScope SDK）与数据 CRUD（Node.js + Mongoose）解耦，各司其职。Express 端采用 **Repository → Service → Controller** 三层架构，职责清晰。

### 4. Electron 桌面端一体化打包

```json
// electron-builder 配置
{
  "appId": "com.offer-digitalelf.app",
  "productName": "Offer DigitalElf",
  "extraResources": [
    { "from": "offer-digitalelf-backend-express/", "to": "./" }
  ],
  "win": { "target": "nsis" }
}
```

**启动流程：**

1. Electron 主进程启动内嵌 MongoDB（`mongodb-memory-server`，持久化到 `userData`，wiredTiger 引擎）
2. `child_process.fork()` 启动 Express 后端
3. 创建 BrowserWindow 加载 Vue 前端
4. 用户手动启动 FastAPI 后端（Python 进程）

设计考量：Express 和 MongoDB 随应用自动启动，降低用户使用门槛。FastAPI 需要用户自行启动，因为它依赖 Python 环境、摄像头、麦克风等硬件资源，且 AI API 密钥需用户自行配置。

### 5. AI Agent 的统一抽象与 JSON Schema 约束

所有 AI 调用基于一个统一的 `Agent` 基类，通过 **组合而非继承** 注入不同能力：

```python
# 8 个 Agent，同一个模式
class ResumeParseAgent(Agent):
    def __init__(self):
        super().__init__(*create_agent(
            model=get_config('aliyun.resume_parse_model'),
            prompt_name='resume_parse',
            format_name='resume_parse'
        ))
```

每个 Agent = **模型配置** + **System Prompt (Markdown)** + **JSON Schema 响应格式**，三要素均可独立热替换。

8 个 Prompt 模板、8 个 JSON Schema 定义，分离在 `prompts/` 和 `formats/` 目录中，业务人员可直接修改 Markdown 和 Schema 来调整 AI 行为，无需改代码。

### 6. 简历→岗位搜索的端到端管道

简历优化和岗位搜索两条独立流水线，共享简历解析阶段：

```
上传简历图片 (jpg/png/webp)
    │
    ▼
ResumeParseAgent (Qwen3-VL-Plus)
提取结构化信息（姓名/技能/工作经历/项目/教育）
    │
    ├──→ ResumeOptimizeAgent (Qwen-Plus)
    │    结构化优化建议 + 技能缺口分析 + 综合评分
    │
    └──→ JobSearchAgent (Qwen-Plus, enable_search=True)
         构造搜索查询 → 检索 BOSS直聘/牛客网/猎聘/拉勾
         → 按 match_score 排序返回
```

### 7. 候选人能力成长追踪

Express 后端的 Progress 模块实现了横跨多次面试的**成长趋势分析**：

- **五维评分追踪**：技术能力、逻辑思维、知识覆盖、语言表达、自信程度
- **趋势判定**：变化幅度 > +2 = 上升（up），< -2 = 下降（down），区间内 = 稳定（stable）
- **最弱维度识别**：自动定位平均分最低的维度并生成个性化改进建议
- **自然语言总结**：基于趋势数据自动生成面试成长报告

### 8. Obsidian 知识图谱集成

自定义 Vite 插件在**构建时**解析本地 Obsidian Vault：

```
Obsidian Vault (.md 文件)
    │
    ▼
vite-plugin-obsidian (构建时)
    ├── 解析 Markdown + Wikilinks ([[...]])
    ├── 构建笔记图 (nodes + edges)
    ├── 图片 → base64 Data URL
    └── 导出为 virtual:obsidian-vault 虚拟模块
    │
    ▼
Intelligent Planning 页面
    ├── NoteList（笔记目录）
    ├── NoteViewer（MarkdownRenderer 渲染）
    └── KnowledgeGraph（ECharts 力导向图）
```

---

## 项目结构

```
offer-digitalelf/
├── README.md
│
├── offer-digitalelf-backend-express/    # Node.js 数据后端
│   ├── src/
│   │   ├── app.js                       # Express 应用入口
│   │   ├── server.js                    # 生产环境启动
│   │   ├── dev-server.js               # 开发环境（内嵌 MongoDB + 种子数据）
│   │   ├── db/connection.js            # MongoDB 连接管理
│   │   ├── models/interview.model.js   # Mongoose Schema
│   │   ├── routes/index.js             # 路由聚合
│   │   ├── middlewares/                # 响应包裹、错误处理
│   │   └── modules/
│   │       ├── archives/               # 档案列表
│   │       ├── summaries/              # 面试详情 CRUD
│   │       └── progress/               # 候选人成长追踪
│   ├── tests/                          # Jest 集成测试 + 种子数据
│   └── docs/api-spec-openapi.json     # Apifox 接口文档
│
├── offer-digitalelf-backend-fast/       # Python AI 后端
│   ├── main.py                         # 入口
│   ├── config.yaml                     # 模型配置
│   ├── requirements.txt
│   ├── src/
│   │   ├── app.py                      # FastAPI 应用 + 端点定义
│   │   ├── agents/                     # 8 个 AI Agent
│   │   │   ├── agent.py               #   基类 + 工厂函数
│   │   │   ├── resume_parse_agent.py  #   简历解析 (VL)
│   │   │   ├── emotion_analyze_agent.py # 表情识别 (VL)
│   │   │   ├── question_generate_agent.py
│   │   │   ├── score_analyze_agent.py
│   │   │   ├── follow_up_agent.py
│   │   │   ├── final_report_agent.py
│   │   │   ├── resume_optimize_agent.py
│   │   │   └── job_search_agent.py
│   │   ├── graph/graph.py             # LangGraph 状态机（核心编排）
│   │   ├── formats/                    # JSON Schema 定义（8个）
│   │   ├── prompts/                    # System Prompt 模板（8个）
│   │   ├── services/session_manager.py # 面试会话管理
│   │   └── utils/
│   │       ├── config.py              #   配置/提示词/格式加载
│   │       ├── emotion_analyzer.py    #   摄像头+VL情绪分析
│   │       ├── speech_input.py        #   DashScope 实时 ASR
│   │       ├── tts.py                 #   TTS + 口型同步
│   │       └── mongodb.py            #   报告持久化
│   ├── tests/
│   └── docs/api-spec-openapi.json     # Apifox 接口文档
│
└── offer-digitalelf-frontend-vue/       # Vue 3 + Electron 前端
    ├── src/
    │   ├── main/                       # Electron 主进程
    │   │   ├── index.cjs              #   BrowserWindow + 生命周期
    │   │   ├── launch.cjs             #   开发环境启动器
    │   │   ├── preload.cjs            #   上下文桥接
    │   │   └── config-store.cjs       #   IPC 配置持久化
    │   └── renderer/                   # Vue 渲染进程
    │       ├── main.js                 #   Vue 应用入口
    │       ├── App.vue                 #   根组件
    │       ├── router/index.js         #   路由（6 个页面）
    │       ├── views/
    │       │   ├── start/              #   启动页
    │       │   ├── main-menu/          #   主菜单导航
    │       │   ├── interview/          #   AI 面试（Live2D 交互）
    │       │   ├── interview-summary/  #   面试报告
    │       │   ├── intelligent-planning/ # 智能规划（4 Tab）
    │       │   └── settings/           #   设置
    │       ├── components/
    │       │   ├── layout/             #   页头/页脚/Logo
    │       │   ├── common/             #   加载/消息组件
    │       │   └── live2d/             #   Live2D WebGL 画布
    │       ├── services/
    │       │   ├── http/http.js        #   Axios 封装
    │       │   ├── websocket/websocket.js #  WebSocket 客户端
    │       │   └── api/                #   5 个 API 模块
    │       ├── live2d/
    │       │   ├── sdk/framework/      #   Cubism SDK (~60 个 TS 文件)
    │       │   └── runtime/            #   自定义运行时 + LipSyncBridge
    │       ├── plugins/
    │       │   └── vite-plugin-obsidian.js # Obsidian Vault 构建插件
    │       ├── styles/                 # 设计系统 CSS 变量
    │       └── assets/                 # 字体/图片/SVG/视频/Live2D 模型
    ├── vite.config.js
    └── package.json
```

---

## 技术栈

### 前端

| 技术 | 版本 | 用途 |
|------|------|------|
| Vue 3 | 3.5 | 渐进式 UI 框架 |
| Vite | 8.0 | 构建工具 |
| Electron | 41.5 | 桌面端容器 |
| Vue Router | 5.0 | 前端路由 (hash 模式) |
| Pinia | 3.0 | 状态管理 |
| Element Plus | 2.14 | UI 组件库 |
| ECharts | 6.0 | 数据可视化 |
| Tailwind CSS | 4.2 | 原子化 CSS |
| Axios | 1.15 | HTTP 客户端 |
| marked | 18.0 | Markdown 渲染 |
| Live2D Cubism SDK | - | 虚拟数字人渲染 (WebGL) |

### 数据后端 (Express)

| 技术 | 版本 | 用途 |
|------|------|------|
| Express | 5.2 | HTTP 框架 |
| Mongoose | 8.24 | MongoDB ODM |
| mongodb-memory-server | 11.1 | 内嵌 MongoDB |
| Jest | 30.3 | 测试框架 |
| Supertest | 7.2 | HTTP 集成测试 |

### AI 后端 (FastAPI)

| 技术 | 版本 | 用途 |
|------|------|------|
| FastAPI | latest | 异步 Web 框架 + WebSocket |
| LangGraph | 0.2+ | 状态机编排 |
| LangChain | 0.3+ | LLM 调用抽象 |
| DashScope | 1.25+ | 阿里云 AI 模型 SDK |
| ChromaDB | 1.5 | 向量数据库 |
| PyAudio | 0.2+ | 麦克风音频采集 |
| OpenCV | (隐式依赖) | 摄像头画面采集 |
| winsound | (Windows) | 本地音频播放 |

### AI 模型

| 模型 | 用途 |
|------|------|
| `qwen3-vl-plus` | 简历 OCR 解析、面部表情分析 |
| `qwen-plus` | 问题生成、答案评分、追问生成、简历优化、岗位搜索 |
| `qwen-turbo` | 最终报告生成 |
| `sambert-zhiqi-v1` | 文本转语音 (TTS) |
| `qwen3-asr-flash-realtime` | 实时语音识别 (ASR) |

---

## 快速开始

### 环境要求

- **Node.js** ≥ 24.15.0
- **Python** ≥ 3.10
- **Windows** (Electron 桌面端 + winsound TTS 播放)
- **摄像头 + 麦克风** (FastAPI 后端)
- **阿里云 DashScope API Key** ([申请地址](https://dashscope.aliyun.com/))

### 1. 启动 Express 数据后端

```bash
cd offer-digitalelf-backend-express
npm install
npm run dev        # 开发模式（内嵌 MongoDB + 种子数据），端口 3001
```

### 2. 启动 FastAPI AI 后端

```bash
cd offer-digitalelf-backend-fast
pip install -r requirements.txt

# 配置 API Key
cp .env.example .env
# 编辑 .env，填入 DASHSCOPE_API_KEY=你的Key

# 启动
python main.py      # 端口 5000
```

### 3. 启动 Vue + Electron 前端

```bash
cd offer-digitalelf-frontend-vue
npm install

# 纯 Web 开发（不启动 Electron）
npm run dev          # 端口 5173，自动代理到 3001 和 5000

# Electron 桌面端开发
npm run electron:dev:all   # 同时启动 Vite + Electron
```

### 4. 使用流程

1. 打开应用 → 进入启动页
2. 上传简历图片 → 点击「开始面试」
3. AI 解析简历 → 生成个性化面试题 → Live2D 虚拟面试官提问
4. 通过**麦克风语音**或**键盘输入**回答问题
5. 实时查看**评分反馈**和**表情分析**
6. 面试结束 → 查看**综合报告**与**成长趋势**
7. 在主菜单使用**简历优化**和**岗位搜索**功能

---

## API 文档

两个后端均提供 OpenAPI 3.0 格式的接口文档，可直接导入 **Apifox** 进行调试：

- [Express 后端 API 文档](offer-digitalelf-backend-express/docs/api-spec-openapi.json) — 4 个端点
- [FastAPI 后端 API 文档](offer-digitalelf-backend-fast/docs/api-spec-openapi.json) — 5 个端点（含 WebSocket）

FastAPI 后端也提供自带的 Swagger UI：启动后访问 `http://localhost:5000/docs`

---

---

## 打包版安装说明

### 环境要求

| 项目 | 最低要求 |
|------|----------|
| 操作系统 | Windows 10 或更高 |
| 内存 | 8 GB（推荐 16 GB） |
| 磁盘空间 | 1.5 GB |
| 摄像头 | 用于面试过程中的实时表情分析（可选） |
| 麦克风 | 用于语音回答问题（可选） |
| 网络 | 需联网访问阿里云 DashScope AI 服务 |

额外依赖：应用**自带所有运行环境**（Node.js、MongoDB、Python），无需用户手动安装。

### 安装步骤

1. **获取安装包**

   找到 `offer-digitalelf-frontend-vue/dist-electron/` 目录下的 `Offer DigitalElf Setup x.x.x.exe`，复制到目标电脑。

2. **运行安装程序**

   双击安装包，选择安装目录，点击安装。安装完成后会自动在**桌面**和**开始菜单**创建快捷方式。

3. **启动应用**

   双击桌面图标启动。启动时会显示 loading 界面，依次自动拉起：
   - MongoDB 数据库服务（内嵌，首次启动约 10-30 秒）
   - Express API 服务
   - FastAPI AI 分析服务

   全部就绪后自动进入应用首页。

### 首次使用配置

进入应用后，点击右上角**齿轮图标**进入设置页面：

1. **填入 API Key**

   在 [阿里云 DashScope 控制台](https://dashscope.aliyuncs.com/) 获取 API Key，粘贴到 `DashScope API Key` 输入框。

2. **（可选）配置 Obsidian 笔记库路径**

   将本地 Obsidian Vault 的文件夹路径填入 `Obsidian Vault 路径`，用于「智能规划」页面的知识图谱功能。

3. **保存设置**

   点击保存，应用会自动重启 AI 服务使 API Key 生效。

### 数据存储位置

| 数据 | 路径 |
|------|------|
| 用户配置 | `%APPDATA%\offer-digitalelf-frontend-vue\config.json` |
| 面试记录 | `%APPDATA%\offer-digitalelf-frontend-vue\mongodb-data\` |
| 临时上传文件 | `%APPDATA%\offer-digitalelf-frontend-vue\fastapi-uploads\` |

> 在文件管理器地址栏或 `Win + R` 运行框中粘贴 `%APPDATA%\offer-digitalelf-frontend-vue` 即可打开数据目录。

### 清除数据

删除 `%APPDATA%\offer-digitalelf-frontend-vue\mongodb-data\` 文件夹即可清空所有面试记录，下次启动应用会自动重建空数据库。

### 卸载

通过 Windows **设置 → 应用 → 已安装的应用** 找到 "Offer DigitalElf" 并卸载，或运行安装目录下的 `Uninstall Offer DigitalElf.exe`。

### 常见问题

**Q: 启动后一直显示 "AI 分析服务启动超时"？**
A: 首次启动 PyInstaller 打包的 Python 程序需要解压运行环境，可能需要 1-2 分钟。如持续超时，请检查杀毒软件是否拦截了 `fastapi-backend.exe`。

**Q: 摄像头没有自动打开？**
A: 检查 Windows 隐私设置 → 摄像头，确保允许桌面应用访问摄像头。若仍无法打开，应用会显示具体错误提示。

**Q: API 功能报 500 错误？**
A: 前往设置页面检查 API Key 是否正确填写并保存。

**Q: 窗口在小屏幕笔记本上显示不全？**
A: 应用会自动根据屏幕尺寸等比缩放界面内容，确保完整显示。

**Q: 在其他电脑上 Express 启动超时？**
A: 可能缺少 Visual C++ 运行库。下载安装 [VC++ Redistributable](https://aka.ms/vs/17/release/vc_redist.x64.exe) 后重试。

---

## 测试

```bash
# Express 后端
cd offer-digitalelf-backend-express
npm test

# FastAPI 后端
cd offer-digitalelf-backend-fast
pytest tests/

# Vue 前端
cd offer-digitalelf-frontend-vue
npm test
```

---

## 开源声明

本项目使用了大量开源软件，详细列表请参阅 [开源软件声明](OPEN_SOURCE_ACKNOWLEDGMENTS.md)。

关键技术栈开源许可：
- Vue 3 / Vite / Electron / Express / Mongoose / LangGraph / FastAPI / PyAudio — MIT License
- ECharts / DashScope SDK / ChromaDB / OpenCV — Apache 2.0 License
- Live2D Cubism SDK — Live2D 专有许可（非商业/教育用途免费使用）

本项目以 **MIT License** 开源。
