<script setup>
import { useRouter } from 'vue-router'
import { ArrowLeft, HomeFilled } from '@element-plus/icons-vue'

import BrandLogo from '@/components/BrandLogo.vue'

const router = useRouter()
</script>

<template>
  <main class="not-found">
    <header class="not-found__brand">
      <BrandLogo />
    </header>

    <section class="not-found__content">
      <p class="not-found__code">404</p>
      <h1>页面走丢了</h1>
      <p class="not-found__desc">
        你访问的页面不存在，或者链接已经失效。<br />
        可以返回首页，继续使用客户管理系统。
      </p>
      <div class="not-found__actions">
        <el-button type="primary" @click="router.replace('/')">
          <el-icon><HomeFilled /></el-icon>
          返回首页
        </el-button>
        <el-button @click="router.back()">
          <el-icon><ArrowLeft /></el-icon>
          返回上一页
        </el-button>
      </div>
    </section>

    <footer class="not-found__footer">© 2026 恒信银行客户管理系统</footer>
  </main>
</template>

<style scoped>
.not-found {
  position: relative;
  display: flex;
  min-height: 100vh;
  flex-direction: column;
  overflow: hidden;
  padding: 34px clamp(24px, 5vw, 64px);
  color: #fff;
  background:
    radial-gradient(800px 480px at 82% 0%, rgba(200, 163, 90, 0.16), transparent 62%),
    radial-gradient(620px 460px at 0% 100%, rgba(29, 78, 216, 0.24), transparent 62%),
    linear-gradient(136deg, #071427 0%, #0b1b3a 52%, #132a55 100%);
}

.not-found::before {
  position: absolute;
  inset: 0;
  background-image:
    linear-gradient(rgba(200, 163, 90, 0.06) 1px, transparent 1px),
    linear-gradient(90deg, rgba(200, 163, 90, 0.06) 1px, transparent 1px);
  background-size: 64px 64px;
  content: '';
  -webkit-mask-image: linear-gradient(to bottom, rgba(0, 0, 0, 0.8), transparent 90%);
  mask-image: linear-gradient(to bottom, rgba(0, 0, 0, 0.8), transparent 90%);
  pointer-events: none;
}

.not-found__brand,
.not-found__content,
.not-found__footer {
  position: relative;
  z-index: 1;
}

.not-found__content {
  display: flex;
  flex: 1;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 40px 0;
  text-align: center;
}

.not-found__code {
  font-size: clamp(96px, 18vw, 168px);
  font-weight: 700;
  line-height: 0.9;
  letter-spacing: -0.06em;
  color: transparent;
  background: linear-gradient(120deg, #f0d9a8 0%, #c8a35a 55%, #8fb2f5 100%);
  -webkit-background-clip: text;
  background-clip: text;
  filter: drop-shadow(0 20px 40px rgba(2, 6, 23, 0.4));
}

.not-found h1 {
  margin-top: 18px;
  font-size: 26px;
  font-weight: 600;
  letter-spacing: -0.01em;
}

.not-found__desc {
  margin-top: 12px;
  font-size: 12.5px;
  line-height: 1.9;
  color: rgba(226, 232, 240, 0.58);
}

.not-found__actions {
  display: flex;
  flex-wrap: wrap;
  justify-content: center;
  gap: 10px;
  margin-top: 26px;
}

.not-found__actions :deep(.el-button) {
  height: 42px;
  padding: 0 20px;
  font-size: 12.5px;
  border-radius: 10px;
}

.not-found__actions :deep(.el-button--primary) {
  border: none;
  background: linear-gradient(118deg, #c8a35a, #a97c33 82%);
  box-shadow: 0 14px 28px -14px rgba(200, 163, 90, 0.8);
}

.not-found__actions :deep(.el-button + .el-button) {
  color: rgba(226, 232, 240, 0.82);
  border-color: rgba(255, 255, 255, 0.18);
  background: rgba(255, 255, 255, 0.05);
}

.not-found__footer {
  font-size: 10.5px;
  text-align: center;
  color: rgba(203, 213, 225, 0.35);
}
</style>
