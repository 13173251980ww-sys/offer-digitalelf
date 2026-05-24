/**
 * @file Electron 用户配置存储 —— 基于 JSON 文件的持久化配置管理
 *
 * 关键依赖：
 *   Electron (MIT) —— 桌面应用框架，提供 userData 路径
 */

const { app } = require("electron");
const fs = require("node:fs");
const path = require("node:path");

const DEFAULT_CONFIG = {
  dashscopeApiKey: "",
  obsidianVaultPath: "",
  expressPort: 3001,
  fastapiPort: 5000,
};

/**
 * 配置存储类 —— 在 Electron userData 目录下使用 config.json 存储用户设置
 * 支持获取全部配置、单项配置读取和写入
 */
class ConfigStore {
  #filePath;

  constructor() {
    this.#filePath = path.join(app.getPath("userData"), "config.json");
  }

  #read() {
    try {
      return JSON.parse(fs.readFileSync(this.#filePath, "utf-8"));
    } catch {
      return {};
    }
  }

  getAll() {
    return { ...DEFAULT_CONFIG, ...this.#read() };
  }

  get(key) {
    return this.getAll()[key];
  }

  set(key, value) {
    const config = { ...this.#read(), [key]: value };
    fs.mkdirSync(path.dirname(this.#filePath), { recursive: true });
    fs.writeFileSync(this.#filePath, JSON.stringify(config, null, 2), "utf-8");
  }
}

module.exports = { ConfigStore };
