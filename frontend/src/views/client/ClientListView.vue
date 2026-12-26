<script setup>
import { onMounted, reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import {
  Close,
  Phone,
  Plus,
  Refresh,
  Search,
  Wallet,
} from '@element-plus/icons-vue'

import {
  createClient,
  deleteClient,
  fetchClients,
  fetchClientDetail,
  fetchClientStats,
  fetchManagers,
} from '@/api/client'
import {
  RISK_LEVELS,
  formatAum,
  formatDate,
  formatWan,
  parseProducts,
  riskTagType,
} from '@/utils/format'
const clients = ref([])
const total = ref(0)
const loading = ref(false)
const managers = ref([])
const router = useRouter()

const clientStats = reactive({
  total: 0,
  total_aum: 0,
  manager_count: 0,
  follow_up_count: 0,
  vip_count: 0,
})
const statsLoaded = ref(false)

const page = ref(1)
const pageSize = ref(10)
const keywordInput = ref('')
const filters = reactive({ manager_id: null, risk_level: '' })

const drawerVisible = ref(false)
const selectedClient = ref(null)
const detailLoading = ref(false)

const createVisible = ref(false)
const createFormRef = ref(null)
const creating = ref(false)

const createForm = reactive({
  client_no: '',
  name: '',
  gender: '男',
  phone: '',
  manager_id: null,
  risk_level: '稳健型',
  aum: 0,
  products: '',
  status: '正常',
})

const createRules = {
  client_no: [
    { required: true, message: '请输入客户编号', trigger: 'blur' },
    { max: 30, message: '客户编号最多 30 个字符', trigger: 'blur' },
  ],
  name: [
    { required: true, message: '请输入客户姓名', trigger: 'blur' },
    { max: 50, message: '客户姓名最多 50 个字符', trigger: 'blur' },
  ],
  manager_id: [
    { required: true, message: '请选择客户经理', trigger: 'change' },
  ],
  phone: [
    { max: 20, message: '手机号最多 20 个字符', trigger: 'blur' },
  ],
  products: [
    { max: 2000, message: '持有产品最多 2000 个字符', trigger: 'blur' },
  ],
}

const toneList = ['blue', 'indigo', 'green', 'amber']

function avatarTone(index) {
  return toneList[index % toneList.length]
}

function statusType(status) {
  if (status === '正常') return 'success'
  if (status === '待跟进') return 'warning'
  return 'info'
}

function visibleProducts(text) {
  return parseProducts(text).slice(0, 2)
}

function extraProductCount(text) {
  return Math.max(parseProducts(text).length - 2, 0)
}

async function loadClients() {
  loading.value = true
  try {
    const data = await fetchClients({
      page: page.value,
      page_size: pageSize.value,
      keyword: keywordInput.value.trim() || undefined,
      manager_id: filters.manager_id || undefined,
      risk_level: filters.risk_level || undefined,
    })
    clients.value = data?.items || []
    total.value = data?.total || 0
  } catch {
    clients.value = []
    total.value = 0
  } finally {
    loading.value = false
  }
}

async function loadManagers() {
  try {
    managers.value = (await fetchManagers()) || []
  } catch {
    managers.value = []
  }
}

async function loadStats() {
  try {
    const data = await fetchClientStats()
    Object.assign(clientStats, data || {})
    statsLoaded.value = true
  } catch {
    statsLoaded.value = false
  }
}

function refreshClientPage() {
  loadClients()
  loadStats()
}

function handleSearch() {
  page.value = 1
  loadClients()
}

function handleReset() {
  keywordInput.value = ''
  filters.manager_id = null
  filters.risk_level = ''
  page.value = 1
  loadClients()
}

function handlePageChange(value) {
  page.value = value
  loadClients()
}

function handleSizeChange(value) {
  pageSize.value = value
  page.value = 1
  loadClients()
}

async function openDetail(client) {
  // 先用列表里的数据打开抽屉，避免界面空白
  selectedClient.value = client
  drawerVisible.value = true
  detailLoading.value = true

  try {
    // 双击某一行时调用详情接口：GET /api/v1/clients/queryClient/{id}
    selectedClient.value = await fetchClientDetail(client.id)
  } catch {
    // 错误提示由 axios 拦截器统一处理，失败时保留列表中的数据
  } finally {
    detailLoading.value = false
  }
}

function goHoldings(client) {
  router.push({ name: 'ClientHoldings', params: { id: client.id } })
}

function goEdit(client) {
  router.push({ name: 'ClientEdit', params: { id: client.id } })
}

async function handleDelete(client) {
  try {
    await ElMessageBox.confirm(
      `确定删除客户「${client.name}」吗？删除后不可恢复。`,
      '删除客户',
      {
        confirmButtonText: '删除',
        cancelButtonText: '取消',
        type: 'warning',
      },
    )
  } catch {
    // 用户取消
    return
  }

  try {
    await deleteClient(client.id)
    ElMessage.success('删除客户成功')

    // 如果删掉的是当前页最后一条，且不是第一页，就回到上一页
    if (clients.value.length === 1 && page.value > 1) {
      page.value -= 1
    }

    // 如果打开的抽屉正好是这条客户，就关闭抽屉
    if (selectedClient.value?.id === client.id) {
      drawerVisible.value = false
    }

    await Promise.all([loadClients(), loadManagers(), loadStats()])
  } catch {
    // 错误提示由 axios 拦截器统一处理
  }
}

function openCreate() {
  createVisible.value = true
}

function resetCreateForm() {
  Object.assign(createForm, {
    client_no: '',
    name: '',
    gender: '男',
    phone: '',
    manager_id: null,
    risk_level: '稳健型',
    aum: 0,
    products: '',
    status: '正常',
  })
  createFormRef.value?.clearValidate()
}

async function submitCreate() {
  if (creating.value) return

  const valid = await createFormRef.value?.validate().catch(() => false)
  if (!valid) return

  creating.value = true
  try {
    await createClient({
      client_no: createForm.client_no.trim(),
      name: createForm.name.trim(),
      gender: createForm.gender,
      phone: String(createForm.phone || '').trim() || null,
      manager_id: createForm.manager_id,
      risk_level: createForm.risk_level,
      aum: Number(createForm.aum) || 0,
      products: String(createForm.products || '').trim(),
      status: createForm.status,
    })

    ElMessage.success('新增客户成功')
    createVisible.value = false

    // 清空筛选、回到第一页，保证刚新增的客户能看到
    keywordInput.value = ''
    filters.manager_id = null
    filters.risk_level = ''
    page.value = 1

    await Promise.all([loadClients(), loadManagers(), loadStats()])
  } catch {
    // 错误提示由 axios 拦截器统一处理，弹窗保持打开
  } finally {
    creating.value = false
  }
}

onMounted(() => {
  loadClients()
  loadManagers()
  loadStats()
})
</script>

<template>
  <div class="clients-page">
    <header class="page-head">
      <div>
        <span class="page-head__eyebrow">CLIENT DIRECTORY</span>
        <h1>客户管理</h1>
        <p>统一维护客户档案、风险评级与资产配置信息。</p>
      </div>
      <div class="page-head__meta">
        <el-button type="primary" :icon="Plus" @click="openCreate">新增客户</el-button>
        <span class="count-pill"><strong>{{ total }}</strong> 位客户</span>
        <el-button class="refresh-btn" :icon="Refresh" circle aria-label="刷新列表" @click="refreshClientPage" />
      </div>
    </header>

    <section class="stat-grid" aria-label="客户概览">
      <article class="stat-card">
        <span class="stat-card__label">客户总数</span>
        <strong class="stat-card__value">{{ statsLoaded ? clientStats.total : '—' }}</strong>
        <small>全部客户档案</small>
      </article>
      <article class="stat-card">
        <span class="stat-card__label">高净值客户</span>
        <strong class="stat-card__value stat-card__value--amber">{{ statsLoaded ? clientStats.vip_count : '—' }}</strong>
        <small>AUM ≥ 1000 万</small>
      </article>
      <article class="stat-card">
        <span class="stat-card__label">待跟进客户</span>
        <strong class="stat-card__value stat-card__value--indigo">{{ statsLoaded ? clientStats.follow_up_count : '—' }}</strong>
        <small>需要持续跟进</small>
      </article>
      <article class="stat-card">
        <span class="stat-card__label">AUM 总额</span>
        <strong class="stat-card__value stat-card__value--green">{{ statsLoaded ? formatAum(clientStats.total_aum) : '—' }}</strong>
        <small>管理资产规模</small>
      </article>
    </section>

    <section class="toolbar">
      <div class="toolbar__filters">
        <el-input
          v-model="keywordInput"
          class="search-input"
          placeholder="搜索客户编号、姓名或手机号"
          :prefix-icon="Search"
          clearable
          @keyup.enter="handleSearch"
          @clear="handleSearch"
        />

        <el-select v-model="filters.manager_id" placeholder="客户经理" clearable class="filter-select">
          <el-option v-for="manager in managers" :key="manager.manager_id" :label="manager.name" :value="manager.manager_id" />
        </el-select>

        <el-select v-model="filters.risk_level" placeholder="风险评级" clearable class="filter-select">
          <el-option v-for="level in RISK_LEVELS" :key="level" :label="level" :value="level" />
        </el-select>

        <el-button type="primary" @click="handleSearch">查询</el-button>
        <el-button link @click="handleReset">重置</el-button>
      </div>
      <p class="toolbar__hint">
        当前展示 <strong>{{ clients.length }}</strong> 条记录
      </p>
    </section>

    <section class="table-card">
      <div class="table-card__head">
        <div>
          <h2>客户名单</h2>
          <p>双击任意一行可查看完整客户档案</p>
        </div>
        <span class="table-card__total">共 {{ total }} 条</span>
      </div>

      <el-table
        v-loading="loading"
        :data="clients"
        class="client-table"
        row-key="id"
        @row-dblclick="openDetail"
      >
        <el-table-column label="客户" min-width="180">
          <template #default="{ row, $index }">
            <div class="client-cell">
              <span class="client-cell__avatar" :class="`tone-${avatarTone($index)}`">
                {{ row.name.slice(0, 1) }}
              </span>
              <div class="client-cell__text">
                <strong>{{ row.name }}</strong>
                <span>{{ row.client_no }}</span>
              </div>
            </div>
          </template>
        </el-table-column>

        <el-table-column prop="manager" label="客户经理" width="110" show-overflow-tooltip />

        <el-table-column prop="risk_level" label="风险评级" width="105">
          <template #default="{ row }">
            <el-tag :type="riskTagType(row.risk_level)" size="small" effect="light" round>
              {{ row.risk_level }}
            </el-tag>
          </template>
        </el-table-column>

        <el-table-column prop="aum" label="AUM 资产" width="130" align="right">
          <template #default="{ row }">
            <span class="aum">{{ formatWan(row.aum) }}</span>
          </template>
        </el-table-column>

        <el-table-column label="持有产品" min-width="240">
          <template #default="{ row }">
            <div class="product-cell">
              <el-tag
                v-for="product in visibleProducts(row.products)"
                :key="product"
                size="small"
                effect="plain"
                class="product-tag"
              >
                {{ product }}
              </el-tag>
              <span v-if="extraProductCount(row.products)" class="product-more">
                +{{ extraProductCount(row.products) }}
              </span>
              <span v-if="!row.products" class="product-empty">—</span>
              <el-button link type="primary" class="product-detail-btn" @click.stop="goHoldings(row)">
                详情
              </el-button>
            </div>
          </template>
        </el-table-column>

        <el-table-column prop="status" label="状态" width="92">
          <template #default="{ row }">
            <el-tag :type="statusType(row.status)" size="small" effect="light" round>
              {{ row.status }}
            </el-tag>
          </template>
        </el-table-column>

        <el-table-column label="操作" width="112" align="right">
          <template #default="{ row }">
            <el-button link type="primary" class="edit-btn" @click.stop="goEdit(row)">
              修改
            </el-button>
            <el-button link type="danger" class="delete-btn" @click.stop="handleDelete(row)">
              删除
            </el-button>
          </template>
        </el-table-column>

        <template #empty>
          <div class="table-empty">
            <el-empty :image-size="92" description="没有找到匹配的客户">
              <el-button @click="handleReset">清除筛选条件</el-button>
            </el-empty>
          </div>
        </template>
      </el-table>

      <footer class="table-footer">
        <el-pagination
          v-model:current-page="page"
          v-model:page-size="pageSize"
          :total="total"
          :page-sizes="[10, 20, 50]"
          layout="total, sizes, prev, pager, next, jumper"
          background
          @current-change="handlePageChange"
          @size-change="handleSizeChange"
        />
      </footer>
    </section>

    <el-dialog
      v-model="createVisible"
      class="create-dialog"
      title="新增客户"
      width="620px"
      :close-on-click-modal="false"
      append-to-body
      @closed="resetCreateForm"
    >
      <el-form
        ref="createFormRef"
        class="create-form"
        :model="createForm"
        :rules="createRules"
        label-width="100px"
      >
        <el-row :gutter="16">
          <el-col :span="12">
            <el-form-item label="客户编号" prop="client_no">
              <el-input
                v-model="createForm.client_no"
                placeholder="如 C20260009"
                maxlength="30"
              />
            </el-form-item>
          </el-col>

          <el-col :span="12">
            <el-form-item label="客户姓名" prop="name">
              <el-input
                v-model="createForm.name"
                placeholder="请输入姓名"
                maxlength="50"
              />
            </el-form-item>
          </el-col>

          <el-col :span="12">
            <el-form-item label="性别" prop="gender">
              <el-select v-model="createForm.gender" class="create-select">
                <el-option label="男" value="男" />
                <el-option label="女" value="女" />
              </el-select>
            </el-form-item>
          </el-col>

          <el-col :span="12">
            <el-form-item label="手机号" prop="phone">
              <el-input
                v-model="createForm.phone"
                placeholder="选填"
                maxlength="20"
              />
            </el-form-item>
          </el-col>

          <el-col :span="12">
            <el-form-item label="客户经理" prop="manager_id">
              <el-select
                v-model="createForm.manager_id"
                class="create-select"
                filterable
                default-first-option
                placeholder="选择客户经理"
              >
                <el-option
                  v-for="manager in managers"
                  :key="manager.manager_id"
                  :label="manager.name"
                  :value="manager.manager_id"
                />
              </el-select>
            </el-form-item>
          </el-col>

          <el-col :span="12">
            <el-form-item label="风险评级" prop="risk_level">
              <el-select v-model="createForm.risk_level" class="create-select">
                <el-option
                  v-for="level in RISK_LEVELS"
                  :key="level"
                  :label="level"
                  :value="level"
                />
              </el-select>
            </el-form-item>
          </el-col>

          <el-col :span="12">
            <el-form-item label="AUM 资产" prop="aum">
              <el-input-number
                v-model="createForm.aum"
                class="create-aum"
                :min="0"
                :precision="2"
                :step="10000"
                controls-position="right"
                placeholder="单位：元"
              />
            </el-form-item>
          </el-col>

          <el-col :span="12">
            <el-form-item label="客户状态" prop="status">
              <el-select v-model="createForm.status" class="create-select">
                <el-option label="正常" value="正常" />
                <el-option label="待跟进" value="待跟进" />
              </el-select>
            </el-form-item>
          </el-col>

          <el-col :span="24">
            <el-form-item label="持有产品" prop="products">
              <el-input
                v-model="createForm.products"
                placeholder="多个产品用英文逗号分隔，如：稳健理财A,债券基金"
                maxlength="2000"
              />
            </el-form-item>
          </el-col>
        </el-row>
      </el-form>

      <template #footer>
        <el-button @click="createVisible = false">取消</el-button>
        <el-button type="primary" :loading="creating" @click="submitCreate">
          保存
        </el-button>
      </template>
    </el-dialog>


    <el-drawer
      v-model="drawerVisible"
      class="client-drawer"
      size="420px"
      :with-header="false"
      append-to-body
    >
      <div v-if="selectedClient" v-loading="detailLoading" class="profile">
        <header class="profile__head">
          <span class="profile__eyebrow">CLIENT PROFILE</span>
          <el-button :icon="Close" circle text aria-label="关闭" @click="drawerVisible = false" />
        </header>

        <div class="profile__identity">
          <span class="profile__avatar">{{ selectedClient.name.slice(0, 1) }}</span>
          <div>
            <h2>{{ selectedClient.name }}</h2>
            <p>{{ selectedClient.client_no }} · {{ selectedClient.manager }}</p>
          </div>
          <el-tag :type="statusType(selectedClient.status)" size="small" effect="light" round>
            {{ selectedClient.status }}
          </el-tag>
        </div>

        <div class="profile__aum">
          <span>AUM 资产</span>
          <strong>{{ formatAum(selectedClient.aum) }}</strong>
        </div>

        <dl class="profile__grid">
          <div>
            <dt>性别</dt>
            <dd>{{ selectedClient.gender }}</dd>
          </div>
          <div>
            <dt>风险评级</dt>
            <dd>
              <el-tag :type="riskTagType(selectedClient.risk_level)" size="small" effect="light" round>
                {{ selectedClient.risk_level }}
              </el-tag>
            </dd>
          </div>
          <div class="profile__grid--wide">
            <dt>客户经理</dt>
            <dd>{{ selectedClient.manager }}</dd>
          </div>
          <div class="profile__grid--wide">
            <dt>手机号</dt>
            <dd class="profile__contact">
              <el-icon><Phone /></el-icon>
              {{ selectedClient.phone || '—' }}
            </dd>
          </div>
          <div class="profile__grid--wide">
            <dt>持有金融产品</dt>
            <dd>
              <div class="profile__products">
                <el-tag
                  v-for="product in parseProducts(selectedClient.products)"
                  :key="product"
                  size="small"
                  effect="plain"
                >
                  {{ product }}
                </el-tag>
                <span v-if="!parseProducts(selectedClient.products).length">—</span>
              </div>
            </dd>
          </div>
          <div class="profile__grid--wide">
            <dt>建档日期</dt>
            <dd>{{ formatDate(selectedClient.created_at) }}</dd>
          </div>
        </dl>

        <div class="profile__tip">
          <el-icon><Wallet /></el-icon>
          <p>客户信息的编辑与产品配置功能将在后续版本开放。</p>
        </div>
      </div>
    </el-drawer>
  </div>
</template>

<style scoped>
.clients-page {
  display: flex;
  flex-direction: column;
  gap: 18px;
}

.page-head {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  gap: 20px;
}

.page-head__eyebrow {
  font-size: 9.5px;
  font-weight: 600;
  letter-spacing: 0.2em;
  color: #1d4ed8;
}

.page-head h1 {
  margin-top: 6px;
  font-size: 24px;
  font-weight: 650;
  letter-spacing: -0.02em;
  color: #0f172a;
}

.page-head p {
  margin-top: 6px;
  font-size: 12px;
  color: #8492a6;
}

.page-head__meta {
  display: flex;
  flex: none;
  align-items: center;
  gap: 10px;
}

.create-form :deep(.el-form-item) {
  margin-bottom: 16px;
}

.create-form :deep(.el-select),
.create-form :deep(.el-input-number) {
  width: 100%;
}


.product-detail-btn {
  padding: 0;
  font-size: 10px;
}

:global(.create-dialog) {
  max-width: 92vw;
}

.count-pill {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  padding: 7px 13px;
  font-size: 11px;
  color: #475569;
  border: 1px solid #e6ecf6;
  border-radius: 999px;
  background: #fff;
}

.count-pill strong {
  font-size: 14px;
  font-weight: 650;
  color: #1d4ed8;
}

.refresh-btn {
  color: #64748b;
  border-color: #e6ecf6;
  background: #fff;
}

.refresh-btn:hover {
  color: #1d4ed8;
  border-color: #c7d9fb;
  background: #f6f9ff;
}

.stat-grid {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 12px;
}

.stat-card {
  display: flex;
  flex-direction: column;
  gap: 5px;
  padding: 15px 18px;
  border: 1px solid #edf1f7;
  border-radius: 14px;
  background: #fff;
  box-shadow: 0 12px 30px -30px rgba(15, 23, 42, 0.45);
}

.stat-card__label {
  font-size: 11px;
  color: #8492a6;
}

.stat-card__value {
  font-size: 24px;
  font-weight: 650;
  line-height: 1.2;
  color: #1d4ed8;
}

.stat-card__value--green {
  color: #15803d;
}

.stat-card__value--indigo {
  color: #4338ca;
}

.stat-card__value--amber {
  color: #b45309;
}

.stat-card small {
  font-size: 10px;
  color: #a3b0c2;
}

.toolbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  padding: 13px 16px;
  border: 1px solid #edf1f7;
  border-radius: 14px;
  background: #fff;
}

.toolbar__filters {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 8px;
  width: 100%;
  max-width: 820px;
}

.search-input {
  flex: 1;
  min-width: 220px;
}

.filter-select {
  width: 132px;
}

.toolbar__filters :deep(.el-input__wrapper) {
  border-radius: 9px;
  background: #f7f9fd;
  box-shadow: 0 0 0 1px transparent;
}

.toolbar__filters :deep(.el-input__wrapper.is-focus) {
  background: #fff;
  box-shadow: 0 0 0 1px rgba(29, 78, 216, 0.5);
}

.toolbar__filters :deep(.el-button) {
  border-radius: 9px;
  font-size: 12px;
}

.toolbar__filters :deep(.el-button--primary) {
  padding: 0 18px;
  box-shadow: 0 8px 18px -12px rgba(29, 78, 216, 0.9);
}

.toolbar__hint {
  flex: none;
  font-size: 10.5px;
  color: #a3b0c2;
}

.toolbar__hint strong {
  font-weight: 600;
  color: #64748b;
}

.table-card {
  overflow: hidden;
  padding: 20px 22px 16px;
  border: 1px solid #edf1f7;
  border-radius: 18px;
  background: #fff;
  box-shadow: 0 16px 40px -38px rgba(15, 23, 42, 0.4);
}

.table-card__head {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 12px;
  margin-bottom: 14px;
}

.table-card__head h2 {
  font-size: 15px;
  font-weight: 600;
  color: #0f172a;
}

.table-card__head p {
  margin-top: 3px;
  font-size: 10.5px;
  color: #a3b0c2;
}

.table-card__total {
  font-size: 10.5px;
  color: #a3b0c2;
}

.client-table {
  --el-table-border-color: #f2f5fa;
  --el-table-header-bg-color: #fbfcfe;
  --el-table-row-hover-bg-color: #f8faff;
  width: 100%;
}

.client-table :deep(.el-table__inner-wrapper::before) {
  display: none;
}

.client-table :deep(th.el-table__cell) {
  padding: 9px 0;
  font-size: 10.5px;
  font-weight: 500;
  letter-spacing: 0.03em;
  color: #94a3b8;
  background: #fbfcfe;
}

.client-table :deep(td.el-table__cell) {
  padding: 11px 0;
  font-size: 11.5px;
  color: #475569;
}

.client-table :deep(.el-table__row) {
  cursor: pointer;
}

.client-table :deep(.cell) {
  padding: 0 12px;
}

.client-cell {
  display: flex;
  align-items: center;
  gap: 10px;
}

.client-cell__avatar {
  display: grid;
  flex: none;
  place-items: center;
  width: 32px;
  height: 32px;
  font-size: 12px;
  font-weight: 600;
  border-radius: 50%;
}

.tone-blue {
  color: #1d4ed8;
  background: #eaf1ff;
}

.tone-indigo {
  color: #4f46e5;
  background: #eeedff;
}

.tone-green {
  color: #059669;
  background: #e7f8f1;
}

.tone-amber {
  color: #d97706;
  background: #fdf3e3;
}

.client-cell__text {
  display: flex;
  min-width: 0;
  flex-direction: column;
  line-height: 1.35;
}

.client-cell__text strong {
  overflow: hidden;
  font-size: 12px;
  font-weight: 550;
  color: #1f2937;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.client-cell__text span {
  margin-top: 1px;
  font-family: 'SFMono-Regular', Consolas, monospace;
  font-size: 9.5px;
  color: #a3b0c2;
}

.aum {
  font-family: 'SFMono-Regular', Consolas, monospace;
  font-size: 11px;
  font-weight: 550;
  color: #1e3a8a;
}

.product-cell {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 4px;
}

.product-tag {
  padding: 0 7px;
  font-size: 9.5px;
  border-color: #e3eaf6;
  color: #5b6b82;
  background: #f8fafd;
}

.product-more {
  font-size: 9.5px;
  color: #a3b0c2;
}

.product-empty {
  color: #cbd5e1;
}

.client-table :deep(.el-tag) {
  padding: 0 9px;
  font-size: 9.5px;
  border: none;
}

.edit-btn {
  font-size: 11px;
}

.delete-btn {
  font-size: 11px;
}

.table-empty {
  padding: 14px 0;
}

.table-empty :deep(.el-empty__description p) {
  font-size: 11.5px;
  color: #a3b0c2;
}

.table-footer {
  display: flex;
  justify-content: flex-end;
  padding-top: 14px;
}

.table-footer :deep(.el-pagination) {
  --el-pagination-font-size: 11px;
  --el-pagination-button-bg-color: transparent;
  --el-pagination-hover-color: #1d4ed8;
}

.table-footer :deep(.el-pagination.is-background .el-pager li) {
  border-radius: 7px;
  background: #f7f9fd;
}

.table-footer :deep(.el-pagination.is-background .el-pager li.is-active) {
  background: #1d4ed8;
}

.table-footer :deep(.el-pagination.is-background .btn-prev),
.table-footer :deep(.el-pagination.is-background .btn-next) {
  border-radius: 7px;
  background: #f7f9fd;
}

/* -------------------- 抽屉 -------------------- */
:global(.client-drawer .el-drawer__body) {
  padding: 0;
}

:global(.client-drawer .el-drawer),
:global(.client-drawer.el-drawer) {
  max-width: 92vw;
}

.profile {
  display: flex;
  height: 100%;
  flex-direction: column;
  padding: 26px 28px 28px;
  background: #fbfcff;
}

.profile__head {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.profile__eyebrow {
  font-size: 9px;
  font-weight: 600;
  letter-spacing: 0.22em;
  color: #1d4ed8;
}

.profile__identity {
  display: flex;
  align-items: center;
  gap: 13px;
  margin-top: 24px;
  padding-bottom: 18px;
}

.profile__avatar {
  display: grid;
  flex: none;
  place-items: center;
  width: 54px;
  height: 54px;
  font-size: 19px;
  font-weight: 600;
  color: #0b1b3a;
  border-radius: 18px;
  background: linear-gradient(135deg, #f0d9a8 0%, #c8a35a 66%, #a97c33 100%);
  box-shadow: 0 14px 28px -16px rgba(200, 163, 90, 0.9);
}

.profile__identity div {
  min-width: 0;
  flex: 1;
}

.profile__identity h2 {
  font-size: 20px;
  font-weight: 650;
  letter-spacing: -0.02em;
  color: #0f172a;
}

.profile__identity p {
  margin-top: 4px;
  font-size: 10.5px;
  color: #94a3b8;
}

.profile__identity :deep(.el-tag) {
  flex: none;
  font-size: 9.5px;
  border: none;
}

.profile__aum {
  display: flex;
  flex-direction: column;
  gap: 2px;
  padding: 16px 18px;
  border: 1px solid rgba(200, 163, 90, 0.24);
  border-radius: 14px;
  background: linear-gradient(120deg, #fdf8ec 0%, #fbfcff 100%);
}

.profile__aum span {
  font-size: 9.5px;
  letter-spacing: 0.06em;
  color: #a3b0c2;
}

.profile__aum strong {
  font-size: 24px;
  font-weight: 650;
  letter-spacing: -0.02em;
  color: #1e3a8a;
}

.profile__grid {
  display: grid;
  margin-top: 22px;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 16px 18px;
}

.profile__grid div {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.profile__grid--wide {
  grid-column: 1 / -1;
}

.profile__grid dt {
  font-size: 9.5px;
  letter-spacing: 0.04em;
  color: #a3b0c2;
}

.profile__grid dd {
  margin: 0;
  font-size: 12px;
  line-height: 1.6;
  color: #334155;
  word-break: break-all;
}

.profile__contact {
  display: flex;
  align-items: center;
  gap: 6px;
  color: #475569;
}

.profile__contact .el-icon {
  font-size: 13px;
  color: #94a3b8;
}

.profile__products {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
  margin-top: 2px;
}

.profile__products :deep(.el-tag) {
  border-color: #e3eaf6;
  color: #5b6b82;
  background: #f8fafd;
}

.profile__tip {
  display: flex;
  align-items: flex-start;
  gap: 8px;
  margin-top: auto;
  padding: 12px 14px;
  border: 1px dashed #dfe8f6;
  border-radius: 11px;
  background: #f5f9ff;
}

.profile__tip .el-icon {
  flex: none;
  margin-top: 1px;
  font-size: 14px;
  color: #94a3b8;
}

.profile__tip p {
  font-size: 10px;
  line-height: 1.7;
  color: #94a3b8;
}

@media (max-width: 860px) {
  .stat-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }

  .page-head {
    align-items: flex-start;
  }

  .page-head p {
    display: none;
  }

  .count-pill {
    display: none;
  }

  .toolbar {
    align-items: stretch;
    flex-direction: column;
  }

  .toolbar__filters {
    max-width: none;
  }

  .search-input {
    flex-basis: 100%;
  }

  .filter-select {
    flex: 1;
    width: auto;
  }

  .toolbar__hint {
    display: none;
  }
}

@media (max-width: 640px) {
  .stat-grid {
    grid-template-columns: 1fr;
  }

  .table-card {
    padding: 16px 14px 14px;
  }

  .table-card__head p {
    display: none;
  }

  .table-footer {
    justify-content: center;
  }

  .table-footer :deep(.el-pagination__sizes),
  .table-footer :deep(.el-pagination__jump) {
    display: none;
  }
}
</style>
