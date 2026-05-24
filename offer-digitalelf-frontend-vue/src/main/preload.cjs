const { contextBridge, ipcRenderer } = require("electron");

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
