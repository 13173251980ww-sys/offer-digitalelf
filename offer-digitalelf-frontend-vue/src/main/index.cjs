/**
 * @file Electron 主进程入口 —— 管理应用生命周期、窗口创建、后端服务启动、IPC 通信
 *
 * 关键依赖：
 *   Electron (MIT) —— 跨平台桌面应用框架
 */
const { app, BrowserWindow, ipcMain, screen } = require("electron");
const path = require("node:path");
const fs = require("node:fs");
const { fork, spawn, execSync } = require("node:child_process");
const { ConfigStore } = require("./config-store.cjs");

const isDev = !app.isPackaged;
let mainWindow = null;
let expressProcess = null;
let fastapiProcess = null;
let mongod = null;
const configStore = new ConfigStore();

/**
 * 获取 Express 后端根目录路径（开发/生产环境自适应）
 * @returns {string} 后端根目录路径
 */
function getExpressRoot() {
  if (isDev) {
    return path.resolve(__dirname, "../../../offer-digitalelf-backend-express");
  }
  return path.join(process.resourcesPath, "offer-digitalelf-backend-express");
}

/**
 * 获取内嵌 MongoDB 二进制文件路径（开发/生产环境自适应）
 * @returns {string} mongod.exe 路径
 */
function getMongoBinaryPath() {
  if (isDev) {
    return path.resolve(__dirname, "../../mongodb-binary/mongod.exe");
  }
  return path.join(process.resourcesPath, "mongodb-binary/mongod.exe");
}

/**
 * 向渲染进程推送后端服务状态更新
 * @param {string} status - 状态标识 (mongodb/express/fastapi/error/complete)
 * @param {string} message - 状态描述文本
 * @param {number} progress - 进度百分比 (0-100)
 */
function sendStatus(status, message, progress) {
  if (mainWindow && !mainWindow.isDestroyed()) {
    mainWindow.webContents.send("backend:status", { status, message, progress });
  }
}

/**
 * 启动 MongoDB 内存数据库 + Express API 服务
 * 使用 mongodb-memory-server 管理内嵌 MongoDB，通过 fork 启动 Express 子进程
 * @returns {Promise<void>}
 */
function startMongoAndExpress() {
  return new Promise(async (resolve, reject) => {
    try {
      sendStatus("mongodb", "正在启动数据库服务...", 10);
      const { MongoMemoryServer } = require("mongodb-memory-server");
      const dbPath = path.join(app.getPath("userData"), "mongodb-data");

      // Clean up stale lock files from a previous unclean shutdown
      if (fs.existsSync(dbPath)) {
        const lockFile = path.join(dbPath, "mongod.lock");
        const wtLock = path.join(dbPath, "WiredTiger.lock");
        for (const f of [lockFile, wtLock]) {
          try {
            if (fs.existsSync(f)) {
              fs.unlinkSync(f);
              console.log("[Electron] Removed stale lock file:", f);
            }
          } catch (e) {
            console.log("[Electron] Could not remove lock file:", f, e.message);
          }
        }
      }
      fs.mkdirSync(dbPath, { recursive: true });

      const mongodPath = getMongoBinaryPath();
      console.log("[Electron] Resolved mongod path:", mongodPath);
      console.log("[Electron] Binary exists:", fs.existsSync(mongodPath));

      if (fs.existsSync(mongodPath)) {
        console.log("[Electron] Using bundled MongoDB binary:", mongodPath);
        try {
          mongod = await MongoMemoryServer.create({
            binary: {
              version: "7.0.14",
              systemBinary: mongodPath,
            },
            instance: {
              dbPath,
              storageEngine: "wiredTiger",
            },
          });
        } catch (innerErr) {
          console.error("[Electron] Failed with bundled binary:", innerErr.message);
          console.log("[Electron] Falling back to download...");
          // Clean up dbPath before trying again
          try { fs.rmSync(dbPath, { recursive: true, force: true }); } catch {}
          fs.mkdirSync(dbPath, { recursive: true });
          sendStatus("mongodb", "正在下载 MongoDB (首次启动需要几分钟)...", 10);
          mongod = await MongoMemoryServer.create({
            binary: {
              version: "7.0.14",
              downloadDir: path.join(app.getPath("userData"), "mongodb-binaries"),
            },
            instance: {
              dbPath,
              storageEngine: "wiredTiger",
            },
          });
        }
      } else {
        console.log("[Electron] Bundled binary not found, downloading...");
        sendStatus("mongodb", "正在下载 MongoDB (首次启动需要几分钟)...", 10);
        mongod = await MongoMemoryServer.create({
          binary: {
            version: "7.0.14",
            downloadDir: path.join(app.getPath("userData"), "mongodb-binaries"),
          },
          instance: {
            dbPath,
            storageEngine: "wiredTiger",
          },
        });
      }

      const mongoUri = mongod.getUri();
      console.log("[Electron] MongoDB Memory Server started:", mongoUri);
      sendStatus("mongodb", "数据库服务已就绪", 30);

      const expressRoot = getExpressRoot();
      const serverEntry = path.join(expressRoot, "src/server.js");
      const port = String(configStore.get("expressPort"));

      console.log("[Electron] Starting Express:", serverEntry);
      sendStatus("express", "正在启动 API 服务...", 40);
      expressProcess = fork(serverEntry, [], {
        cwd: expressRoot,
        env: { ...process.env, ELECTRON_RUN_AS_NODE: "1", MONGO_URI: mongoUri, PORT: port },
        silent: true,
      });

      let resolved = false;
      let expressStderrBuf = "";
      let expressStdoutBuf = "";
      expressProcess.stdout.on("data", (data) => {
        const text = data.toString();
        expressStdoutBuf += text;
        process.stdout.write("[Express] " + text);
        if (!resolved && expressStdoutBuf.includes("server running at")) {
          resolved = true;
          console.log("[Electron] Express backend ready");
          sendStatus("express", "API 服务已就绪", 60);
          resolve();
        }
      });

      expressProcess.stderr.on("data", (data) => {
        const text = data.toString();
        expressStderrBuf += text;
        process.stderr.write("[Express:err] " + text);
      });

      expressProcess.on("error", (err) => {
        if (!resolved) {
          reject(new Error("Express 启动异常: " + err.message));
        }
      });

      expressProcess.on("exit", (code) => {
        if (!resolved) {
          const detail = expressStderrBuf ? "\n" + expressStderrBuf.trim() : "";
          reject(new Error("Express process exited with code " + code + detail));
        }
      });

      setTimeout(() => {
        if (!resolved) {
          expressProcess.kill();
          const detail = expressStderrBuf ? "\n" + expressStderrBuf.trim() : "";
          reject(new Error("Express backend startup timed out" + detail));
        }
      }, 30000);
    } catch (err) {
      sendStatus("error", "启动失败: " + err.message, 0);
      reject(err);
    }
  });
}

/**
 * 获取 FastAPI 后端根目录路径（开发/生产环境自适应）
 * @returns {string} FastAPI 后端根目录路径
 */
function getFastAPIRoot() {
  if (isDev) {
    return path.resolve(__dirname, "../../../offer-digitalelf-backend-fast");
  }
  return path.join(process.resourcesPath, "offer-digitalelf-backend-fast");
}

/**
 * 启动 FastAPI AI 分析服务（Python 后端）
 * 开发环境使用 python 解释器运行，生产环境使用 PyInstaller 打包的可执行文件
 * @returns {Promise<void>}
 */
function startFastAPI() {
  return new Promise((resolve, reject) => {
    const fastapiPort = String(configStore.get("fastapiPort"));
    const dashscopeApiKey = String(configStore.get("dashscopeApiKey") || "");
    const expressPort = String(configStore.get("expressPort"));
    const uploadsDir = path.join(app.getPath("userData"), "fastapi-uploads");

    let cmd, args, cwd;
    if (isDev) {
      cmd = "python";
      args = ["main.py"];
      cwd = getFastAPIRoot();
    } else {
      cmd = path.join(getFastAPIRoot(), "fastapi-backend.exe");
      args = [];
      cwd = getFastAPIRoot();
    }

    console.log("[Electron] Starting FastAPI:", cmd, args.join(" "));
    sendStatus("fastapi", "正在启动 AI 分析服务...", 70);

    const env = { ...process.env };
    delete env.ELECTRON_RUN_AS_NODE;
    env.DASHSCOPE_API_KEY = dashscopeApiKey;
    env.EXPRESS_API_BASE = `http://127.0.0.1:${expressPort}`;
    env.FASTAPI_PORT = fastapiPort;
    env.UPLOADS_DIR = uploadsDir;

    fastapiProcess = spawn(cmd, args, {
      cwd,
      env,
      stdio: ["pipe", "pipe", "pipe"],
      windowsHide: true,
    });

    let resolved = false;
    let stderrBuf = "";

    fastapiProcess.stdout.on("data", (data) => {
      const text = data.toString();
      process.stdout.write("[FastAPI] " + text);
    });

    fastapiProcess.stderr.on("data", (data) => {
      const text = data.toString();
      stderrBuf += text;
      process.stderr.write("[FastAPI:err] " + text);
      if (!resolved && stderrBuf.includes("running on")) {
        resolved = true;
        console.log("[Electron] FastAPI backend ready");
        sendStatus("fastapi", "AI 分析服务已就绪", 90);
        resolve();
      }
    });

    fastapiProcess.on("error", (err) => {
      if (!resolved) {
        reject(new Error("FastAPI 启动异常: " + err.message));
      }
    });

    fastapiProcess.on("exit", (code) => {
      if (!resolved) {
        const detail = stderrBuf ? "\n" + stderrBuf.trim() : "";
        reject(new Error("FastAPI process exited with code " + code + detail));
      }
    });

    setTimeout(() => {
      if (!resolved) {
        fastapiProcess.kill();
        const detail = stderrBuf ? "\n" + stderrBuf.trim() : "";
        reject(new Error("FastAPI backend startup timed out" + detail));
      }
    }, 60000);
  });
}

/**
 * 创建主窗口，支持根据屏幕尺寸自适应等比缩放
 * 设计基准 1440x900，最小窗口 1024x680
 */
function createWindow() {
  const iconPath = path.join(__dirname, "icon.png");

  const DESIGN_WIDTH = 1440;
  const DESIGN_HEIGHT = 900;
  const MIN_WIDTH = 1024;
  const MIN_HEIGHT = 680;

  const { width: screenW, height: screenH } = screen.getPrimaryDisplay().workAreaSize;
  const scaleW = screenW / DESIGN_WIDTH;
  const scaleH = screenH / DESIGN_HEIGHT;
  const scale = Math.min(scaleW, scaleH, 1.0);

  const winWidth = Math.round(Math.max(MIN_WIDTH, DESIGN_WIDTH * scale));
  const winHeight = Math.round(Math.max(MIN_HEIGHT, DESIGN_HEIGHT * scale));
  const needsResize = scale < 1.0;

  console.log(`[Electron] Screen: ${screenW}x${screenH}, Window: ${winWidth}x${winHeight}, Scale: ${scale.toFixed(2)}`);

  mainWindow = new BrowserWindow({
    width: winWidth,
    height: winHeight,
    minWidth: MIN_WIDTH,
    minHeight: MIN_HEIGHT,
    resizable: needsResize,
    fullscreenable: false,
    maximizable: needsResize,
    icon: iconPath,
    webPreferences: {
      preload: path.join(__dirname, "preload.cjs"),
      contextIsolation: true,
      nodeIntegration: false,
    },
    show: false,
  });

  mainWindow.once("ready-to-show", () => {
    mainWindow.show();
  });

  if (isDev) {
    mainWindow.loadURL("http://localhost:5173");
  } else {
    mainWindow.loadFile(path.join(__dirname, "../..", "dist", "index.html"));
  }

  mainWindow.on("closed", () => {
    mainWindow = null;
  });
}

// ── IPC 通信处理 —— 渲染进程与主进程之间的通信桥梁 ──
ipcMain.handle("config:get", (_event, key) => {
  return configStore.get(key);
});

ipcMain.handle("config:set", (_event, key, value) => {
  configStore.set(key, value);
});

ipcMain.handle("config:getAll", () => {
  return configStore.getAll();
});

ipcMain.handle("service:restartFastAPI", async () => {
  if (fastapiProcess) {
    killProcessTree(fastapiProcess);
    fastapiProcess = null;
  }
  try {
    await startFastAPI();
    sendStatus("fastapi", "AI 分析服务已就绪", 90);
    return { success: true };
  } catch (err) {
    sendStatus("error", "AI 服务重启失败: " + err.message, 0);
    return { success: false, error: err.message };
  }
});

ipcMain.handle("obsidian:readVault", (_event, vaultPath) => {
  const p = vaultPath || configStore.get("obsidianVaultPath") || "";
  console.log("[Electron] obsidian:readVault called, path:", p || "(empty)");
  if (!p) {
    console.log("[Electron] obsidian:readVault - no path configured");
    return { notes: [], graph: { nodes: [], links: [] }, images: {}, error: "Vault path not configured" };
  }
  if (!fs.existsSync(p)) {
    console.log("[Electron] obsidian:readVault - path does not exist:", p);
    return { notes: [], graph: { nodes: [], links: [] }, images: {}, error: "Vault directory not found: " + p };
  }
  try {
    const result = parseVault(p);
    console.log("[Electron] obsidian:readVault - parsed", result.notes.length, "notes,", Object.keys(result.images).length, "images");
    return result;
  } catch (err) {
    console.error("[Electron] obsidian:readVault - parse error:", err.message);
    return { notes: [], graph: { nodes: [], links: [] }, images: {}, error: err.message };
  }
});

// ── 应用生命周期 —— 启动流程: 创建窗口 -> 启动 MongoDB -> 启动 Express -> 启动 FastAPI ──
app.whenReady().then(async () => {
  createWindow();

  try {
    await startMongoAndExpress();
    await startFastAPI();
    console.log("[Electron] All backends ready");
    sendStatus("complete", "所有服务已就绪", 100);
  } catch (err) {
    console.error("[Electron] Failed to start:", err.message);
    console.error("[Electron] Full error:", err.stack || err);
    sendStatus("error", "启动失败: " + err.message, 0);
    // Kill any processes that may still be running
    if (fastapiProcess) { killProcessTree(fastapiProcess); fastapiProcess = null; }
    if (expressProcess) { killProcessTree(expressProcess); expressProcess = null; }
    // Keep window open for 8 seconds so user can see the error
    setTimeout(() => app.quit(), 8000);
  }
});

app.on("window-all-closed", () => {
  if (process.platform !== "darwin") {
    app.quit();
  }
});

// ── Obsidian 笔记库解析（运行时版本，从 vite-plugin-obsidian.js 移植）──
// 在主进程中解析 Obsidian vault，通过 IPC 将结果传递给渲染进程

const IMAGE_EXTS = new Set(['.png', '.jpg', '.jpeg', '.gif', '.webp', '.svg', '.bmp', '.ico']);

const MIME_MAP = {
  '.png': 'image/png', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg',
  '.gif': 'image/gif', '.webp': 'image/webp', '.svg': 'image/svg+xml',
  '.bmp': 'image/bmp', '.ico': 'image/x-icon',
};

const WIKILINK_RE = /\[\[([^\]]+?)(?:\|([^\]]+))?\]\]/g;

/**
 * 递归遍历目录，收集符合扩展名的文件
 * @param {string} dir - 起始目录
 * @param {Set<string>} exts - 目标扩展名集合
 * @param {string} basePath - 基准路径（用于计算相对路径）
 * @returns {Array<{fullPath: string, relativePath: string}>}
 */
function walkDir(dir, exts, basePath) {
  const files = [];
  if (!fs.existsSync(dir)) return files;
  try {
    for (const entry of fs.readdirSync(dir)) {
      const full = path.join(dir, entry);
      try {
        if (fs.statSync(full).isDirectory()) {
          files.push(...walkDir(full, exts, basePath));
        } else if (exts.has(path.extname(entry).toLowerCase())) {
          files.push({ fullPath: full, relativePath: path.relative(basePath, full) });
        }
      } catch { /* skip unreadable entries */ }
    }
  } catch { /* skip unreadable directories */ }
  return files;
}

function imageToDataUrl(filePath) {
  const ext = path.extname(filePath).toLowerCase();
  const mime = MIME_MAP[ext] || 'application/octet-stream';
  const buf = fs.readFileSync(filePath);
  return `data:${mime};base64,${buf.toString('base64')}`;
}

function extractWikilinks(content) {
  const links = [];
  let match;
  while ((match = WIKILINK_RE.exec(content)) !== null) {
    links.push(match[1].trim());
  }
  return [...new Set(links)];
}

function toPosix(p) {
  return p.replace(/\\/g, '/');
}

function parseVault(vaultPath) {
  const mdEntries = walkDir(vaultPath, new Set(['.md']), vaultPath);
  const imageEntries = walkDir(vaultPath, IMAGE_EXTS, vaultPath);

  const images = {};
  for (const entry of imageEntries) {
    const fileName = toPosix(entry.relativePath).split('/').pop();
    images[fileName] = imageToDataUrl(entry.fullPath);
  }

  const notes = [];
  const titleToIds = new Map();

  for (const entry of mdEntries) {
    const relPath = toPosix(entry.relativePath);
    const fileName = relPath.split('/').pop();
    const title = fileName.replace(/\.md$/i, '');
    const id = relPath.replace(/\.md$/i, '');
    const folder = toPosix(path.dirname(relPath));
    const content = fs.readFileSync(entry.fullPath, 'utf-8');
    const links = extractWikilinks(content);

    notes.push({ id, title, folder, content, links });

    if (!titleToIds.has(title)) { titleToIds.set(title, []); }
    titleToIds.get(title).push(id);
  }

  const titleToId = new Map();
  for (const note of notes) {
    const ids = titleToIds.get(note.title);
    if (ids.length === 1) {
      titleToId.set(note.title, note.id);
    } else {
      titleToId.set(note.id, note.id);
      titleToId.set(note.title + '\0' + note.folder, note.id);
    }
  }

  function resolveTarget(sourceNote, target) {
    const scoped = titleToId.get(target + '\0' + sourceNote.folder);
    if (scoped) return scoped;
    const direct = titleToId.get(target);
    if (direct) return direct;
    const ids = titleToIds.get(target);
    if (ids && ids.length > 0) return ids[0];
    return null;
  }

  const idSet = new Set(notes.map(n => n.id));
  const seenEdges = new Set();
  const links_arr = [];

  for (const note of notes) {
    for (const target of note.links) {
      const targetId = resolveTarget(note, target);
      if (targetId && idSet.has(targetId) && targetId !== note.id) {
        const key = [note.id, targetId].sort().join('|||');
        if (!seenEdges.has(key)) {
          seenEdges.add(key);
          links_arr.push({ source: note.id, target: targetId });
        }
      }
    }
  }

  const nodes = notes.map(n => ({ id: n.id, name: n.title }));
  return { notes, graph: { nodes, links: links_arr }, images, error: null };
}

// ── 进程清理 —— 应用退出时递归终止子进程和 MongoDB 实例 ──

function killProcessTree(proc) {
  if (!proc || !proc.pid) return;
  try {
    if (process.platform === "win32") {
      execSync(`taskkill /f /t /pid ${proc.pid}`, { stdio: "ignore" });
    } else {
      proc.kill("SIGKILL");
    }
  } catch (_) {
    // Process may already be dead
  }
}

app.on("before-quit", async () => {
  if (fastapiProcess) {
    killProcessTree(fastapiProcess);
    fastapiProcess = null;
  }
  if (expressProcess) {
    killProcessTree(expressProcess);
    expressProcess = null;
  }
  if (mongod) {
    await mongod.stop(false);
    mongod = null;
  }
});

app.on("activate", () => {
  if (BrowserWindow.getAllWindows().length === 0) {
    createWindow();
  }
});
