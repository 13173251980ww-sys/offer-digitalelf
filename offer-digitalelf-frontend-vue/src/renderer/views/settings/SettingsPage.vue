<template>
  <div class="settings-page">
    <div class="settings-card">
      <h2>设置</h2>

      <div v-if="isElectron" class="settings-form">
        <div class="form-item">
          <label>DashScope API Key</label>
          <el-input
            v-model="form.dashscopeApiKey"
            type="password"
            show-password
            placeholder="sk-xxxxxxxx"
          />
          <span class="hint">
            <a href="https://help.aliyun.com/zh/model-studio/get-api-key" target="_blank">如何获取 API Key？</a>
            需开通阿里云 DashScope 服务。
          </span>
        </div>

        <div class="form-item">
          <label>Obsidian 笔记库路径（可选）</label>
          <el-input v-model="form.obsidianVaultPath" placeholder="D:/MyObsidianVault" />
          <span class="hint">智能规划功能需要用到 Obsidian 笔记库，留空则跳过该功能。</span>
        </div>

        <div class="form-item">
          <el-button type="primary" @click="save" :loading="saving" :disabled="restarting">
            {{ restarting ? '正在重启 AI 服务...' : '保存设置' }}
          </el-button>
          <el-button @click="cancel" :disabled="restarting">返回</el-button>
        </div>
      </div>

      <div v-else class="no-electron">
        <p>设置页面仅在 Offer DigitalElf 桌面应用中可用。</p>
        <p>请在桌面应用中打开此页面进行配置。</p>
      </div>
    </div>
  </div>
</template>

<!--
  SettingsPage.vue —— 设置页面
  仅在 Electron 桌面应用中可用，用于配置 DashScope API Key 和 Obsidian 笔记库路径

  关键依赖：
    Element Plus (MIT) —— UI 组件（el-input, el-button, ElMessage）
    Vue Router (MIT) —— 路由返回
    Electron (MIT) —— electronAPI 配置读写
-->
<script setup>
import { ref, onMounted } from "vue";
import { useRouter } from "vue-router";
// Element Plus - Vue 3 UI 组件库 (MIT)
import { ElMessage } from "element-plus";

const router = useRouter();

const isElectron = ref(false);
const saving = ref(false);
const restarting = ref(false);

const form = ref({
  dashscopeApiKey: "",
  obsidianVaultPath: "",
});

onMounted(async () => {
  if (window.electronAPI) {
    isElectron.value = true;
    const config = await window.electronAPI.config.getAll();
    form.value.dashscopeApiKey = config.dashscopeApiKey || "";
    form.value.obsidianVaultPath = config.obsidianVaultPath || "";
  }
});

async function save() {
  saving.value = true;
  try {
    await window.electronAPI.config.set("dashscopeApiKey", form.value.dashscopeApiKey);
    await window.electronAPI.config.set("obsidianVaultPath", form.value.obsidianVaultPath);

    if (form.value.dashscopeApiKey) {
      restarting.value = true;
      saving.value = false;
      const result = await window.electronAPI.service.restartFastAPI();
      restarting.value = false;
      if (result.success) {
        ElMessage.success("设置已保存，AI 服务已重启");
      } else {
        ElMessage.warning("设置已保存，但 AI 服务重启失败: " + (result.error || "未知错误") + "。请重启应用。");
      }
    } else {
      ElMessage.success("设置已保存");
    }
  } finally {
    saving.value = false;
    restarting.value = false;
  }
}

function cancel() {
  router.back();
}
</script>

<style scoped>
.settings-page {
  display: flex;
  justify-content: center;
  align-items: center;
  min-height: 100vh;
  background: var(--bg-primary, #0f172a);
}

.settings-card {
  width: 520px;
  padding: 40px;
  border-radius: 12px;
  background: var(--bg-card, #1e293b);
  box-shadow: 0 4px 24px rgba(0, 0, 0, 0.3);
}

h2 {
  margin: 0 0 28px;
  font-size: 22px;
  color: var(--text-primary, #e2e8f0);
}

.form-item {
  margin-bottom: 20px;
}

label {
  display: block;
  margin-bottom: 6px;
  font-size: 14px;
  color: var(--text-secondary, #94a3b8);
}

.hint {
  display: block;
  margin-top: 4px;
  font-size: 12px;
  color: var(--text-muted, #64748b);
}

.hint a {
  color: var(--accent, #38bdf8);
}

.no-electron {
  color: var(--text-secondary, #94a3b8);
  line-height: 1.8;
}
</style>
