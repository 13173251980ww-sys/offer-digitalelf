/**
 * @file Electron 测试入口 —— 最小化 Electron 窗口创建，用于测试 Electron 配置
 *
 * 关键依赖：
 *   Electron (MIT) —— 跨平台桌面应用框架
 */
import electron from "electron";

const { app, BrowserWindow } = electron;

function createWindow() {
  const win = new BrowserWindow({
    width: 1440,
    height: 900,
    resizable: false,
    maximizable: false,
    fullscreenable: false,
    webPreferences: {
      contextIsolation: true,
      nodeIntegration: false,
    },
  });

  win.loadURL("http://localhost:5173/");
}

app.whenReady().then(() => {
  createWindow();
});
