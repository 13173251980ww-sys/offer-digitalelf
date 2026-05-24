<!-- SettingsButton.vue —— 设置页入口按钮，显示 SVG 齿轮图标，路由至 /settings -->
<template>
  <router-link to="/settings" class="settings-button" aria-label="设置">
    <svg viewBox="0 0 64 64" role="img" aria-hidden="true">
      <g class="gear-ring">
        <circle cx="32" cy="32" r="26" />
      </g>
      <g class="gear-inner">
        <circle cx="32" cy="32" r="12" />
      </g>
      <g class="gear-teeth">
        <line x1="32" y1="2" x2="32" y2="12" />
        <line x1="32" y1="52" x2="32" y2="62" />
        <line x1="2" y1="32" x2="12" y2="32" />
        <line x1="52" y1="32" x2="62" y2="32" />
        <line x1="10.8" y1="10.8" x2="17.9" y2="17.9" />
        <line x1="46.1" y1="46.1" x2="53.2" y2="53.2" />
        <line x1="10.8" y1="53.2" x2="17.9" y2="46.1" />
        <line x1="46.1" y1="17.9" x2="53.2" y2="10.8" />
      </g>
    </svg>
  </router-link>
</template>

<style scoped>
.settings-button {
  position: absolute;
  top: 20px;
  right: 28px;
  z-index: 110;
  width: 36px;
  height: 36px;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  background: transparent;
  border: none;
  padding: 0;
  text-decoration: none;
  opacity: 0.5;
  transition: opacity 0.3s ease;
}

.settings-button svg {
  display: block;
  width: 100%;
  height: 100%;
  overflow: visible;
}

.gear-ring circle {
  fill: none;
  stroke: #03e0e3;
  stroke-width: 2.5;
  opacity: 0.6;
}

.gear-inner circle {
  fill: none;
  stroke: #03e0e3;
  stroke-width: 2.5;
  opacity: 0.8;
}

.gear-teeth line {
  stroke: #03e0e3;
  stroke-width: 3;
  stroke-linecap: round;
  opacity: 0.7;
}

/* Rotate gear on hover */
.settings-button:hover svg {
  animation: gear-spin 0.6s ease-out;
}

.settings-button:hover {
  opacity: 1;
}

.settings-button:active {
  opacity: 0.8;
}

@keyframes gear-spin {
  from { transform: rotate(0deg); }
  to { transform: rotate(60deg); }
}
</style>
