<template>
  <RouterView />
</template>

<style>
:root {
  --el-color-primary: #1f2937;
  --el-color-primary-light-3: #4b5563;
  --el-color-primary-light-5: #6b7280;
  --el-color-primary-light-7: #d1d5db;
  --el-color-primary-light-8: #e5e7eb;
  --el-color-primary-light-9: #f3f4f6;
  --el-color-primary-dark-2: #111827;

  --el-color-success: #10b981;
  --el-color-warning: #f59e0b;
  --el-color-danger: #ef4444;
  --el-color-info: #6b7280;

  --el-border-radius-base: 10px;
  --el-border-radius-small: 6px;
}

html, body, #app {
  margin: 0;
  padding: 0;
  min-height: 100vh;
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'PingFang SC', 'Hiragino Sans GB', 'Microsoft YaHei', sans-serif;
  -webkit-font-smoothing: antialiased;
  color: #1f2937;
}

* {
  box-sizing: border-box;
}
</style>
