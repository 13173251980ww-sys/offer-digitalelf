/**
 * @file Vite 构建配置 —— 定义项目的构建选项、路径别名、开发服务器和代理规则
 *
 * 关键依赖：
 *   Vite (MIT) —— 下一代前端构建工具
 *   @vitejs/plugin-vue (MIT) —— Vite 的 Vue 3 单文件组件支持
 */

import { fileURLToPath, URL } from "node:url";

import { defineConfig } from "vite";
import vue from "@vitejs/plugin-vue";
// Vite 插件：构建时将 Obsidian Vault 内容注入为虚拟模块
import vitePluginObsidian from "./src/renderer/plugins/vite-plugin-obsidian.js";

// 参考: https://vite.dev/config/
export default defineConfig({
  root: "./src/renderer",
  envDir: "../..",
  base: "./",
  plugins: [vue(), vitePluginObsidian()],
  build: {
    outDir: "../../dist",
  },
  resolve: {
    alias: {
      "@": fileURLToPath(new URL("./src/renderer", import.meta.url)),
      '@framework': fileURLToPath(new URL('./src/renderer/live2d/sdk/framework/src', import.meta.url))
    },
  },
  server: {
    host: true,
    port: 5173,
    strictPort: true,
    proxy: {
      "/api-node": {
        target: "http://localhost:3001",
        changeOrigin: true,
      },
      "/api-python": {
        target: "http://localhost:5000",
        changeOrigin: true,
      },
      "/api-python/ws": {
        target: "ws://localhost:5000",
        ws:true,
        changeOrigin:true
      }
    },
  },
});
