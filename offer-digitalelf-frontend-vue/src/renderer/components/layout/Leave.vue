<!-- Leave.vue —— 退出按钮组件，hover 切换 SVG 图形状态 -->
<template>
  <button class="exit-button" type="button" aria-label="Exit">
    <svg viewBox="0 0 638 406" role="img" aria-hidden="true">

      <g class="state-default">
        <path class="rust" d="M108 166c-37 1-53 3-54 13-2 20 32 40 50 44" />
        <path class="rust" d="M107 164c22-69 70-83 108-81 72 3 125 55 130 119 6 72-43 113-116 120-55 5-112-24-126-77-7-27-2-60 5-81Z" />
        <path class="rust" d="M184 93c21-17 63-26 92-17" />
        <path class="rust" d="M229 78c22-27 50-43 60-35 12 10 8 42-3 68-22 3-47 2-62-6 1-9 5-19 12-30" />
        <path class="rust" d="M326 277c-11 8-15 24-4 28 8 4 17-6 17-17 0-8-3-13-8-14" />
        <path class="rust" d="M335 294c5-7 25-13 39-8 9 3 12 9 9 15" />
        <path class="rust" d="M324 302c2 23 23 36 47 32 13-2 23-9 24-22" />
        <path class="rust" d="M341 332c12 21 32 33 55 36" />
        <path class="rust" d="M396 350c37 2 55-31 68-60" />
        <path class="rust" d="M463 290c6 16 18 12 21-5 2-9 0-17-6-22" />
        <path class="rust" d="M471 299c19 3 30-8 34-28" />
        <path class="brush-rust" d="M341 140c75 23 158-12 219-73" />
        <path class="brush-rust" d="M369 228c78 1 157-32 231-86" />
        <path class="brush-rust" d="M477 276c38-11 78-34 116-67" />
        <path class="brush-black" d="M390 328c26 14 54 10 72-17" />
      </g>

      <g class="state-hover">
        <path class="rust" d="M92 342c2-88-8-181 0-270" />
        <path class="rust" d="M92 72c44-6 84-11 124-13 12 5 14 23 14 44v218c-31 6-70 2-108 6" />
        <path class="olive" d="M165 148c53-28 104-62 158-96" />
        <path class="olive" d="M180 208c51-8 100-24 154-30" />
        <path class="olive" d="M160 252c66 22 129 35 196 48" />
        <path class="rust" d="M246 225c3-15 11-26 20-21 12 7 11 30-2 43-11 3-19-8-18-22Z" />
        <path class="rust" d="M272 228c13-3 24-20 38-26 17-7 26 7 25 25-1 18-14 34-34 38-15 3-26-5-32-18" />
        <path class="rust" d="M325 207c38-8 64-45 78-88 26 4 20 79-29 126-20 19-43 18-56 6" />
        <path class="brush-black" d="M359 237c28-20 48-52 58-90" />
      </g>
    </svg>
  </button>
</template>

<style scoped>
.rust {
  fill: none;
  stroke: #ad5546;
  stroke-width: 7;
  stroke-linecap: round;
  stroke-linejoin: round;
}

.olive {
  fill: none;
  stroke: #7a8700;
  stroke-width: 7;
  stroke-linecap: round;
  stroke-linejoin: round;
}

.brush-rust {
  fill: none;
  stroke: #ad5546;
  stroke-width: 28;
  stroke-linecap: butt;
  stroke-dasharray: 5 4 12 3 7 6;
}

.brush-black {
  fill: none;
  stroke: #050505;
  stroke-width: 28;
  stroke-linecap: butt;
  stroke-dasharray: 3 3 8 2 5 5;
}

.exit-button {
  width: 100px;
  height: 50px;
  aspect-ratio: 638 / 406;
  padding: 0;
  border: 0;
  background: transparent;
  cursor: pointer;
}

.exit-button svg {
  display: block;
  width: 100%;
  height: 100%;
  overflow: visible;
}

.state-hover {
  display: none;
}

.exit-button:hover .state-default,
.exit-button:focus-visible .state-default {
  display: none;
}

.exit-button:hover .state-hover,
.exit-button:focus-visible .state-hover {
  display: block;
}

.exit-button:focus-visible {
  outline: 2px solid #ff6d54;
  outline-offset: 8px;
}
</style>