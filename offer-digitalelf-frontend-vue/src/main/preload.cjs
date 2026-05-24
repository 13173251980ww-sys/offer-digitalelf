/**
 * @file Electron 预加载脚本 —— 通过 contextBridge 向渲染进程安全暴露主进程 API
 *
 * 关键依赖：
 *   Electron (MIT) —— 提供 contextBridge 和 ipcRenderer
 */

const { contextBridge, ipcRenderer } = require("electron");

/** 通过 contextBridge 向渲染进程暴露安全的 Electron API */
contextBridge.exposeInMainWorld("electronAPI", {
  config: {
    get: (key) => ipcRenderer.invoke("config:get", key),
    set: (key, value) => ipcRenderer.invoke("config:set", key, value),
    getAll: () => ipcRenderer.invoke("config:getAll"),
  },
  service: {
    restartFastAPI: () => ipcRenderer.invoke("service:restartFastAPI"),
  },
  obsidian: {
    readVault: (vaultPath) => ipcRenderer.invoke("obsidian:readVault", vaultPath),
  },
  onBackendStatus: (callback) => {
    const listener = (_event, data) => callback(data);
    ipcRenderer.on("backend:status", listener);
    return () => ipcRenderer.removeListener("backend:status", listener);
  },
  platform: process.platform,
});
