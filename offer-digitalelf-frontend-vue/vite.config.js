import { fileURLToPath, URL } from "node:url";

import { defineConfig } from "vite";
import vue from "@vitejs/plugin-vue";
import vitePluginObsidian from "./src/renderer/plugins/vite-plugin-obsidian.js";

// https://vite.dev/config/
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
