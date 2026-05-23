const { app, BrowserWindow, ipcMain } = require("electron");
const path = require("node:path");
const fs = require("node:fs");
const { fork } = require("node:child_process");
const { ConfigStore } = require("./config-store.cjs");

const isDev = !app.isPackaged;
let mainWindow = null;
let expressProcess = null;
let mongod = null;
const configStore = new ConfigStore();

function getExpressRoot() {
  if (isDev) {
    return path.resolve(__dirname, "../../../offer-digitalelf-backend-express");
  }
  return path.join(process.resourcesPath, "offer-digitalelf-backend-express");
}

function startMongoAndExpress() {
  return new Promise(async (resolve, reject) => {
    try {
      const { MongoMemoryServer } = require("mongodb-memory-server");
      const dbPath = path.join(app.getPath("userData"), "mongodb-data");
      fs.mkdirSync(dbPath, { recursive: true });
      mongod = await MongoMemoryServer.create({
        binary: {
          downloadDir: path.join(app.getPath("userData"), "mongodb-binaries"),
        },
        instance: {
          dbPath,
          storageEngine: "wiredTiger",
        },
      });
      const mongoUri = mongod.getUri();
      console.log("[Electron] MongoDB Memory Server started:", mongoUri);

      const expressRoot = getExpressRoot();
      const serverEntry = path.join(expressRoot, "src/server.js");
      const port = String(configStore.get("expressPort"));

      console.log("[Electron] Starting Express:", serverEntry);
      expressProcess = fork(serverEntry, [], {
        cwd: expressRoot,
        env: { ...process.env, ELECTRON_RUN_AS_NODE: "1", MONGO_URI: mongoUri, PORT: port },
        silent: true,
      });

      let resolved = false;
      expressProcess.stdout.on("data", (data) => {
        const text = data.toString();
        process.stdout.write("[Express] " + text);
        if (!resolved && text.includes("server running at")) {
          resolved = true;
          console.log("[Electron] Express backend ready");
          resolve();
        }
      });

      expressProcess.stderr.on("data", (data) => {
        process.stderr.write("[Express:err] " + data.toString());
      });

      expressProcess.on("exit", (code) => {
        if (!resolved) {
          reject(new Error("Express process exited with code " + code));
        }
      });

      // Timeout after 30 seconds
      setTimeout(() => {
        if (!resolved) {
          reject(new Error("Express backend startup timed out"));
        }
      }, 30000);
    } catch (err) {
      reject(err);
    }
  });
}

function createWindow() {
  mainWindow = new BrowserWindow({
    width: 1440,
    height: 900,
    resizable: false,
    fullscreenable: false,
    maximizable: false,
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

// IPC handlers
ipcMain.handle("config:get", (_event, key) => {
  return configStore.get(key);
});

ipcMain.handle("config:set", (_event, key, value) => {
  configStore.set(key, value);
});

ipcMain.handle("config:getAll", () => {
  return configStore.getAll();
});

// App lifecycle
app.whenReady().then(async () => {
  try {
    await startMongoAndExpress();
    createWindow();
  } catch (err) {
    console.error("[Electron] Failed to start:", err.message);
    app.quit();
  }
});

app.on("window-all-closed", () => {
  if (process.platform !== "darwin") {
    app.quit();
  }
});

app.on("before-quit", async () => {
  if (expressProcess) {
    expressProcess.kill();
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
