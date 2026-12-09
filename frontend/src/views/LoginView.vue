<script setup>
import { onMounted, reactive, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import {
  Aim,
  ArrowRight,
  DataLine,
  InfoFilled,
  Lock,
  User,
} from '@element-plus/icons-vue'

import BrandLogo from '@/components/BrandLogo.vue'
import { useUserStore } from '@/stores/user'
import { getRememberedUsername, setRememberedUsername } from '@/utils/auth'

const router = useRouter()
const route = useRoute()
const userStore = useUserStore()

const formRef = ref(null)
const passwordRef = ref(null)
const loading = ref(false)

const form = reactive({
  username: '',
  password: '',
  remember: true,
})

// 登录表单校验规则（Element Plus 的 el-form 会自动执行）
const rules = {
  username: [
    { required: true, message: '请输入登录账号', trigger: 'blur' },
    { min: 2, max: 50, message: '账号长度应为 2 - 50 个字符', trigger: 'blur' },
  ],
  password: [
    { required: true, message: '请输入登录密码', trigger: 'blur' },
    { min: 6, max: 64, message: '密码长度应为 6 - 64 位', trigger: 'blur' },
  ],
}

// 左侧品牌区展示用的柱状图高度（纯装饰）
const chartBars = [38, 56, 46, 68, 52, 80, 64, 90]

onMounted(() => {
  const remembered = getRememberedUsername()
  if (remembered) {
    form.username = remembered
    form.remember = true
  }
  if (route.query.expired === '1') {
    ElMessage.warning('登录状态已过期，请重新登录')
  }
})

function fillDemoAccount() {
  form.username = 'admin'
  form.password = '123456'
  form.remember = true
  ElMessage.success('演示账号已填入，点击登录即可')
}

function handleForgotPassword() {
  ElMessage.info('请联系系统管理员重置密码')
}

// 只允许站内跳转，避免 ?redirect=//evil.com 这类开放重定向
function resolveRedirect() {
  const redirect = route.query.redirect
  if (typeof redirect === 'string' && redirect.startsWith('/') && !redirect.startsWith('//')) {
    return redirect
  }
  return '/dashboard'
}

async function handleSubmit() {
  if (loading.value) return

  const valid = await formRef.value?.validate().catch(() => false)
  if (!valid) return

  loading.value = true
  try {
    await userStore.login({
      username: form.username.trim(),
      password: form.password,
      remember: form.remember,
    })
    setRememberedUsername(form.remember ? form.username.trim() : '')
    ElMessage.success(`欢迎回来，${userStore.displayName}`)
    await router.replace(resolveRedirect())
  } catch {
    // 错误提示由 axios 响应拦截器统一处理，这里只负责恢复按钮状态
    passwordRef.value?.focus()
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <main class="login-page">
    <!-- 左侧：品牌介绍区 -->
    <section class="brand-panel" aria-label="平台介绍">
      <div class="brand-panel__grid" aria-hidden="true"></div>
      <div class="brand-panel__glow brand-panel__glow--one" aria-hidden="true"></div>
      <div class="brand-panel__glow brand-panel__glow--two" aria-hidden="true"></div>

      <header class="brand-panel__header">
        <BrandLogo />
        <span class="brand-panel__tag">PRIVATE BANKING</span>
      </header>

      <div class="brand-panel__body">
        <p class="eyebrow">
          <span class="eyebrow__line"></span>
          WEALTH MANAGEMENT · 财富管理
        </p>
        <h1>
          让每一份信任<br />
          <span>都稳健生长</span>
        </h1>
        <p class="lede">
          从客户档案、风险评级到资产配置，一套清晰可靠的客户管理系统，
          帮助客户经理把精力留给真正重要的服务。
        </p>

        <ul class="features">
          <li class="feature">
            <span class="feature__icon"><el-icon><User /></el-icon></span>
            <span class="feature__text">
              <strong>客户全景视图</strong>
              <small>档案、评级、AUM 一屏掌握</small>
            </span>
          </li>
          <li class="feature">
            <span class="feature__icon"><el-icon><Aim /></el-icon></span>
            <span class="feature__text">
              <strong>风险精准匹配</strong>
              <small>风险评级与产品配置更合规</small>
            </span>
          </li>
          <li class="feature">
            <span class="feature__icon"><el-icon><DataLine /></el-icon></span>
            <span class="feature__text">
              <strong>资产实时洞察</strong>
              <small>客户资产变化清晰可见</small>
            </span>
          </li>
        </ul>

        <div class="preview-card" aria-hidden="true">
          <div class="preview-card__head">
            <span>客户资产概览</span>
            <span class="preview-card__badge">DEMO</span>
          </div>
          <div class="preview-card__stats">
            <div><strong>1,286</strong><span>客户总数</span></div>
            <div><strong>32.6 亿</strong><span>AUM 总额</span></div>
            <div><strong>214</strong><span>高净值客户</span></div>
          </div>
          <div class="preview-card__chart">
            <span
              v-for="(height, index) in chartBars"
              :key="index"
              :style="{ height: `${height}%` }"
            ></span>
          </div>
        </div>
      </div>

      <footer class="brand-panel__footer">
        <span>© 2026 恒信银行 · 财富客户管理平台</span>
        <span class="brand-panel__status"><i></i>服务运行正常</span>
      </footer>
    </section>

    <!-- 右侧：登录表单区 -->
    <section class="form-panel" aria-label="登录">
      <div class="form-panel__top">
        <span>遇到问题？</span>
        <el-button link type="primary" @click="handleForgotPassword">
          联系管理员
          <el-icon class="el-icon--right"><ArrowRight /></el-icon>
        </el-button>
      </div>

      <div class="form-panel__brand">
        <BrandLogo />
      </div>

      <div class="login-card">
        <span class="login-card__eyebrow"><i></i>WELCOME BACK</span>
        <h2>欢迎回来</h2>
        <p class="login-card__sub">登录你的账号，开始今天的客户服务</p>

        <el-form
          ref="formRef"
          class="login-form"
          :model="form"
          :rules="rules"
          size="large"
          hide-required-asterisk
          @submit.prevent
        >
          <el-form-item prop="username">
            <el-input
              v-model="form.username"
              placeholder="请输入登录账号"
              aria-label="登录账号"
              :prefix-icon="User"
              autocomplete="username"
              clearable
              @keyup.enter="handleSubmit"
            />
          </el-form-item>

          <el-form-item prop="password">
            <el-input
              ref="passwordRef"
              v-model="form.password"
              type="password"
              placeholder="请输入登录密码"
              aria-label="登录密码"
              :prefix-icon="Lock"
              autocomplete="current-password"
              show-password
              @keyup.enter="handleSubmit"
            />
          </el-form-item>

          <div class="login-form__meta">
            <el-checkbox v-model="form.remember">记住账号</el-checkbox>
            <el-button link type="primary" @click="handleForgotPassword">忘记密码？</el-button>
          </div>

          <el-button class="login-submit" type="primary" :loading="loading" @click="handleSubmit">
            {{ loading ? '登录中…' : '登 录' }}
          </el-button>
        </el-form>

        <div class="demo-hint">
          <el-icon><InfoFilled /></el-icon>
          <span>演示账号 <code>admin</code> / <code>123456</code></span>
          <el-button link type="primary" @click="fillDemoAccount">一键填入</el-button>
        </div>

        <div class="login-card__divider"><span>安全登录</span></div>
        <p class="login-card__notice">
          登录即代表你已阅读并同意
          <span>《服务条款》</span> 与 <span>《隐私政策》</span>
        </p>
      </div>

      <footer class="form-panel__footer">© 2026 恒信银行客户管理系统 · v1.0.0</footer>
    </section>
  </main>
</template>

<style scoped>
.login-page {
  display: grid;
  grid-template-columns: minmax(0, 1.05fr) minmax(450px, 0.95fr);
  min-height: 100vh;
  background: #fbfcff;
}

/* -------------------- 左侧品牌区 -------------------- */
.brand-panel {
  position: relative;
  display: flex;
  flex-direction: column;
  overflow: hidden;
  padding: clamp(28px, 4vw, 54px) clamp(28px, 4.6vw, 68px);
  color: #fff;
  background:
    radial-gradient(820px 560px at 88% -12%, rgba(200, 163, 90, 0.16), transparent 62%),
    radial-gradient(680px 520px at -10% 104%, rgba(37, 99, 235, 0.22), transparent 64%),
    linear-gradient(136deg, #071427 0%, #0b1b3a 52%, #132a55 100%);
  isolation: isolate;
}

.brand-panel__grid {
  position: absolute;
  inset: 0;
  z-index: 0;
  background-image:
    linear-gradient(rgba(200, 163, 90, 0.07) 1px, transparent 1px),
    linear-gradient(90deg, rgba(200, 163, 90, 0.07) 1px, transparent 1px);
  background-size: 64px 64px;
  -webkit-mask-image: linear-gradient(to bottom, rgba(0, 0, 0, 0.8), transparent 88%);
  mask-image: linear-gradient(to bottom, rgba(0, 0, 0, 0.8), transparent 88%);
  pointer-events: none;
}

.brand-panel__glow {
  position: absolute;
  z-index: 0;
  border-radius: 50%;
  pointer-events: none;
  animation: drift 14s ease-in-out infinite;
}

.brand-panel__glow--one {
  top: 10%;
  right: -12%;
  width: 360px;
  height: 360px;
  background: radial-gradient(circle, rgba(200, 163, 90, 0.15), transparent 66%);
}

.brand-panel__glow--two {
  bottom: -14%;
  left: -10%;
  width: 430px;
  height: 430px;
  background: radial-gradient(circle, rgba(59, 130, 246, 0.16), transparent 68%);
  animation-delay: -6s;
}

.brand-panel__header,
.brand-panel__body,
.brand-panel__footer {
  position: relative;
  z-index: 1;
}

.brand-panel__header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
}

.brand-panel__tag {
  padding: 5px 11px;
  font-size: 9px;
  font-weight: 500;
  letter-spacing: 0.18em;
  color: rgba(240, 217, 168, 0.68);
  text-transform: uppercase;
  border: 1px solid rgba(200, 163, 90, 0.24);
  border-radius: 999px;
  background: rgba(200, 163, 90, 0.06);
}

.brand-panel__body {
  display: flex;
  flex: 1;
  flex-direction: column;
  justify-content: center;
  width: 100%;
  max-width: 550px;
  padding: clamp(34px, 7vh, 72px) 0;
}

.eyebrow {
  display: flex;
  align-items: center;
  gap: 12px;
  font-size: 10px;
  font-weight: 500;
  letter-spacing: 0.2em;
  color: #e3c07b;
}

.eyebrow__line {
  display: block;
  width: 30px;
  height: 1px;
  background: linear-gradient(to right, rgba(227, 192, 123, 0.9), rgba(227, 192, 123, 0.12));
}

h1 {
  margin-top: 20px;
  font-size: clamp(36px, 3.5vw, 52px);
  font-weight: 600;
  line-height: 1.18;
  letter-spacing: -0.02em;
}

h1 span {
  color: transparent;
  background: linear-gradient(100deg, #f0d9a8 0%, #e3c07b 45%, #f5e7c8 100%);
  -webkit-background-clip: text;
  background-clip: text;
}

.lede {
  max-width: 460px;
  margin-top: 20px;
  font-size: 14px;
  line-height: 1.85;
  color: rgba(226, 232, 240, 0.6);
}

.features {
  display: grid;
  max-width: 460px;
  margin-top: 28px;
  gap: 10px;
}

.feature {
  display: flex;
  align-items: center;
  gap: 13px;
  padding: 10px 14px;
  border: 1px solid rgba(255, 255, 255, 0.07);
  border-radius: 13px;
  background: rgba(255, 255, 255, 0.03);
  transition:
    transform 0.25s ease,
    border-color 0.25s ease,
    background 0.25s ease;
}

.feature:hover {
  border-color: rgba(200, 163, 90, 0.28);
  background: rgba(200, 163, 90, 0.06);
  transform: translateX(3px);
}

.feature__icon {
  display: grid;
  flex: none;
  place-items: center;
  width: 34px;
  height: 34px;
  font-size: 17px;
  color: #e3c07b;
  border: 1px solid rgba(200, 163, 90, 0.18);
  border-radius: 10px;
  background: rgba(200, 163, 90, 0.08);
}

.feature__text {
  display: flex;
  flex-direction: column;
  line-height: 1.35;
}

.feature__text strong {
  font-size: 13px;
  font-weight: 550;
  color: rgba(248, 250, 252, 0.92);
}

.feature__text small {
  margin-top: 2px;
  font-size: 11.5px;
  color: rgba(203, 213, 225, 0.44);
}

.preview-card {
  max-width: 460px;
  margin-top: 24px;
  padding: 15px 18px 14px;
  border: 1px solid rgba(200, 163, 90, 0.2);
  border-radius: 16px;
  background: linear-gradient(135deg, rgba(200, 163, 90, 0.1), rgba(255, 255, 255, 0.03));
  box-shadow: 0 26px 60px -34px rgba(2, 6, 23, 0.95);
  backdrop-filter: blur(14px);
}

.preview-card__head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  font-size: 11px;
  letter-spacing: 0.06em;
  color: rgba(226, 232, 240, 0.56);
}

.preview-card__badge {
  padding: 2px 7px;
  font-size: 8px;
  letter-spacing: 0.16em;
  color: rgba(240, 217, 168, 0.8);
  border: 1px solid rgba(200, 163, 90, 0.28);
  border-radius: 999px;
}

.preview-card__stats {
  display: flex;
  margin-top: 12px;
  gap: 26px;
}

.preview-card__stats div {
  display: flex;
  flex-direction: column;
}

.preview-card__stats strong {
  font-size: 18px;
  font-weight: 600;
  letter-spacing: -0.01em;
  color: #f8fafc;
}

.preview-card__stats span {
  margin-top: 1px;
  font-size: 10px;
  color: rgba(203, 213, 225, 0.45);
}

.preview-card__chart {
  display: flex;
  align-items: flex-end;
  height: 36px;
  margin-top: 12px;
  gap: 5px;
}

.preview-card__chart span {
  flex: 1;
  min-height: 6px;
  border-radius: 3px 3px 1px 1px;
  background: linear-gradient(to top, rgba(200, 163, 90, 0.14), rgba(200, 163, 90, 0.7));
}

.preview-card__chart span:nth-child(2n) {
  background: linear-gradient(to top, rgba(96, 165, 250, 0.12), rgba(96, 165, 250, 0.6));
}

.brand-panel__footer {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  font-size: 10.5px;
  color: rgba(203, 213, 225, 0.34);
}

.brand-panel__status {
  display: inline-flex;
  align-items: center;
  gap: 6px;
}

.brand-panel__status i {
  width: 5px;
  height: 5px;
  border-radius: 50%;
  background: #34d399;
  box-shadow: 0 0 0 3px rgba(52, 211, 153, 0.13);
}

/* -------------------- 右侧登录区 -------------------- */
.form-panel {
  position: relative;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: clamp(28px, 4.6vw, 64px);
  background:
    radial-gradient(720px 480px at 100% 0%, #eef4ff 0%, transparent 64%),
    radial-gradient(560px 460px at 0% 100%, #f6f2e9 0%, transparent 62%),
    #fbfcff;
}

.form-panel__top {
  position: absolute;
  top: clamp(22px, 3.4vw, 38px);
  right: clamp(24px, 3.8vw, 48px);
  display: flex;
  align-items: center;
  gap: 4px;
  font-size: 12px;
  color: #94a3b8;
}

.form-panel__top :deep(.el-button) {
  font-size: 12px;
  font-weight: 500;
}

.form-panel__brand {
  display: none;
  width: 100%;
  max-width: 408px;
  margin-bottom: 26px;
}

.form-panel__brand :deep(.brand-logo) {
  color: #0b1b3a;
}

.form-panel__brand :deep(.brand-logo__text span) {
  color: #94a3b8;
}

.login-card {
  width: 100%;
  max-width: 408px;
  padding: clamp(28px, 3.4vw, 42px);
  border: 1px solid rgba(226, 232, 240, 0.9);
  border-radius: 24px;
  background: rgba(255, 255, 255, 0.9);
  box-shadow:
    0 36px 90px -56px rgba(11, 27, 58, 0.5),
    0 2px 8px rgba(11, 27, 58, 0.035);
  backdrop-filter: blur(12px);
  animation: rise 0.6s 0.05s both;
}

.login-card__eyebrow {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  font-size: 9px;
  font-weight: 600;
  letter-spacing: 0.24em;
  color: #1d4ed8;
}

.login-card__eyebrow i {
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background: linear-gradient(135deg, #e3c07b, #c8a35a);
  box-shadow: 0 0 0 4px rgba(200, 163, 90, 0.14);
}

.login-card h2 {
  margin-top: 16px;
  font-size: 30px;
  font-weight: 650;
  line-height: 1.2;
  letter-spacing: -0.025em;
  color: #0b1b3a;
}

.login-card__sub {
  margin-top: 9px;
  margin-bottom: 28px;
  font-size: 13px;
  color: #8492a6;
}

.login-form :deep(.el-form-item) {
  margin-bottom: 17px;
}

.login-form :deep(.el-form-item__error) {
  padding-top: 4px;
  font-size: 11px;
}

.login-form :deep(.el-input__wrapper) {
  min-height: 50px;
  padding: 0 16px;
  border-radius: 12px;
  background: #f5f8fd;
  box-shadow: 0 0 0 1px transparent;
  transition:
    background 0.2s ease,
    box-shadow 0.2s ease;
}

.login-form :deep(.el-input__wrapper:hover) {
  background: #f1f6ff;
}

.login-form :deep(.el-input__wrapper.is-focus) {
  background: #fff;
  box-shadow:
    0 0 0 1.5px rgba(29, 78, 216, 0.55),
    0 8px 20px -14px rgba(29, 78, 216, 0.55);
}

.login-form :deep(.el-form-item.is-error .el-input__wrapper) {
  background: #fff;
  box-shadow: 0 0 0 1.5px rgba(239, 68, 68, 0.5);
}

.login-form :deep(.el-input__inner) {
  height: 48px;
  font-size: 14px;
  color: #0b1b3a;
}

.login-form :deep(.el-input__inner::placeholder) {
  font-size: 13px;
  color: #a3b0c2;
}

.login-form :deep(.el-input__prefix-inner) {
  font-size: 17px;
  color: #94a3b8;
}

.login-form :deep(.el-input__wrapper.is-focus .el-input__prefix-inner) {
  color: #1d4ed8;
}

.login-form__meta {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin: 3px 0 22px;
}

.login-form__meta :deep(.el-checkbox__label) {
  font-size: 12.5px;
  color: #64748b;
}

.login-form__meta :deep(.el-checkbox__input.is-checked .el-checkbox__inner) {
  background-color: #1d4ed8;
  border-color: #1d4ed8;
}

.login-form__meta :deep(.el-button.is-link) {
  font-size: 12.5px;
}

.login-submit {
  width: 100%;
  height: 50px;
  font-size: 14.5px;
  font-weight: 600;
  letter-spacing: 0.22em;
  color: #fff;
  border: none;
  border-radius: 12px;
  background: linear-gradient(118deg, #1d4ed8 0%, #1e3a8a 92%);
  box-shadow: 0 18px 32px -18px rgba(29, 78, 216, 0.9);
  transition:
    transform 0.2s ease,
    box-shadow 0.2s ease,
    filter 0.2s ease;
}

.login-submit:hover {
  color: #fff;
  background: linear-gradient(118deg, #2559e8 0%, #24459a 92%);
  box-shadow: 0 22px 38px -18px rgba(29, 78, 216, 0.95);
  filter: brightness(1.02);
  transform: translateY(-1px);
}

.login-submit:active {
  transform: translateY(0);
}

.login-submit.is-loading {
  opacity: 0.86;
}

.demo-hint {
  display: flex;
  align-items: center;
  gap: 7px;
  margin-top: 18px;
  padding: 9px 11px;
  font-size: 11.5px;
  color: #5b6b82;
  border: 1px dashed #d8e3f8;
  border-radius: 11px;
  background: #f3f8ff;
}

.demo-hint .el-icon {
  flex: none;
  font-size: 14px;
  color: #1d4ed8;
}

.demo-hint code {
  padding: 1px 5px;
  font-family: 'SFMono-Regular', Consolas, 'Liberation Mono', monospace;
  font-size: 11px;
  color: #1e3a8a;
  border-radius: 4px;
  background: #e4efff;
}

.demo-hint :deep(.el-button) {
  margin-left: auto;
  padding: 0;
  font-size: 11.5px;
  white-space: nowrap;
}

.login-card__divider {
  display: flex;
  align-items: center;
  gap: 10px;
  margin: 22px 0 13px;
  font-size: 10px;
  color: #a3b0c2;
}

.login-card__divider::before,
.login-card__divider::after {
  flex: 1;
  height: 1px;
  background: #eaeff7;
  content: '';
}

.login-card__notice {
  font-size: 10.5px;
  line-height: 1.75;
  color: #9aa7b8;
  text-align: center;
}

.login-card__notice span {
  color: #6b7c93;
}

.form-panel__footer {
  position: absolute;
  bottom: 22px;
  font-size: 10.5px;
  letter-spacing: 0.02em;
  color: #a7b2c2;
}

/* -------------------- 入场动画 -------------------- */
.brand-panel__body > * {
  animation: rise 0.7s both;
}

.brand-panel__body > :nth-child(1) {
  animation-delay: 0.02s;
}

.brand-panel__body > :nth-child(2) {
  animation-delay: 0.08s;
}

.brand-panel__body > :nth-child(3) {
  animation-delay: 0.14s;
}

.brand-panel__body > :nth-child(4) {
  animation-delay: 0.2s;
}

.brand-panel__body > :nth-child(5) {
  animation-delay: 0.26s;
}

@keyframes rise {
  from {
    opacity: 0;
    transform: translateY(14px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

@keyframes drift {
  0%,
  100% {
    transform: translate3d(0, 0, 0) scale(1);
  }
  50% {
    transform: translate3d(0, -18px, 0) scale(1.04);
  }
}

/* -------------------- 响应式 -------------------- */
@media (max-width: 1180px) {
  .login-page {
    grid-template-columns: minmax(0, 1fr) minmax(430px, 0.9fr);
  }

  .preview-card {
    display: none;
  }
}

@media (max-width: 980px) {
  .login-page {
    grid-template-columns: 1fr;
  }

  .brand-panel {
    display: none;
  }

  .form-panel {
    min-height: 100vh;
    padding: 84px 28px 64px;
  }

  .form-panel__brand {
    display: flex;
  }

  .form-panel__top {
    top: 24px;
    right: 28px;
  }

  .form-panel__footer {
    bottom: 20px;
  }
}

@media (max-width: 560px) {
  .form-panel {
    justify-content: flex-start;
    padding: 72px 20px 56px;
  }

  .login-card {
    padding: 28px 22px;
    border-radius: 20px;
  }

  .login-card h2 {
    font-size: 27px;
  }

  .form-panel__top {
    display: none;
  }

  .form-panel__brand {
    margin-bottom: 22px;
  }

  .form-panel__footer {
    position: static;
    margin-top: 28px;
    text-align: center;
  }
}

@media (max-height: 940px) and (min-width: 981px) {
  .brand-panel__body {
    padding: 34px 0;
  }

  .preview-card {
    display: none;
  }

  h1 {
    font-size: clamp(34px, 3.2vw, 44px);
  }

  .features {
    margin-top: 24px;
  }
}
</style>
