const { app } = require("electron");
const fs = require("node:fs");
const path = require("node:path");

const DEFAULT_CONFIG = {
  dashscopeApiKey: "",
  obsidianVaultPath: "",
  expressPort: 3001,
  fastapiPort: 5000,
};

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
