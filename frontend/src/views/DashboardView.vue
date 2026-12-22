<script setup>
import { computed, onMounted, reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import {
  ArrowRight,
  Avatar,
  Coin,
  Medal,
  Refresh,
  Setting,
  TrendCharts,
  User,
  Wallet,
} from '@element-plus/icons-vue'

import { fetchClients, fetchClientStats } from '@/api/client'
import { useUserStore } from '@/stores/user'
import { formatAum, riskTagType } from '@/utils/format'

const router = useRouter()
const userStore = useUserStore()

const stats = reactive({
  total: 0,
  total_aum: 0,
  manager_count: 0,
  vip_count: 0,
})
const statsLoaded = ref(false)
const clients = ref([])
const loadingClients = ref(true)

const now = new Date()
const weekdayNames = ['星期日', '星期一', '星期二', '星期三', '星期四', '星期五', '星期六']
const today = `${now.getFullYear()} 年 ${now.getMonth() + 1} 月 ${now.getDate()} 日 ${weekdayNames[now.getDay()]}`

const greeting = computed(() => {
  const hour = new Date().getHours()
  if (hour < 6) return '夜深了'
  if (hour < 11) return '早上好'
  if (hour < 14) return '中午好'
  if (hour < 18) return '下午好'
  return '晚上好'
})

const statCards = computed(() => [
  {
    label: '客户总数',
    value: statsLoaded.value ? stats.total : '—',
    unit: '人',
    icon: User,
    tone: 'blue',
    hint: '全部客户档案',
  },
  {
    label: 'AUM 总额',
    value: statsLoaded.value ? formatAum(stats.total_aum) : '—',
    unit: '',
    icon: Coin,
    tone: 'gold',
    hint: '管理资产规模',
  },
  {
    label: '客户经理',
    value: statsLoaded.value ? stats.manager_count : '—',
    unit: '人',
    icon: Avatar,
    tone: 'indigo',
    hint: '负责客户维护',
  },
  {
    label: '高净值客户',
    value: statsLoaded.value ? stats.vip_count : '—',
    unit: '人',
    icon: Medal,
    tone: 'amber',
    hint: 'AUM ≥ 1000 万',
  },
])

const quickActions = [
  { title: '客户管理', desc: '查看与维护客户档案', icon: User, tone: 'blue', path: '/clients' },
  { title: '产品管理', desc: '金融产品与配置', icon: Wallet, tone: 'indigo', path: '/products' },
  { title: '资产分析', desc: 'AUM 结构与趋势', icon: TrendCharts, tone: 'green', path: '' },
  { title: '系统设置', desc: '账号、权限与参数', icon: Setting, tone: 'amber', path: '' },
]

function avatarTone(index) {
  return ['blue', 'indigo', 'green', 'amber'][index % 4]
}

function handleAction(action) {
  if (action.path) {
    router.push(action.path)
    return
  }
  ElMessage.info('该模块正在建设中，敬请期待')
}

async function loadStats() {
  try {
    const data = await fetchClientStats()
    Object.assign(stats, data || {})
    statsLoaded.value = true
  } catch {
    statsLoaded.value = false
  }
}

async function loadClients() {
  loadingClients.value = true
  try {
    const data = await fetchClients({ page: 1, page_size: 6 })
    clients.value = data?.items || []
  } catch {
    clients.value = []
  } finally {
    loadingClients.value = false
  }
}

function refreshAll() {
  loadStats()
  loadClients()
}

onMounted(refreshAll)
</script>

<template>
  <div class="dashboard">
    <section class="hero">
      <div class="hero__content">
        <span class="hero__badge"><i></i>2026 年度 · 客户经营</span>
        <h1>{{ greeting }}，{{ userStore.displayName }}</h1>
        <p>
          今天是 {{ today }}。当前系统共管理
          <strong>{{ statsLoaded ? stats.total : '—' }}</strong>
          位客户，AUM 总额
          <strong>{{ statsLoaded ? formatAum(stats.total_aum) : '—' }}</strong>。
        </p>
        <div class="hero__actions">
          <el-button type="primary" @click="router.push('/clients')">
            查看客户档案
            <el-icon class="el-icon--right"><ArrowRight /></el-icon>
          </el-button>
          <el-button class="hero__refresh" @click="refreshAll">
            <el-icon><Refresh /></el-icon>
            刷新数据
          </el-button>
        </div>
      </div>

      <div class="hero__art" aria-hidden="true">
        <span class="orbit orbit--outer"></span>
        <span class="orbit orbit--inner"></span>
        <span class="art-core"><el-icon :size="38"><Coin /></el-icon></span>
        <span class="float-chip float-chip--one">
          <strong>{{ statsLoaded ? stats.vip_count : '—' }}</strong>
          <small>高净值客户</small>
        </span>
        <span class="float-chip float-chip--two">
          <strong>{{ statsLoaded ? stats.manager_count : '—' }}</strong>
          <small>客户经理</small>
        </span>
      </div>
    </section>

    <section class="stat-grid" aria-label="数据概览">
      <article v-for="card in statCards" :key="card.label" class="stat-card">
        <span class="stat-card__icon" :class="`tone-${card.tone}`">
          <el-icon><component :is="card.icon" /></el-icon>
        </span>
        <div class="stat-card__body">
          <span class="stat-card__label">{{ card.label }}</span>
          <p class="stat-card__value">
            {{ card.value }}<small v-if="card.unit">{{ card.unit }}</small>
          </p>
          <span class="stat-card__hint">{{ card.hint }}</span>
        </div>
      </article>
    </section>

    <div class="content-grid">
      <section class="panel">
        <header class="panel__head">
          <div>
            <h2>重点客户</h2>
            <p>按 AUM 从高到低排列</p>
          </div>
          <el-button link type="primary" @click="router.push('/clients')">
            查看全部
            <el-icon class="el-icon--right"><ArrowRight /></el-icon>
          </el-button>
        </header>

        <div v-if="loadingClients" class="skeleton-list" aria-hidden="true">
          <div v-for="index in 5" :key="index" class="skeleton-row">
            <span class="skeleton skeleton--avatar"></span>
            <span class="skeleton skeleton--name"></span>
            <span class="skeleton skeleton--tag"></span>
            <span class="skeleton skeleton--amount"></span>
          </div>
        </div>

        <ul v-else-if="clients.length" class="client-list">
          <li v-for="(client, index) in clients" :key="client.id" class="client-row">
            <span class="client-row__avatar" :class="`tone-${avatarTone(index)}`">
              {{ client.name.slice(0, 1) }}
            </span>
            <div class="client-row__main">
              <strong>{{ client.name }}</strong>
              <span>{{ client.client_no }}</span>
            </div>
            <span class="client-row__manager">{{ client.manager }}</span>
            <el-tag :type="riskTagType(client.risk_level)" size="small" effect="light" round>
              {{ client.risk_level }}
            </el-tag>
            <span class="client-row__aum">{{ formatAum(client.aum) }}</span>
          </li>
        </ul>

        <el-empty v-else description="暂无客户数据" :image-size="88" />
      </section>

      <aside class="side-column">
        <section class="panel">
          <header class="panel__head">
            <div>
              <h2>快捷操作</h2>
              <p>常用功能一键直达</p>
            </div>
          </header>
          <div class="action-grid">
            <button
              v-for="action in quickActions"
              :key="action.title"
              class="action-card"
              type="button"
              @click="handleAction(action)"
            >
              <span class="action-card__icon" :class="`tone-${action.tone}`">
                <el-icon><component :is="action.icon" /></el-icon>
              </span>
              <strong>{{ action.title }}</strong>
              <small>{{ action.desc }}</small>
            </button>
          </div>
        </section>

        <section class="notice-card">
          <span class="notice-card__icon"><el-icon><Medal /></el-icon></span>
          <div>
            <strong>合规提示</strong>
            <p>向客户推荐产品前，请确认风险评级与产品风险等级相匹配，并完成双录留痕。</p>
          </div>
        </section>

        <section class="notice-card notice-card--lock">
          <span class="notice-card__icon"><el-icon><Setting /></el-icon></span>
          <div>
            <strong>数据安全</strong>
            <p>客户信息仅向已登录用户开放，请勿截图外传，离开工位时及时退出系统。</p>
          </div>
        </section>
      </aside>
    </div>
  </div>
</template>

<style scoped>
.dashboard {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

/* -------------------- Hero -------------------- */
.hero {
  position: relative;
  display: flex;
  overflow: hidden;
  align-items: center;
  justify-content: space-between;
  gap: 24px;
  padding: 34px 38px;
  color: #fff;
  border-radius: 20px;
  background:
    radial-gradient(600px 300px at 92% -20%, rgba(200, 163, 90, 0.18), transparent 68%),
    radial-gradient(480px 320px at 0% 120%, rgba(29, 78, 216, 0.32), transparent 70%),
    linear-gradient(120deg, #071427 0%, #0b1b3a 60%, #132a55 100%);
  box-shadow: 0 26px 60px -38px rgba(7, 20, 39, 0.85);
}

.hero__content {
  position: relative;
  z-index: 1;
  max-width: 660px;
}

.hero__badge {
  display: inline-flex;
  align-items: center;
  gap: 7px;
  padding: 5px 11px;
  font-size: 10.5px;
  letter-spacing: 0.08em;
  color: rgba(240, 217, 168, 0.9);
  border: 1px solid rgba(200, 163, 90, 0.26);
  border-radius: 999px;
  background: rgba(200, 163, 90, 0.08);
}

.hero__badge i {
  width: 5px;
  height: 5px;
  border-radius: 50%;
  background: #e3c07b;
  box-shadow: 0 0 0 3px rgba(200, 163, 90, 0.16);
}

.hero h1 {
  margin-top: 16px;
  font-size: clamp(24px, 2.2vw, 30px);
  font-weight: 600;
  letter-spacing: -0.02em;
}

.hero p {
  max-width: 560px;
  margin-top: 10px;
  font-size: 13px;
  line-height: 1.85;
  color: rgba(226, 232, 240, 0.62);
}

.hero p strong {
  font-weight: 600;
  color: #f0d9a8;
}

.hero__actions {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  margin-top: 22px;
}

.hero__actions :deep(.el-button) {
  height: 40px;
  padding: 0 18px;
  font-size: 12.5px;
  border-radius: 10px;
}

.hero__actions :deep(.el-button--primary) {
  border: none;
  background: linear-gradient(118deg, #c8a35a 0%, #a97c33 90%);
  box-shadow: 0 12px 26px -14px rgba(200, 163, 90, 0.9);
}

.hero__actions :deep(.el-button--primary:hover) {
  background: linear-gradient(118deg, #d8b671 0%, #b98a3e 90%);
}

.hero__actions :deep(.hero__refresh) {
  color: rgba(226, 232, 240, 0.82);
  border-color: rgba(255, 255, 255, 0.18);
  background: rgba(255, 255, 255, 0.05);
}

.hero__actions :deep(.hero__refresh:hover) {
  color: #fff;
  border-color: rgba(200, 163, 90, 0.42);
  background: rgba(200, 163, 90, 0.1);
}

.hero__art {
  position: relative;
  z-index: 1;
  display: grid;
  flex: none;
  place-items: center;
  width: 230px;
  height: 170px;
}

.orbit {
  position: absolute;
  border: 1px solid rgba(200, 163, 90, 0.18);
  border-radius: 50%;
}

.orbit--outer {
  width: 190px;
  height: 190px;
}

.orbit--inner {
  width: 130px;
  height: 130px;
  border-style: dashed;
  border-color: rgba(227, 192, 123, 0.22);
}

.art-core {
  display: grid;
  place-items: center;
  width: 84px;
  height: 84px;
  color: #f0d9a8;
  border: 1px solid rgba(200, 163, 90, 0.3);
  border-radius: 26px;
  background: linear-gradient(145deg, rgba(200, 163, 90, 0.2), rgba(29, 78, 216, 0.24));
  box-shadow:
    0 20px 44px -22px rgba(2, 6, 23, 0.9),
    inset 0 1px 0 rgba(255, 255, 255, 0.18);
  backdrop-filter: blur(8px);
}

.float-chip {
  position: absolute;
  display: flex;
  flex-direction: column;
  padding: 7px 12px;
  border: 1px solid rgba(255, 255, 255, 0.13);
  border-radius: 11px;
  background: rgba(255, 255, 255, 0.08);
  box-shadow: 0 14px 30px -22px rgba(2, 6, 23, 0.9);
  backdrop-filter: blur(10px);
}

.float-chip strong {
  font-size: 15px;
  font-weight: 600;
  line-height: 1.2;
  color: #f8fafc;
}

.float-chip small {
  font-size: 8.5px;
  letter-spacing: 0.04em;
  color: rgba(203, 213, 225, 0.55);
}

.float-chip--one {
  top: 7px;
  right: 0;
  animation: float 5s ease-in-out infinite;
}

.float-chip--two {
  bottom: 4px;
  left: 0;
  animation: float 6s ease-in-out infinite reverse;
}

@keyframes float {
  0%,
  100% {
    transform: translateY(0);
  }
  50% {
    transform: translateY(-7px);
  }
}

/* -------------------- 统计卡 -------------------- */
.stat-grid {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 16px;
}

.stat-card {
  position: relative;
  display: flex;
  overflow: hidden;
  align-items: flex-start;
  gap: 14px;
  padding: 20px;
  border: 1px solid #edf1f7;
  border-radius: 16px;
  background: #fff;
  box-shadow: 0 12px 32px -30px rgba(15, 23, 42, 0.4);
  transition:
    transform 0.22s ease,
    box-shadow 0.22s ease;
}

.stat-card:hover {
  box-shadow: 0 20px 40px -32px rgba(15, 23, 42, 0.4);
  transform: translateY(-2px);
}

.stat-card__icon {
  display: grid;
  flex: none;
  place-items: center;
  width: 42px;
  height: 42px;
  font-size: 19px;
  border-radius: 12px;
}

.tone-blue {
  color: #1d4ed8;
  background: #eaf1ff;
}

.tone-green {
  color: #059669;
  background: #e7f8f1;
}

.tone-indigo {
  color: #4f46e5;
  background: #eeedff;
}

.tone-amber {
  color: #d97706;
  background: #fdf3e3;
}

.tone-gold {
  color: #a97c33;
  background: #faf3e2;
}

.stat-card__body {
  display: flex;
  min-width: 0;
  flex-direction: column;
}

.stat-card__label {
  font-size: 11.5px;
  color: #8492a6;
}

.stat-card__value {
  display: flex;
  align-items: baseline;
  gap: 3px;
  margin-top: 3px;
  font-size: 23px;
  font-weight: 650;
  line-height: 1.2;
  letter-spacing: -0.02em;
  color: #0f172a;
}

.stat-card__value small {
  font-size: 10.5px;
  font-weight: 400;
  color: #a3b0c2;
}

.stat-card__hint {
  margin-top: 3px;
  overflow: hidden;
  font-size: 10.5px;
  color: #a3b0c2;
  text-overflow: ellipsis;
  white-space: nowrap;
}

/* -------------------- 内容区 -------------------- */
.content-grid {
  display: grid;
  grid-template-columns: minmax(0, 1.55fr) minmax(300px, 0.85fr);
  align-items: start;
  gap: 20px;
}

.panel {
  padding: 22px 24px;
  border: 1px solid #edf1f7;
  border-radius: 18px;
  background: #fff;
  box-shadow: 0 16px 40px -38px rgba(15, 23, 42, 0.4);
}

.panel__head {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 12px;
  margin-bottom: 14px;
}

.panel__head h2 {
  font-size: 15px;
  font-weight: 600;
  color: #0f172a;
}

.panel__head p {
  margin-top: 3px;
  font-size: 11px;
  color: #94a3b8;
}

.panel__head :deep(.el-button.is-link) {
  padding: 0;
  font-size: 11.5px;
}

.client-list {
  display: flex;
  flex-direction: column;
}

.client-row {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 11px 2px;
  border-bottom: 1px solid #f2f5fa;
}

.client-row:last-child {
  border-bottom: none;
}

.client-row__avatar {
  display: grid;
  flex: none;
  place-items: center;
  width: 34px;
  height: 34px;
  font-size: 12.5px;
  font-weight: 600;
  border-radius: 50%;
}

.client-row__main {
  display: flex;
  min-width: 0;
  flex: 1;
  flex-direction: column;
  line-height: 1.35;
}

.client-row__main strong {
  overflow: hidden;
  font-size: 12.5px;
  font-weight: 550;
  color: #1f2937;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.client-row__main span {
  margin-top: 1px;
  font-family: 'SFMono-Regular', Consolas, monospace;
  font-size: 10px;
  color: #a3b0c2;
}

.client-row__manager {
  overflow: hidden;
  max-width: 72px;
  font-size: 11px;
  color: #64748b;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.client-row :deep(.el-tag) {
  flex: none;
  padding: 0 9px;
  font-size: 10px;
  border: none;
}

.client-row__aum {
  flex: none;
  width: 84px;
  font-size: 11.5px;
  font-weight: 550;
  color: #1e3a8a;
  text-align: right;
}

.skeleton-list {
  display: flex;
  flex-direction: column;
  gap: 17px;
  padding: 8px 2px;
}

.skeleton-row {
  display: flex;
  align-items: center;
  gap: 12px;
}

.skeleton {
  display: block;
  height: 12px;
  border-radius: 6px;
  background: linear-gradient(90deg, #f1f5f9 25%, #e9eef6 37%, #f1f5f9 63%);
  background-size: 400% 100%;
  animation: shimmer 1.4s ease infinite;
}

.skeleton--avatar {
  width: 34px;
  height: 34px;
  border-radius: 50%;
}

.skeleton--name {
  width: 96px;
}

.skeleton--tag {
  width: 48px;
  margin-left: auto;
}

.skeleton--amount {
  width: 72px;
}

@keyframes shimmer {
  0% {
    background-position: 100% 50%;
  }
  100% {
    background-position: 0 50%;
  }
}

.panel :deep(.el-empty) {
  padding: 28px 0;
}

.panel :deep(.el-empty__description p) {
  font-size: 11.5px;
  color: #a3b0c2;
}

/* -------------------- 右侧 -------------------- */
.side-column {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.action-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 10px;
}

.action-card {
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  padding: 13px;
  text-align: left;
  cursor: pointer;
  border: 1px solid #f0f3f9;
  border-radius: 12px;
  background: #fbfcfe;
  transition:
    border-color 0.2s ease,
    background 0.2s ease,
    transform 0.2s ease;
}

.action-card:hover {
  border-color: #dbe6fb;
  background: #f6f9ff;
  transform: translateY(-1px);
}

.action-card__icon {
  display: grid;
  place-items: center;
  width: 30px;
  height: 30px;
  margin-bottom: 9px;
  font-size: 14px;
  border-radius: 9px;
}

.action-card strong {
  font-size: 11.5px;
  font-weight: 550;
  color: #334155;
}

.action-card small {
  margin-top: 2px;
  font-size: 9.5px;
  line-height: 1.5;
  color: #a3b0c2;
}

.notice-card {
  display: flex;
  gap: 11px;
  padding: 15px 17px;
  border: 1px solid #eef3ff;
  border-radius: 14px;
  background: linear-gradient(140deg, #f5f9ff 0%, #fbfdff 100%);
}

.notice-card--lock {
  border-color: #eef1f7;
  background: #fbfcfe;
}

.notice-card__icon {
  display: grid;
  flex: none;
  place-items: center;
  width: 30px;
  height: 30px;
  font-size: 14px;
  color: #1d4ed8;
  border-radius: 9px;
  background: #e8f1ff;
}

.notice-card--lock .notice-card__icon {
  color: #64748b;
  background: #f0f3f9;
}

.notice-card strong {
  font-size: 11.5px;
  font-weight: 600;
  color: #334155;
}

.notice-card p {
  margin-top: 3px;
  font-size: 10.5px;
  line-height: 1.7;
  color: #94a3b8;
}

/* -------------------- 响应式 -------------------- */
@media (max-width: 1200px) {
  .stat-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }

  .content-grid {
    grid-template-columns: 1fr;
  }

  .side-column {
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    align-items: start;
  }

  .side-column .panel {
    grid-row: span 2;
  }
}

@media (max-width: 900px) {
  .hero {
    padding: 26px 24px;
  }

  .hero__art {
    display: none;
  }
}

@media (max-width: 640px) {
  .stat-grid {
    grid-template-columns: 1fr;
  }

  .side-column {
    display: flex;
  }

  .hero h1 {
    font-size: 22px;
  }

  .hero__actions :deep(.el-button) {
    flex: 1;
  }

  .client-row__manager {
    display: none;
  }

  .client-row__aum {
    width: 72px;
  }
}
</style>
