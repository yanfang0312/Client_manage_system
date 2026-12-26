<script setup>
import { computed, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import {
  ArrowDown,
  Avatar,
  Bell,
  Expand,
  Fold,
  Odometer,
  SwitchButton,
  TrendCharts,
  User,
  Wallet,
} from '@element-plus/icons-vue'

import BrandLogo from '@/components/BrandLogo.vue'
import { useUserStore } from '@/stores/user'

const route = useRoute()
const router = useRouter()
const userStore = useUserStore()

// 顶部独立菜单
const topMenuItems = [
  { path: '/dashboard', title: '工作台', icon: Odometer },
]

// 侧边栏分组菜单
const menuGroups = [
  {
    label: '客户经营',
    items: [
      { path: '/clients', title: '客户管理', icon: User },
      { path: '/products', title: '产品管理', icon: Wallet },
    ],
  },
  {
    label: '团队管理',
    items: [
      { path: '/managers', title: '客户经理', icon: Avatar },
    ],
  },
]

const isMobile = ref(false)
const collapsed = ref(false)
const mobileOpen = ref(false)

// 响应式侧边栏：窄屏切换为抽屉式导航
const mediaQuery = window.matchMedia('(max-width: 900px)')

const isCollapsed = computed(() => !isMobile.value && collapsed.value)
const activePath = computed(() => route.meta.activeMenu || route.path)

const weekdayNames = ['星期日', '星期一', '星期二', '星期三', '星期四', '星期五', '星期六']
const now = new Date()
const today = `${now.getMonth() + 1}月${now.getDate()}日 ${weekdayNames[now.getDay()]}`

function syncViewport() {
  isMobile.value = mediaQuery.matches
  if (!isMobile.value) {
    mobileOpen.value = false
  }
}

function toggleSidebar() {
  if (isMobile.value) {
    mobileOpen.value = !mobileOpen.value
  } else {
    collapsed.value = !collapsed.value
  }
}

async function handleCommand(command) {
  if (command === 'profile') {
    ElMessage.info('个人资料模块即将上线')
    return
  }

  if (command === 'logout') {
    try {
      await ElMessageBox.confirm('退出后需要重新登录才能继续使用系统。', '确定退出登录？', {
        confirmButtonText: '退出登录',
        cancelButtonText: '再想想',
        type: 'warning',
      })
    } catch {
      return
    }

    await userStore.logout()
    ElMessage.success('已安全退出')
    router.replace({ name: 'Login' })
  }
}

watch(
  () => route.fullPath,
  () => {
    mobileOpen.value = false
  },
)

onMounted(() => {
  syncViewport()
  mediaQuery.addEventListener('change', syncViewport)
})

onBeforeUnmount(() => {
  mediaQuery.removeEventListener('change', syncViewport)
})
</script>

<template>
  <div class="app-shell" :class="{ 'is-collapsed': isCollapsed, 'is-mobile-open': mobileOpen }">
    <aside class="sidebar" :class="{ 'is-open': mobileOpen }">
      <div class="sidebar__brand">
        <BrandLogo :collapsed="isCollapsed" />
      </div>

      <nav class="sidebar__nav" aria-label="主导航">
        <el-menu
          class="side-menu"
          :default-active="activePath"
          :collapse="isCollapsed"
          :collapse-transition="false"
          router
        >
          <el-menu-item v-for="item in topMenuItems" :key="item.path" :index="item.path">
            <el-icon><component :is="item.icon" /></el-icon>
            <template #title>{{ item.title }}</template>
          </el-menu-item>
        </el-menu>

        <template v-for="group in menuGroups" :key="group.label">
          <p v-if="!isCollapsed" class="sidebar__label">{{ group.label }}</p>
          <el-menu
            class="side-menu"
            :default-active="activePath"
            :collapse="isCollapsed"
            :collapse-transition="false"
            router
          >
            <el-menu-item v-for="item in group.items" :key="item.path" :index="item.path">
              <el-icon><component :is="item.icon" /></el-icon>
              <template #title>{{ item.title }}</template>
            </el-menu-item>
          </el-menu>
        </template>
      </nav>

      <div class="sidebar__footer">
        <div v-if="!isCollapsed" class="sidebar__tip">
          <span class="sidebar__tip-icon"><el-icon><TrendCharts /></el-icon></span>
          <div class="sidebar__tip-text">
            <strong>数据实时同步</strong>
            <small>AUM 与客户档案</small>
          </div>
        </div>
        <p v-if="!isCollapsed" class="sidebar__version">v1.0.0 · 财富管理版</p>
      </div>
    </aside>

    <div v-if="isMobile && mobileOpen" class="sidebar-mask" @click="mobileOpen = false"></div>

    <div class="app-main">
      <header class="topbar">
        <div class="topbar__left">
          <button class="icon-btn" type="button" aria-label="切换侧边栏" @click="toggleSidebar">
            <el-icon><component :is="isCollapsed ? Expand : Fold" /></el-icon>
          </button>
          <el-breadcrumb separator="/">
            <el-breadcrumb-item :to="{ path: '/dashboard' }">首页</el-breadcrumb-item>
            <el-breadcrumb-item>{{ route.meta.title }}</el-breadcrumb-item>
          </el-breadcrumb>
        </div>

        <div class="topbar__right">
          <span class="topbar__date">{{ today }}</span>
          <button class="icon-btn notification" type="button" aria-label="通知">
            <el-icon><Bell /></el-icon>
            <span class="notification__dot"></span>
          </button>

          <el-dropdown trigger="click" @command="handleCommand">
            <button class="profile" type="button">
              <span class="profile__avatar">{{ userStore.avatarText }}</span>
              <span class="profile__meta">
                <strong>{{ userStore.displayName }}</strong>
                <small>{{ userStore.roleLabel }}</small>
              </span>
              <el-icon class="profile__arrow"><ArrowDown /></el-icon>
            </button>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item command="profile" :icon="User">个人资料</el-dropdown-item>
                <el-dropdown-item command="logout" :icon="SwitchButton" divided>退出登录</el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
        </div>
      </header>

      <main class="page-container">
        <router-view v-slot="{ Component }">
          <transition name="page-fade" mode="out-in">
            <component :is="Component" :key="route.path" />
          </transition>
        </router-view>
      </main>

      <footer class="app-footer">© 2026 恒信银行客户管理系统 · 专业 · 稳健 · 可信赖</footer>
    </div>
  </div>
</template>

<style scoped>
.app-shell {
  min-height: 100vh;
}

.sidebar {
  position: fixed;
  top: 0;
  bottom: 0;
  left: 0;
  z-index: 30;
  display: flex;
  width: 248px;
  flex-direction: column;
  overflow: hidden;
  color: #fff;
  background:
    radial-gradient(320px 260px at 110% -4%, rgba(200, 163, 90, 0.12), transparent 70%),
    linear-gradient(180deg, #071427 0%, #0b1b3a 55%, #091729 100%);
  transition: width 0.24s ease;
}

.sidebar::after {
  position: absolute;
  right: 0;
  bottom: 0;
  left: 0;
  height: 220px;
  background: radial-gradient(240px 180px at 10% 100%, rgba(29, 78, 216, 0.2), transparent 72%);
  content: '';
  pointer-events: none;
}

.sidebar__brand {
  display: flex;
  align-items: center;
  height: 74px;
  padding: 0 22px;
  border-bottom: 1px solid rgba(255, 255, 255, 0.06);
}

.is-collapsed .sidebar__brand {
  padding: 0;
  justify-content: center;
}

.sidebar__nav {
  position: relative;
  z-index: 1;
  flex: 1;
  padding-top: 18px;
}

.sidebar__label {
  padding: 0 26px 10px;
  font-size: 9.5px;
  font-weight: 500;
  letter-spacing: 0.22em;
  color: rgba(148, 163, 184, 0.5);
}

.side-menu + .sidebar__label {
  padding-top: 18px;
}

.side-menu + .side-menu {
  margin-top: 8px;
}

.side-menu {
  border-right: none;
  background: transparent;
}

.side-menu.el-menu--collapse {
  width: 100%;
}

.side-menu :deep(.el-menu-item) {
  position: relative;
  height: 44px;
  margin: 5px 12px;
  padding: 0 14px !important;
  font-size: 13px;
  font-weight: 450;
  color: rgba(203, 213, 225, 0.62);
  border-radius: 10px;
  transition:
    background 0.2s ease,
    color 0.2s ease;
}

.side-menu :deep(.el-menu-item .el-icon) {
  margin-right: 12px;
  font-size: 18px;
  color: rgba(148, 163, 184, 0.72);
  transition: color 0.2s ease;
}

.side-menu :deep(.el-menu-item:hover) {
  color: #fff;
  background: rgba(255, 255, 255, 0.055);
}

.side-menu :deep(.el-menu-item:hover .el-icon) {
  color: #f0d9a8;
}

.side-menu :deep(.el-menu-item.is-active) {
  color: #fff;
  background: linear-gradient(90deg, rgba(200, 163, 90, 0.18), rgba(29, 78, 216, 0.22));
  box-shadow: inset 0 0 0 1px rgba(200, 163, 90, 0.16);
}

.side-menu :deep(.el-menu-item.is-active .el-icon) {
  color: #e3c07b;
}

.side-menu :deep(.el-menu-item.is-active)::before {
  position: absolute;
  left: -12px;
  width: 3px;
  height: 18px;
  border-radius: 0 3px 3px 0;
  background: linear-gradient(to bottom, #f0d9a8, #c8a35a);
  content: '';
}

.is-collapsed .side-menu :deep(.el-menu-item) {
  justify-content: center;
  padding: 0 !important;
}

.is-collapsed .side-menu :deep(.el-menu-item .el-icon) {
  margin-right: 0;
}

.sidebar__footer {
  position: relative;
  z-index: 1;
  padding: 16px;
}

.sidebar__tip {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 11px 12px;
  border: 1px solid rgba(200, 163, 90, 0.14);
  border-radius: 12px;
  background: rgba(200, 163, 90, 0.05);
}

.sidebar__tip-icon {
  display: grid;
  flex: none;
  place-items: center;
  width: 28px;
  height: 28px;
  font-size: 14px;
  color: #e3c07b;
  border-radius: 8px;
  background: rgba(200, 163, 90, 0.12);
}

.sidebar__tip-text {
  display: flex;
  min-width: 0;
  flex-direction: column;
  line-height: 1.4;
}

.sidebar__tip-text strong {
  font-size: 11px;
  font-weight: 500;
  color: rgba(241, 245, 249, 0.86);
  white-space: nowrap;
}

.sidebar__tip-text small {
  font-size: 9.5px;
  color: rgba(148, 163, 184, 0.62);
  white-space: nowrap;
}

.sidebar__version {
  margin-top: 12px;
  font-size: 9.5px;
  letter-spacing: 0.08em;
  color: rgba(148, 163, 184, 0.32);
  text-align: center;
}

.app-main {
  display: flex;
  min-height: 100vh;
  flex-direction: column;
  margin-left: 248px;
  transition: margin-left 0.24s ease;
}

.is-collapsed .app-main {
  margin-left: 78px;
}

.is-collapsed .sidebar {
  width: 78px;
}

.topbar {
  position: sticky;
  top: 0;
  z-index: 20;
  display: flex;
  height: 68px;
  flex: none;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  padding: 0 28px;
  border-bottom: 1px solid #edf1f7;
  background: rgba(255, 255, 255, 0.86);
  backdrop-filter: blur(14px);
}

.topbar__left,
.topbar__right {
  display: flex;
  align-items: center;
  gap: 14px;
}

.topbar__left {
  min-width: 0;
}

.icon-btn {
  display: grid;
  place-items: center;
  width: 36px;
  height: 36px;
  padding: 0;
  font-size: 17px;
  color: #64748b;
  cursor: pointer;
  border: 1px solid transparent;
  border-radius: 10px;
  background: transparent;
  transition:
    background 0.2s ease,
    color 0.2s ease;
}

.icon-btn:hover {
  color: #1d4ed8;
  background: #f1f5fb;
}

.topbar :deep(.el-breadcrumb__inner) {
  font-size: 12.5px;
  font-weight: 400;
  color: #94a3b8;
}

.topbar :deep(.el-breadcrumb__item:last-child .el-breadcrumb__inner) {
  font-weight: 500;
  color: #334155;
}

.topbar :deep(.el-breadcrumb__separator) {
  color: #cbd5e1;
}

.topbar__date {
  font-size: 11.5px;
  color: #94a3b8;
  white-space: nowrap;
}

.notification {
  position: relative;
  color: #64748b;
}

.notification__dot {
  position: absolute;
  top: 8px;
  right: 8px;
  width: 6px;
  height: 6px;
  border: 1.5px solid #fff;
  border-radius: 50%;
  background: #f43f5e;
}

.profile {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 4px 8px 4px 4px;
  cursor: pointer;
  border: 0;
  border-radius: 12px;
  background: transparent;
  transition: background 0.2s ease;
}

.profile:hover {
  background: #f5f8fd;
}

.profile__avatar {
  display: grid;
  flex: none;
  place-items: center;
  width: 34px;
  height: 34px;
  font-size: 13px;
  font-weight: 600;
  color: #0b1b3a;
  border-radius: 50%;
  background: linear-gradient(135deg, #f0d9a8 0%, #c8a35a 70%, #a97c33 100%);
  box-shadow: 0 6px 14px -8px rgba(200, 163, 90, 0.8);
}

.profile__meta {
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  line-height: 1.3;
}

.profile__meta strong {
  font-size: 12.5px;
  font-weight: 550;
  color: #1f2937;
  white-space: nowrap;
}

.profile__meta small {
  font-size: 9.5px;
  color: #94a3b8;
  white-space: nowrap;
}

.profile__arrow {
  font-size: 11px;
  color: #a3b0c2;
}

.page-container {
  width: 100%;
  max-width: 1480px;
  flex: 1;
  margin: 0 auto;
  padding: 26px 28px 30px;
}

.app-footer {
  padding: 16px 0 22px;
  font-size: 10.5px;
  letter-spacing: 0.03em;
  color: #a7b2c2;
  text-align: center;
}

.sidebar-mask {
  position: fixed;
  inset: 0;
  z-index: 25;
  background: rgba(15, 23, 42, 0.46);
  backdrop-filter: blur(2px);
}

@media (max-width: 900px) {
  .sidebar {
    z-index: 40;
    width: 252px;
    transform: translateX(-100%);
    transition: transform 0.25s ease;
  }

  .sidebar.is-open {
    transform: translateX(0);
    box-shadow: 24px 0 60px -30px rgba(2, 6, 23, 0.6);
  }

  .app-main,
  .is-collapsed .app-main {
    margin-left: 0;
  }

  .is-collapsed .sidebar {
    width: 252px;
  }

  .topbar {
    padding: 0 16px;
  }

  .topbar__date {
    display: none;
  }

  .profile__meta,
  .profile__arrow {
    display: none;
  }

  .profile {
    padding: 4px;
  }

  .page-container {
    padding: 20px 16px 24px;
  }
}

@media (max-width: 560px) {
  .topbar :deep(.el-breadcrumb) {
    display: none;
  }

  .topbar {
    height: 62px;
  }
}
</style>
