<script setup>
import { computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ArrowLeft, Compass, Tools } from '@element-plus/icons-vue'

const route = useRoute()
const router = useRouter()

const moduleName = computed(() => route.meta.title || '该模块')
</script>

<template>
  <div class="coming-soon">
    <section class="coming-card">
      <span class="coming-card__eyebrow"><i></i>COMING SOON</span>

      <div class="coming-card__art" aria-hidden="true">
        <span class="art-ring art-ring--one"></span>
        <span class="art-ring art-ring--two"></span>
        <span class="art-icon"><el-icon :size="34"><Tools /></el-icon></span>
      </div>

      <h1>{{ moduleName }}正在建设中</h1>
      <p>
        基础框架已经就绪，{{ moduleName }}的业务功能将在后续迭代中接入。
        现在可以先去工作台或客户管理继续其他工作。
      </p>

      <div class="coming-actions">
        <el-button type="primary" @click="router.push('/dashboard')">
          <el-icon><Compass /></el-icon>
          返回工作台
        </el-button>
        <el-button @click="router.push('/clients')">
          <el-icon><ArrowLeft /></el-icon>
          前往客户管理
        </el-button>
      </div>
    </section>
  </div>
</template>

<style scoped>
.coming-soon {
  display: grid;
  min-height: calc(100vh - 200px);
  place-items: center;
  padding: 20px 0;
}

.coming-card {
  display: flex;
  width: 100%;
  max-width: 560px;
  flex-direction: column;
  align-items: center;
  padding: 44px 42px 38px;
  text-align: center;
  border: 1px solid #edf1f7;
  border-radius: 22px;
  background:
    radial-gradient(520px 300px at 50% -20%, #eef5ff 0%, transparent 68%),
    #fff;
  box-shadow: 0 28px 70px -52px rgba(15, 23, 42, 0.5);
}

.coming-card__eyebrow {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  font-size: 9px;
  font-weight: 600;
  letter-spacing: 0.24em;
  color: #1d4ed8;
}

.coming-card__eyebrow i {
  width: 5px;
  height: 5px;
  border-radius: 50%;
  background: #c8a35a;
  box-shadow: 0 0 0 4px rgba(200, 163, 90, 0.14);
}

.coming-card__art {
  position: relative;
  display: grid;
  width: 150px;
  height: 150px;
  margin: 24px 0 20px;
  place-items: center;
}

.art-ring {
  position: absolute;
  border-radius: 50%;
}

.art-ring--one {
  width: 132px;
  height: 132px;
  border: 1px solid #dbe8fd;
}

.art-ring--two {
  width: 96px;
  height: 96px;
  border: 1px dashed #c7d9fb;
  animation: spin 18s linear infinite;
}

.art-icon {
  display: grid;
  place-items: center;
  width: 74px;
  height: 74px;
  color: #f0d9a8;
  border-radius: 22px;
  background: linear-gradient(140deg, #0b1b3a 0%, #132a55 70%, #1e3a8a 100%);
  box-shadow: 0 18px 34px -16px rgba(11, 27, 58, 0.8);
}

@keyframes spin {
  to {
    transform: rotate(360deg);
  }
}

.coming-card h1 {
  font-size: 22px;
  font-weight: 650;
  letter-spacing: -0.02em;
  color: #0f172a;
}

.coming-card > p {
  max-width: 400px;
  margin-top: 10px;
  font-size: 12px;
  line-height: 1.9;
  color: #8492a6;
}

.coming-actions {
  display: flex;
  flex-wrap: wrap;
  justify-content: center;
  gap: 10px;
  margin-top: 26px;
}

.coming-actions :deep(.el-button) {
  height: 40px;
  padding: 0 18px;
  font-size: 12px;
  border-radius: 10px;
}

.coming-actions :deep(.el-button--primary) {
  border: none;
  background: linear-gradient(118deg, #1d4ed8, #1e3a8a);
  box-shadow: 0 12px 24px -14px rgba(29, 78, 216, 0.9);
}

@media (max-width: 600px) {
  .coming-card {
    padding: 34px 22px 30px;
  }

  .coming-card h1 {
    font-size: 20px;
  }
}
</style>
