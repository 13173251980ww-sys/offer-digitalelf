/**
 * @file Electron 启动脚本 —— 用于开发环境启动 Electron 应用
 *
 * 关键依赖：
 *   Electron (MIT) —— 桌面应用框架
 */

const { spawn } = require("node:child_process");
const path = require("node:path");
const fs = require("node:fs");

const env = { ...process.env };
delete env.ELECTRON_RUN_AS_NODE;

function findElectron() {
  const local = path.resolve(__dirname, "../..", "node_modules", ".bin",
    process.platform === "win32" ? "electron.cmd" : "electron");
  if (fs.existsSync(local)) return local;
  return process.platform === "win32" ? "npx.cmd" : "npx";
}

const electronBin = findElectron();
const args = electronBin.includes("npx") ? ["electron", "."] : ["."];

const child = spawn(electronBin, args, {
  cwd: path.resolve(__dirname, "../.."),
  env,
  stdio: "inherit",
  shell: true,
});

child.on("exit", (code) => process.exit(code || 0));
