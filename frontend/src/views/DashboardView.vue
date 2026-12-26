<script setup>
import { computed, onMounted, reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import {
  ArrowRight,
  Avatar,
  Bell,
  Coin,
  Medal,
  Refresh,
  User,
  Wallet,
} from '@element-plus/icons-vue'

import { fetchClients, fetchClientStats } from '@/api/client'
import { fetchManagerStats } from '@/api/manager'
import { fetchProductStats } from '@/api/product'
import { useUserStore } from '@/stores/user'
import { formatAum, riskTagType } from '@/utils/format'

const router = useRouter()
const userStore = useUserStore()

const clientStats = reactive({
  total: 0,
  total_aum: 0,
  manager_count: 0,
  follow_up_count: 0,
  vip_count: 0,
})
const clientStatsLoaded = ref(false)

const productStats = reactive({
  total: 0,
  on_sale_count: 0,
  high_risk_count: 0,
})
const productStatsLoaded = ref(false)

const managerStats = reactive({
  total: 0,
  active_count: 0,
  resigned_count: 0,
  disabled_count: 0,
})
const managerStatsLoaded = ref(false)

const clients = ref([])
const loadingClients = ref(true)
const refreshing = ref(false)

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

const kpiCards = computed(() => [
  {
    label: '客户总数',
    value: clientStatsLoaded.value ? clientStats.total : '—',
    unit: '人',
    icon: User,
    tone: 'blue',
    hint: '全部客户档案',
  },
  {
    label: '高净值客户',
    value: clientStatsLoaded.value ? clientStats.vip_count : '—',
    unit: '人',
    icon: Medal,
    tone: 'amber',
    hint: 'AUM ≥ 1000 万',
  },
  {
    label: '待跟进客户',
    value: clientStatsLoaded.value ? clientStats.follow_up_count : '—',
    unit: '人',
    icon: Bell,
    tone: 'indigo',
    hint: '需要持续跟进',
  },
  {
    label: 'AUM 总额',
    value: clientStatsLoaded.value ? formatAum(clientStats.total_aum) : '—',
    unit: '',
    icon: Coin,
    tone: 'gold',
    hint: '管理资产规模',
  },
])

const quickActions = [
  {
    title: '客户管理',
    desc: '查看与维护客户档案',
    icon: User,
    tone: 'blue',
    path: '/clients',
  },
  {
    title: '产品管理',
    desc: '维护金融产品目录',
    icon: Wallet,
    tone: 'green',
    path: '/products',
  },
  {
    title: '客户经理',
    desc: '管理团队与在职状态',
    icon: Avatar,
    tone: 'indigo',
    path: '/managers',
  },
]

const clientTones = ['blue', 'indigo', 'green', 'amber']

function avatarTone(index) {
  return clientTones[index % clientTones.length]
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

async function loadClientStats() {
  try {
    Object.assign(clientStats, (await fetchClientStats()) || {})
    clientStatsLoaded.value = true
  } catch {
    clientStatsLoaded.value = false
  }
}

async function loadProductStats() {
  try {
    Object.assign(productStats, (await fetchProductStats()) || {})
    productStatsLoaded.value = true
  } catch {
    productStatsLoaded.value = false
  }
}

async function loadManagerStats() {
  try {
    Object.assign(managerStats, (await fetchManagerStats()) || {})
    managerStatsLoaded.value = true
  } catch {
    managerStatsLoaded.value = false
  }
}

async function refreshAll() {
  refreshing.value = true
  await Promise.allSettled([
    loadClients(),
    loadClientStats(),
    loadProductStats(),
    loadManagerStats(),
  ])
  refreshing.value = false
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
          <strong>{{ clientStatsLoaded ? clientStats.total : '—' }}</strong>
          位客户，AUM 总额
          <strong>{{ clientStatsLoaded ? formatAum(clientStats.total_aum) : '—' }}</strong>。
        </p>
        <div class="hero__actions">
          <el-button type="primary" @click="router.push('/clients')">
            客户管理
            <el-icon class="el-icon--right"><ArrowRight /></el-icon>
          </el-button>
          <el-button class="hero__refresh" :loading="refreshing" @click="refreshAll">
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
          <strong>{{ clientStatsLoaded ? clientStats.vip_count : '—' }}</strong>
          <small>高净值客户</small>
        </span>
        <span class="float-chip float-chip--two">
          <strong>{{ clientStatsLoaded ? clientStats.follow_up_count : '—' }}</strong>
          <small>待跟进客户</small>
        </span>
      </div>
    </section>

    <section class="kpi-grid" aria-label="客户概览">
      <article v-for="card in kpiCards" :key="card.label" class="kpi-card">
        <span class="kpi-card__icon" :class="`tone-${card.tone}`">
          <el-icon><component :is="card.icon" /></el-icon>
        </span>
        <div class="kpi-card__body">
          <span class="kpi-card__label">{{ card.label }}</span>
          <p class="kpi-card__value">
            {{ card.value }}<small v-if="card.unit">{{ card.unit }}</small>
          </p>
          <span class="kpi-card__hint">{{ card.hint }}</span>
        </div>
      </article>
    </section>

    <div class="content-grid">
      <section class="panel clients-panel">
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

        <div v-loading="loadingClients" class="client-list-wrap">
          <ul v-if="clients.length" class="client-list">
            <li v-for="(client, index) in clients" :key="client.id" class="client-row">
              <span class="client-row__avatar" :class="`tone-${avatarTone(index)}`">
                {{ client.name.slice(0, 1) }}
              </span>
              <div class="client-row__main">
                <strong>{{ client.name }}</strong>
                <span>{{ client.client_no }} · {{ client.manager }}</span>
              </div>
              <el-tag :type="riskTagType(client.risk_level)" size="small" effect="light" round>
                {{ client.risk_level }}
              </el-tag>
              <span class="client-row__aum">{{ formatAum(client.aum) }}</span>
            </li>
          </ul>
          <el-empty v-else description="暂无客户数据" :image-size="88" />
        </div>
      </section>

      <section class="panel quick-panel">
        <header class="panel__head">
          <div>
            <h2>快捷入口</h2>
            <p>常用功能一键直达</p>
          </div>
        </header>

        <div class="quick-list">
          <button
            v-for="action in quickActions"
            :key="action.title"
            class="quick-action"
            type="button"
            @click="router.push(action.path)"
          >
            <span class="quick-action__icon" :class="`tone-${action.tone}`">
              <el-icon><component :is="action.icon" /></el-icon>
            </span>
            <span class="quick-action__text">
              <strong>{{ action.title }}</strong>
              <small>{{ action.desc }}</small>
            </span>
            <el-icon class="quick-action__arrow"><ArrowRight /></el-icon>
          </button>
        </div>
      </section>
    </div>

    <div class="overview-grid">
      <section class="panel overview-panel">
        <header class="panel__head">
          <div>
            <h2>产品目录</h2>
            <p>产品数量与风险分布</p>
          </div>
          <el-button link type="primary" @click="router.push('/products')">
            查看全部
            <el-icon class="el-icon--right"><ArrowRight /></el-icon>
          </el-button>
        </header>

        <div class="overview-metrics">
          <article class="overview-metric">
            <span>产品总数</span>
            <strong>{{ productStatsLoaded ? productStats.total : '—' }}</strong>
            <small>全部产品</small>
          </article>
          <article class="overview-metric overview-metric--green">
            <span>在售产品</span>
            <strong>{{ productStatsLoaded ? productStats.on_sale_count : '—' }}</strong>
            <small>当前可销售</small>
          </article>
          <article class="overview-metric overview-metric--amber">
            <span>中高风险产品</span>
            <strong>{{ productStatsLoaded ? productStats.high_risk_count : '—' }}</strong>
            <small>成长型 / 进取型</small>
          </article>
        </div>
      </section>

      <section class="panel overview-panel">
        <header class="panel__head">
          <div>
            <h2>客户经理团队</h2>
            <p>人员状态概览</p>
          </div>
          <el-button link type="primary" @click="router.push('/managers')">
            查看全部
            <el-icon class="el-icon--right"><ArrowRight /></el-icon>
          </el-button>
        </header>

        <div class="overview-metrics overview-metrics--four">
          <article class="overview-metric">
            <span>经理总数</span>
            <strong>{{ managerStatsLoaded ? managerStats.total : '—' }}</strong>
            <small>全部成员</small>
          </article>
          <article class="overview-metric overview-metric--green">
            <span>在职</span>
            <strong>{{ managerStatsLoaded ? managerStats.active_count : '—' }}</strong>
            <small>正常在职</small>
          </article>
          <article class="overview-metric overview-metric--amber">
            <span>离职</span>
            <strong>{{ managerStatsLoaded ? managerStats.resigned_count : '—' }}</strong>
            <small>已离职</small>
          </article>
          <article class="overview-metric overview-metric--muted">
            <span>停用</span>
            <strong>{{ managerStatsLoaded ? managerStats.disabled_count : '—' }}</strong>
            <small>暂停使用</small>
          </article>
        </div>
      </section>
    </div>

    <section class="notice-card">
      <span class="notice-card__icon"><el-icon><Medal /></el-icon></span>
      <div>
        <strong>合规提示</strong>
        <p>向客户推荐产品前，请确认风险评级与产品风险等级匹配，并完成双录留痕。</p>
      </div>
    </section>
  </div>
</template>

<style scoped>
.dashboard {
  display: flex;
  flex-direction: column;
  gap: 18px;
}

.hero {
  position: relative;
  display: flex;
  overflow: hidden;
  align-items: center;
  justify-content: space-between;
  gap: 24px;
  padding: 32px 36px;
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
  margin-top: 14px;
  font-size: clamp(24px, 2.2vw, 30px);
  font-weight: 600;
  letter-spacing: -0.02em;
}

.hero p {
  max-width: 560px;
  margin-top: 9px;
  font-size: 13px;
  line-height: 1.85;
  color: rgba(226, 232, 240, 0.66);
}

.hero p strong {
  font-weight: 600;
  color: #f0d9a8;
}

.hero__actions {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  margin-top: 20px;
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
  width: 230px;
  height: 170px;
  place-items: center;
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
  width: 84px;
  height: 84px;
  place-items: center;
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

.tone-blue {
  color: #1d4ed8;
  background: #eaf1ff;
}

.tone-green {
  color: #15803d;
  background: #e7f8f1;
}

.tone-indigo {
  color: #4338ca;
  background: #eeedff;
}

.tone-amber {
  color: #b45309;
  background: #fdf3e3;
}

.tone-gold {
  color: #a97c33;
  background: #faf3e2;
}

.kpi-grid {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 14px;
}

.kpi-card {
  display: flex;
  align-items: flex-start;
  gap: 14px;
  padding: 18px 20px;
  border: 1px solid #edf1f7;
  border-radius: 16px;
  background: #fff;
  box-shadow: 0 12px 32px -30px rgba(15, 23, 42, 0.4);
  transition:
    transform 0.2s ease,
    box-shadow 0.2s ease;
}

.kpi-card:hover {
  box-shadow: 0 20px 40px -32px rgba(15, 23, 42, 0.4);
  transform: translateY(-2px);
}

.kpi-card__icon {
  display: grid;
  flex: none;
  width: 42px;
  height: 42px;
  place-items: center;
  font-size: 19px;
  border-radius: 12px;
}

.kpi-card__body {
  display: flex;
  min-width: 0;
  flex-direction: column;
}

.kpi-card__label {
  font-size: 11.5px;
  color: #8492a6;
}

.kpi-card__value {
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

.kpi-card__value small {
  font-size: 10.5px;
  font-weight: 400;
  color: #a3b0c2;
}

.kpi-card__hint {
  margin-top: 3px;
  overflow: hidden;
  font-size: 10.5px;
  color: #a3b0c2;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.content-grid {
  display: grid;
  grid-template-columns: minmax(0, 1.55fr) minmax(280px, 0.85fr);
  align-items: stretch;
  gap: 18px;
}

.panel {
  padding: 20px;
  border: 1px solid #edf1f7;
  border-radius: 16px;
  background: #fff;
  box-shadow: 0 12px 32px -30px rgba(15, 23, 42, 0.4);
}

.panel__head {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 12px;
  margin-bottom: 8px;
}

.panel__head h2 {
  font-size: 15px;
  font-weight: 600;
  color: #0f172a;
}

.panel__head p {
  margin-top: 3px;
  font-size: 10.5px;
  color: #a3b0c2;
}

.panel__head :deep(.el-button.is-link) {
  padding: 0;
  font-size: 11px;
}

.client-list-wrap {
  min-height: 260px;
}

.client-list {
  margin-top: 4px;
}

.client-row {
  display: grid;
  grid-template-columns: 32px minmax(0, 1fr) auto auto;
  align-items: center;
  gap: 10px;
  padding: 11px 0;
  border-bottom: 1px solid #f2f5fa;
}

.client-row:last-child {
  border-bottom: none;
}

.client-row__avatar {
  display: grid;
  width: 32px;
  height: 32px;
  place-items: center;
  font-size: 11px;
  font-weight: 600;
  border-radius: 10px;
}

.client-row__main {
  display: flex;
  min-width: 0;
  flex-direction: column;
  gap: 2px;
}

.client-row__main strong {
  overflow: hidden;
  font-size: 12px;
  font-weight: 600;
  color: #0f172a;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.client-row__main span {
  overflow: hidden;
  font-size: 10px;
  color: #a3b0c2;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.client-row :deep(.el-tag) {
  font-size: 10px;
}

.client-row__aum {
  font-size: 12px;
  font-weight: 600;
  color: #334155;
  white-space: nowrap;
}

.quick-panel {
  display: flex;
  flex-direction: column;
}

.quick-list {
  display: flex;
  flex: 1;
  flex-direction: column;
  gap: 9px;
  margin-top: 10px;
}

.quick-action {
  display: flex;
  align-items: center;
  gap: 12px;
  width: 100%;
  padding: 12px;
  font: inherit;
  text-align: left;
  cursor: pointer;
  border: 1px solid #eaf0f8;
  border-radius: 12px;
  background: #fbfcff;
  transition:
    border-color 0.2s ease,
    background 0.2s ease,
    transform 0.2s ease;
}

.quick-action:hover {
  border-color: #c7d9fb;
  background: #f6f9ff;
  transform: translateX(2px);
}

.quick-action__icon {
  display: grid;
  flex: none;
  width: 36px;
  height: 36px;
  place-items: center;
  font-size: 17px;
  border-radius: 10px;
}

.quick-action__text {
  display: flex;
  min-width: 0;
  flex: 1;
  flex-direction: column;
  gap: 2px;
}

.quick-action__text strong {
  font-size: 12px;
  font-weight: 600;
  color: #1f2937;
}

.quick-action__text small {
  overflow: hidden;
  font-size: 10px;
  color: #a3b0c2;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.quick-action__arrow {
  flex: none;
  font-size: 13px;
  color: #a3b0c2;
}

.quick-action:hover .quick-action__arrow {
  color: #1d4ed8;
}

.overview-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 18px;
}

.overview-metrics {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 10px;
  margin-top: 14px;
}

.overview-metrics--four {
  grid-template-columns: repeat(4, minmax(0, 1fr));
}

.overview-metric {
  display: flex;
  min-width: 0;
  flex-direction: column;
  gap: 3px;
  padding: 13px 14px;
  border: 1px solid #eef3fa;
  border-radius: 12px;
  background: #f8fafd;
}

.overview-metric span {
  font-size: 10.5px;
  color: #8492a6;
}

.overview-metric strong {
  font-size: 22px;
  font-weight: 650;
  line-height: 1.2;
  color: #0f172a;
}

.overview-metric small {
  overflow: hidden;
  font-size: 9.5px;
  color: #a3b0c2;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.overview-metric--green strong {
  color: #15803d;
}

.overview-metric--amber strong {
  color: #b45309;
}

.overview-metric--muted strong {
  color: #64748b;
}

.notice-card {
  display: flex;
  align-items: flex-start;
  gap: 10px;
  padding: 14px 16px;
  border: 1px solid #f0e3c8;
  border-radius: 14px;
  background: #fffaf0;
}

.notice-card__icon {
  display: grid;
  flex: none;
  width: 28px;
  height: 28px;
  place-items: center;
  font-size: 14px;
  color: #a97c33;
  border-radius: 9px;
  background: #faf0da;
}

.notice-card strong {
  font-size: 11.5px;
  font-weight: 600;
  color: #7c5a13;
}

.notice-card p {
  margin-top: 3px;
  font-size: 10.5px;
  line-height: 1.7;
  color: #9a7a3e;
}

@media (max-width: 1200px) {
  .kpi-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }

  .content-grid {
    grid-template-columns: 1fr;
  }

  .overview-grid {
    grid-template-columns: 1fr;
  }

  .overview-metrics--four {
    grid-template-columns: repeat(2, minmax(0, 1fr));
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

@media (max-width: 760px) {
  .hero__actions :deep(.el-button) {
    flex: 1;
  }
}

@media (max-width: 640px) {
  .kpi-grid {
    grid-template-columns: 1fr;
  }

  .overview-metrics {
    grid-template-columns: 1fr;
  }

  .client-row {
    grid-template-columns: 32px minmax(0, 1fr) auto;
  }

  .client-row :deep(.el-tag) {
    display: none;
  }
}
</style>
