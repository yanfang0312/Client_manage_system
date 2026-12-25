<script setup>
import { computed, reactive, ref } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Close, Plus, Refresh, Search } from '@element-plus/icons-vue'

import { RISK_LEVELS, formatAum, formatDate, riskTagType } from '@/utils/format'
import { DEMO_PRODUCTS } from '@/views/product/demoProducts'

const PRODUCT_CATEGORIES = ['理财', '基金', '债券', '保险', '私募', '贵金属']
const PRODUCT_STATUSES = ['在售', '募集期', '暂停', '下架']
// 当前使用浏览器本地演示数据；接入后端产品接口后替换读写逻辑
const STORAGE_KEY = 'cms_demo_products_v1'
const PRODUCT_TONES = ['blue', 'indigo', 'green', 'amber', 'rose', 'cyan']

const keywordInput = ref('')
const filters = reactive({ category: '', risk_level: '', status: '' })
const applied = reactive({ keyword: '', category: '', risk_level: '', status: '' })

const page = ref(1)
const pageSize = ref(8)

const drawerVisible = ref(false)
const selectedProduct = ref(null)

const formVisible = ref(false)
const formMode = ref('create')
const editingId = ref(null)
const formRef = ref(null)
const form = reactive(defaultForm())

const rules = {
  product_code: [
    { required: true, message: '请输入产品代码', trigger: 'blur' },
    { max: 30, message: '产品代码最多 30 个字符', trigger: 'blur' },
  ],
  name: [
    { required: true, message: '请输入产品名称', trigger: 'blur' },
    { max: 50, message: '产品名称最多 50 个字符', trigger: 'blur' },
  ],
  category: [{ required: true, message: '请选择产品类型', trigger: 'change' }],
  risk_level: [{ required: true, message: '请选择风险等级', trigger: 'change' }],
  min_amount: [{ required: true, message: '请输入起投金额', trigger: 'change' }],
  expected_return: [{ required: true, message: '请输入业绩比较基准', trigger: 'change' }],
  term: [
    { required: true, message: '请输入投资期限', trigger: 'blur' },
    { max: 30, message: '投资期限最多 30 个字符', trigger: 'blur' },
  ],
  issuer: [
    { required: true, message: '请输入发行机构', trigger: 'blur' },
    { max: 50, message: '发行机构最多 50 个字符', trigger: 'blur' },
  ],
  status: [{ required: true, message: '请选择销售状态', trigger: 'change' }],
  description: [{ max: 500, message: '产品说明最多 500 个字符', trigger: 'blur' }],
}

const products = ref(loadStoredProducts())

const totalProducts = computed(() => products.value.length)
const onSaleCount = computed(
  () => products.value.filter((item) => item.status === '在售').length,
)
const typeCount = computed(
  () => new Set(products.value.map((item) => item.category)).size,
)
const highRiskCount = computed(
  () =>
    products.value.filter((item) => ['成长型', '进取型'].includes(item.risk_level))
      .length,
)

// 筛选和分页都在前端完成（演示数据量较小）
const filteredProducts = computed(() => {
  const keyword = applied.keyword.toLowerCase()

  return products.value.filter((item) => {
    const matchKeyword =
      !keyword ||
      [item.product_code, item.name, item.issuer].some((value) =>
        String(value || '').toLowerCase().includes(keyword),
      )
    const matchCategory = !applied.category || item.category === applied.category
    const matchRisk = !applied.risk_level || item.risk_level === applied.risk_level
    const matchStatus = !applied.status || item.status === applied.status

    return matchKeyword && matchCategory && matchRisk && matchStatus
  })
})

const total = computed(() => filteredProducts.value.length)

const pagedProducts = computed(() => {
  const start = (page.value - 1) * Number(pageSize.value)
  return filteredProducts.value.slice(start, start + Number(pageSize.value))
})

function defaultForm() {
  return {
    product_code: '',
    name: '',
    category: '理财',
    risk_level: '稳健型',
    min_amount: 10000,
    expected_return: 3.2,
    term: '90天',
    issuer: '恒信银行',
    status: '在售',
    description: '',
  }
}

function cloneDemoProducts() {
  return DEMO_PRODUCTS.map((item) => ({ ...item }))
}

// 读取本地演示数据；没有保存过就使用默认产品
function loadStoredProducts() {
  try {
    const raw = localStorage.getItem(STORAGE_KEY)
    if (raw === null) return cloneDemoProducts()

    const saved = JSON.parse(raw)
    return Array.isArray(saved) ? saved : cloneDemoProducts()
  } catch {
    return cloneDemoProducts()
  }
}

function persistProducts() {
  try {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(products.value))
  } catch {
    // 浏览器禁用本地存储时忽略，页面仍然可以继续使用
  }
}

function productTone(index) {
  return PRODUCT_TONES[index % PRODUCT_TONES.length]
}

function statusType(status) {
  if (status === '在售') return 'success'
  if (status === '募集期') return 'warning'
  if (status === '暂停') return 'info'
  return 'danger'
}

function formatReturn(value) {
  return `${(Number(value) || 0).toFixed(2)}%`
}

function ensurePageInRange() {
  const maxPage = Math.max(
    1,
    Math.ceil(filteredProducts.value.length / Number(pageSize.value)),
  )
  if (page.value > maxPage) page.value = maxPage
}

function handleSearch() {
  applied.keyword = keywordInput.value.trim()
  applied.category = filters.category
  applied.risk_level = filters.risk_level
  applied.status = filters.status
  page.value = 1
}

function handleReset() {
  keywordInput.value = ''
  filters.category = ''
  filters.risk_level = ''
  filters.status = ''
  applied.keyword = ''
  applied.category = ''
  applied.risk_level = ''
  applied.status = ''
  page.value = 1
}

function handlePageChange(value) {
  page.value = value
}

function handleSizeChange(value) {
  pageSize.value = value
  page.value = 1
}

function refreshProducts() {
  products.value = loadStoredProducts()
  ensurePageInRange()
}

function openDetail(product) {
  selectedProduct.value = product
  drawerVisible.value = true
}

function resetForm() {
  Object.assign(form, defaultForm())
}

function openCreate() {
  formMode.value = 'create'
  editingId.value = null
  resetForm()
  formVisible.value = true
}

function openEdit(product) {
  formMode.value = 'edit'
  editingId.value = product.id
  Object.assign(form, {
    product_code: product.product_code,
    name: product.name,
    category: product.category,
    risk_level: product.risk_level,
    min_amount: Number(product.min_amount) || 0,
    expected_return: Number(product.expected_return) || 0,
    term: product.term,
    issuer: product.issuer,
    status: product.status,
    description: product.description || '',
  })
  formVisible.value = true
}

function onFormClosed() {
  resetForm()
  formRef.value?.clearValidate()
  editingId.value = null
}

async function submitProduct() {
  const valid = await formRef.value?.validate().catch(() => false)
  if (!valid) return

  const payload = {
    product_code: form.product_code.trim(),
    name: form.name.trim(),
    category: form.category,
    risk_level: form.risk_level,
    min_amount: Number(form.min_amount) || 0,
    expected_return: Number(form.expected_return) || 0,
    term: form.term.trim(),
    issuer: form.issuer.trim(),
    status: form.status,
    description: form.description.trim(),
  }

  const duplicate = products.value.some(
    (item) =>
      item.product_code === payload.product_code && item.id !== editingId.value,
  )
  if (duplicate) {
    ElMessage.warning('产品代码已存在，请更换')
    return
  }

  if (formMode.value === 'edit') {
    const target = products.value.find((item) => item.id === editingId.value)
    if (!target) {
      ElMessage.error('产品不存在')
      return
    }
    Object.assign(target, payload, { updated_at: new Date().toISOString() })
    persistProducts()
    ensurePageInRange()
    ElMessage.success('修改产品成功')
  } else {
    const nextId = Math.max(0, ...products.value.map((item) => Number(item.id) || 0)) + 1
    products.value.push({
      id: nextId,
      ...payload,
      updated_at: new Date().toISOString(),
    })
    persistProducts()
    handleReset()
    ElMessage.success('新增产品成功')
  }

  formVisible.value = false
}

async function handleDelete(product) {
  try {
    await ElMessageBox.confirm(
      `确定删除产品「${product.name}」吗？删除后不可恢复。`,
      '删除产品',
      {
        confirmButtonText: '删除',
        cancelButtonText: '取消',
        type: 'warning',
      },
    )
  } catch {
    return
  }

  products.value = products.value.filter((item) => item.id !== product.id)
  persistProducts()

  if (selectedProduct.value?.id === product.id) {
    drawerVisible.value = false
  }

  ensurePageInRange()
  ElMessage.success('删除产品成功')
}

async function handleResetDemo() {
  try {
    await ElMessageBox.confirm(
      '这会清除浏览器中保存的产品修改，并恢复默认演示数据。',
      '恢复演示数据',
      {
        confirmButtonText: '恢复',
        cancelButtonText: '取消',
        type: 'warning',
      },
    )
  } catch {
    return
  }

  products.value = cloneDemoProducts()
  persistProducts()
  drawerVisible.value = false
  handleReset()
  ElMessage.success('已恢复演示数据')
}
</script>

<template>
  <div class="products-page">
    <header class="page-head">
      <div>
        <span class="page-head__eyebrow">PRODUCT CATALOG</span>
        <h1>产品管理</h1>
        <p>统一维护金融产品目录、风险等级与销售状态。</p>
      </div>
      <div class="page-head__meta">
        <el-button type="primary" :icon="Plus" @click="openCreate">新增产品</el-button>
        <span class="count-pill"><strong>{{ totalProducts }}</strong> 个产品</span>
        <el-button
          class="refresh-btn"
          :icon="Refresh"
          circle
          aria-label="刷新列表"
          @click="refreshProducts"
        />
      </div>
    </header>

    <div class="demo-strip">
      <span class="demo-chip">演示数据</span>
      <p>当前产品数据保存在浏览器本地，接入后端产品接口后可替换为真实数据。</p>
      <el-button link type="primary" @click="handleResetDemo">恢复演示数据</el-button>
    </div>

    <section class="stat-grid">
      <article class="stat-card">
        <span class="stat-card__label">产品总数</span>
        <strong class="stat-card__value">{{ totalProducts }}</strong>
        <small>目录中的全部产品</small>
      </article>
      <article class="stat-card">
        <span class="stat-card__label">在售产品</span>
        <strong class="stat-card__value stat-card__value--green">{{ onSaleCount }}</strong>
        <small>当前可销售产品</small>
      </article>
      <article class="stat-card">
        <span class="stat-card__label">产品类型</span>
        <strong class="stat-card__value stat-card__value--indigo">{{ typeCount }}</strong>
        <small>覆盖的资产类别</small>
      </article>
      <article class="stat-card">
        <span class="stat-card__label">中高风险产品</span>
        <strong class="stat-card__value stat-card__value--amber">{{ highRiskCount }}</strong>
        <small>成长型 / 进取型</small>
      </article>
    </section>

    <section class="toolbar">
      <div class="toolbar__filters">
        <el-input
          v-model="keywordInput"
          class="search-input"
          placeholder="搜索产品代码、名称或发行机构"
          :prefix-icon="Search"
          clearable
          @keyup.enter="handleSearch"
          @clear="handleSearch"
        />

        <el-select v-model="filters.category" placeholder="产品类型" clearable class="filter-select">
          <el-option
            v-for="category in PRODUCT_CATEGORIES"
            :key="category"
            :label="category"
            :value="category"
          />
        </el-select>

        <el-select v-model="filters.risk_level" placeholder="风险等级" clearable class="filter-select">
          <el-option v-for="level in RISK_LEVELS" :key="level" :label="level" :value="level" />
        </el-select>

        <el-select v-model="filters.status" placeholder="销售状态" clearable class="filter-select">
          <el-option
            v-for="status in PRODUCT_STATUSES"
            :key="status"
            :label="status"
            :value="status"
          />
        </el-select>

        <el-button type="primary" @click="handleSearch">查询</el-button>
        <el-button link @click="handleReset">重置</el-button>
      </div>
      <p class="toolbar__hint">
        当前展示 <strong>{{ total }}</strong> 条记录
      </p>
    </section>

    <section class="table-card">
      <div class="table-card__head">
        <div>
          <h2>产品目录</h2>
          <p>双击任意一行查看产品详情</p>
        </div>
        <span class="table-card__total">共 {{ total }} 条</span>
      </div>

      <el-table
        :data="pagedProducts"
        class="product-table"
        row-key="id"
        @row-dblclick="openDetail"
      >
        <el-table-column label="产品" min-width="200">
          <template #default="{ row, $index }">
            <div class="product-cell">
              <span class="product-cell__icon" :class="`tone-${productTone($index)}`">
                {{ row.category.slice(0, 1) }}
              </span>
              <div class="product-cell__text">
                <strong>{{ row.name }}</strong>
                <span>{{ row.product_code }}</span>
              </div>
            </div>
          </template>
        </el-table-column>

        <el-table-column prop="category" label="产品类型" width="92">
          <template #default="{ row }">
            <el-tag size="small" effect="plain" round>{{ row.category }}</el-tag>
          </template>
        </el-table-column>

        <el-table-column prop="risk_level" label="风险等级" width="108">
          <template #default="{ row }">
            <el-tag :type="riskTagType(row.risk_level)" size="small" effect="light" round>
              {{ row.risk_level }}
            </el-tag>
          </template>
        </el-table-column>

        <el-table-column prop="min_amount" label="起投金额" width="120" align="right">
          <template #default="{ row }">
            <span class="money">{{ formatAum(row.min_amount) }}</span>
          </template>
        </el-table-column>

        <el-table-column prop="expected_return" label="业绩比较基准" width="126" align="right">
          <template #default="{ row }">
            <span class="return">{{ formatReturn(row.expected_return) }}</span>
          </template>
        </el-table-column>

        <el-table-column prop="term" label="期限" width="106" show-overflow-tooltip />

        <el-table-column prop="issuer" label="发行机构" min-width="128" show-overflow-tooltip />

        <el-table-column prop="status" label="状态" width="88">
          <template #default="{ row }">
            <el-tag :type="statusType(row.status)" size="small" effect="light" round>
              {{ row.status }}
            </el-tag>
          </template>
        </el-table-column>

        <el-table-column label="操作" width="112" align="right">
          <template #default="{ row }">
            <el-button link type="primary" class="edit-btn" @click.stop="openEdit(row)">
              修改
            </el-button>
            <el-button link type="danger" class="delete-btn" @click.stop="handleDelete(row)">
              删除
            </el-button>
          </template>
        </el-table-column>

        <template #empty>
          <div class="table-empty">
            <el-empty :image-size="92" description="没有找到匹配的产品">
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
          :page-sizes="[8, 16, 32]"
          layout="total, sizes, prev, pager, next, jumper"
          background
          @current-change="handlePageChange"
          @size-change="handleSizeChange"
        />
      </footer>
    </section>

    <el-dialog
      v-model="formVisible"
      class="product-dialog"
      :title="formMode === 'edit' ? '修改产品' : '新增产品'"
      width="680px"
      :close-on-click-modal="false"
      append-to-body
      @closed="onFormClosed"
    >
      <el-form
        ref="formRef"
        class="product-form"
        :model="form"
        :rules="rules"
        label-width="100px"
      >
        <el-row :gutter="16">
          <el-col :span="12">
            <el-form-item label="产品代码" prop="product_code">
              <el-input
                v-model="form.product_code"
                placeholder="如 P20260015"
                maxlength="30"
                :disabled="formMode === 'edit'"
              />
              <div v-if="formMode === 'edit'" class="field-hint">产品代码不可修改</div>
            </el-form-item>
          </el-col>

          <el-col :span="12">
            <el-form-item label="产品名称" prop="name">
              <el-input
                v-model="form.name"
                placeholder="请输入产品名称"
                maxlength="50"
              />
            </el-form-item>
          </el-col>

          <el-col :span="12">
            <el-form-item label="产品类型" prop="category">
              <el-select v-model="form.category" placeholder="请选择产品类型">
                <el-option
                  v-for="category in PRODUCT_CATEGORIES"
                  :key="category"
                  :label="category"
                  :value="category"
                />
              </el-select>
            </el-form-item>
          </el-col>

          <el-col :span="12">
            <el-form-item label="风险等级" prop="risk_level">
              <el-select v-model="form.risk_level" placeholder="请选择风险等级">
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
            <el-form-item label="起投金额" prop="min_amount">
              <el-input-number
                v-model="form.min_amount"
                :min="0"
                :precision="2"
                :step="1000"
                controls-position="right"
                placeholder="单位：元"
              />
            </el-form-item>
          </el-col>

          <el-col :span="12">
            <el-form-item label="业绩比较基准" prop="expected_return">
              <el-input-number
                v-model="form.expected_return"
                :min="0"
                :max="100"
                :precision="2"
                :step="0.1"
                controls-position="right"
                placeholder="单位：%"
              />
            </el-form-item>
          </el-col>

          <el-col :span="12">
            <el-form-item label="投资期限" prop="term">
              <el-input
                v-model="form.term"
                placeholder="如 90天、1年、无固定期限"
                maxlength="30"
              />
            </el-form-item>
          </el-col>

          <el-col :span="12">
            <el-form-item label="销售状态" prop="status">
              <el-select v-model="form.status" placeholder="请选择销售状态">
                <el-option
                  v-for="status in PRODUCT_STATUSES"
                  :key="status"
                  :label="status"
                  :value="status"
                />
              </el-select>
            </el-form-item>
          </el-col>

          <el-col :span="24">
            <el-form-item label="发行机构" prop="issuer">
              <el-input
                v-model="form.issuer"
                placeholder="请输入发行机构"
                maxlength="50"
              />
            </el-form-item>
          </el-col>

          <el-col :span="24">
            <el-form-item label="产品说明" prop="description">
              <el-input
                v-model="form.description"
                type="textarea"
                :rows="3"
                placeholder="选填，简要说明产品特点、投资方向和风险提示"
                maxlength="500"
                show-word-limit
              />
            </el-form-item>
          </el-col>
        </el-row>
      </el-form>

      <template #footer>
        <el-button @click="formVisible = false">取消</el-button>
        <el-button type="primary" @click="submitProduct">保存</el-button>
      </template>
    </el-dialog>

    <el-drawer
      v-model="drawerVisible"
      class="product-drawer"
      size="440px"
      :with-header="false"
      append-to-body
    >
      <div v-if="selectedProduct" class="profile">
        <header class="profile__head">
          <span class="profile__eyebrow">PRODUCT PROFILE</span>
          <el-button :icon="Close" circle text aria-label="关闭" @click="drawerVisible = false" />
        </header>

        <div class="profile__identity">
          <span class="profile__avatar">{{ selectedProduct.name.slice(0, 1) }}</span>
          <div>
            <h2>{{ selectedProduct.name }}</h2>
            <p>{{ selectedProduct.product_code }} · {{ selectedProduct.category }}</p>
          </div>
          <el-tag :type="statusType(selectedProduct.status)" size="small" effect="light" round>
            {{ selectedProduct.status }}
          </el-tag>
        </div>

        <div class="profile__metrics">
          <div>
            <span>业绩比较基准</span>
            <strong>{{ formatReturn(selectedProduct.expected_return) }}</strong>
          </div>
          <div>
            <span>起投金额</span>
            <strong>{{ formatAum(selectedProduct.min_amount) }}</strong>
          </div>
        </div>

        <dl class="profile__list">
          <div>
            <dt>风险等级</dt>
            <dd>
              <el-tag :type="riskTagType(selectedProduct.risk_level)" size="small" effect="light" round>
                {{ selectedProduct.risk_level }}
              </el-tag>
            </dd>
          </div>
          <div>
            <dt>投资期限</dt>
            <dd>{{ selectedProduct.term }}</dd>
          </div>
          <div>
            <dt>发行机构</dt>
            <dd>{{ selectedProduct.issuer }}</dd>
          </div>
          <div>
            <dt>更新时间</dt>
            <dd>{{ formatDate(selectedProduct.updated_at) }}</dd>
          </div>
          <div>
            <dt>产品说明</dt>
            <dd>{{ selectedProduct.description || '—' }}</dd>
          </div>
        </dl>

        <p class="profile__tip">
          产品风险等级为「{{ selectedProduct.risk_level }}」，销售前请确认客户风险评级匹配。
        </p>
      </div>
    </el-drawer>
  </div>
</template>

<style scoped>
.products-page {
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

.demo-strip {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 10px 14px;
  border: 1px solid #e8eef9;
  border-radius: 12px;
  background: #f8fbff;
}

.demo-chip {
  flex: none;
  padding: 3px 9px;
  font-size: 10px;
  font-weight: 600;
  color: #1d4ed8;
  border-radius: 999px;
  background: #eaf2ff;
}

.demo-strip p {
  flex: 1;
  font-size: 11px;
  color: #7b8aa0;
}

.demo-strip :deep(.el-button) {
  flex: none;
  font-size: 11px;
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
  max-width: 980px;
}

.search-input {
  flex: 1;
  min-width: 220px;
}

.filter-select {
  width: 128px;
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
  white-space: nowrap;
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

.product-table {
  --el-table-border-color: #f2f5fa;
  --el-table-header-bg-color: #fbfcfe;
  --el-table-row-hover-bg-color: #f8faff;
  width: 100%;
}

.product-table :deep(.el-table__inner-wrapper::before) {
  display: none;
}

.product-table :deep(th.el-table__cell) {
  height: 40px;
  font-size: 10.5px;
  font-weight: 600;
  color: #8492a6;
}

.product-table :deep(td.el-table__cell) {
  height: 60px;
  font-size: 11.5px;
  color: #475569;
}

.product-table :deep(.el-table__row) {
  cursor: default;
}

.product-cell {
  display: flex;
  align-items: center;
  gap: 10px;
  min-width: 0;
}

.product-cell__icon {
  display: grid;
  flex: none;
  width: 32px;
  height: 32px;
  place-items: center;
  font-size: 11px;
  font-weight: 600;
  border-radius: 10px;
}

.product-cell__icon.tone-blue {
  color: #1d4ed8;
  background: #eaf2ff;
}

.product-cell__icon.tone-indigo {
  color: #4338ca;
  background: #eef0ff;
}

.product-cell__icon.tone-green {
  color: #15803d;
  background: #eaf8ef;
}

.product-cell__icon.tone-amber {
  color: #b45309;
  background: #fff5e6;
}

.product-cell__icon.tone-rose {
  color: #be185d;
  background: #fff0f6;
}

.product-cell__icon.tone-cyan {
  color: #0e7490;
  background: #e8f8fc;
}

.product-cell__text {
  display: flex;
  min-width: 0;
  flex-direction: column;
  gap: 2px;
}

.product-cell__text strong {
  overflow: hidden;
  font-size: 12px;
  font-weight: 600;
  color: #0f172a;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.product-cell__text span {
  font-size: 10px;
  color: #a3b0c2;
}

.money {
  color: #475569;
}

.return {
  font-weight: 600;
  color: #15803d;
}

.edit-btn,
.delete-btn {
  font-size: 11px;
}

.table-empty {
  padding: 12px 0;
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

.product-form :deep(.el-form-item) {
  margin-bottom: 16px;
}

.product-form :deep(.el-select),
.product-form :deep(.el-input-number) {
  width: 100%;
}

.field-hint {
  margin-top: 4px;
  font-size: 11px;
  line-height: 1.4;
  color: #94a3b8;
}

:global(.product-dialog) {
  max-width: 92vw;
}

:global(.product-drawer .el-drawer__body) {
  padding: 0;
}

:global(.product-drawer .el-drawer),
:global(.product-drawer.el-drawer) {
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
  letter-spacing: 0.2em;
  color: #1d4ed8;
}

.profile__identity {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-top: 20px;
}

.profile__avatar {
  display: grid;
  flex: none;
  width: 44px;
  height: 44px;
  place-items: center;
  font-size: 16px;
  font-weight: 600;
  color: #1d4ed8;
  border-radius: 14px;
  background: #eaf2ff;
}

.profile__identity > div {
  min-width: 0;
  flex: 1;
}

.profile__identity h2 {
  overflow: hidden;
  font-size: 19px;
  font-weight: 650;
  color: #0f172a;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.profile__identity p {
  margin-top: 3px;
  font-size: 10.5px;
  color: #8492a6;
}

.profile__metrics {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 10px;
  margin-top: 20px;
}

.profile__metrics > div {
  display: flex;
  flex-direction: column;
  gap: 4px;
  padding: 13px 14px;
  border: 1px solid #e8eef9;
  border-radius: 12px;
  background: #fff;
}

.profile__metrics span {
  font-size: 10px;
  color: #8492a6;
}

.profile__metrics strong {
  font-size: 19px;
  font-weight: 650;
  color: #15803d;
}

.profile__list {
  display: flex;
  flex-direction: column;
  gap: 0;
  margin: 16px 0 0;
  border-top: 1px solid #edf1f7;
}

.profile__list > div {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 16px;
  padding: 12px 0;
  border-bottom: 1px solid #edf1f7;
}

.profile__list dt {
  flex: none;
  font-size: 10.5px;
  color: #8492a6;
}

.profile__list dd {
  margin: 0;
  font-size: 11px;
  line-height: 1.7;
  text-align: right;
  color: #334155;
}

.profile__tip {
  margin-top: 16px;
  padding: 10px 12px;
  font-size: 10.5px;
  line-height: 1.8;
  color: #7c5a13;
  border-radius: 10px;
  background: #fdf8eb;
}

@media (max-width: 1100px) {
  .stat-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }

  .toolbar {
    align-items: flex-start;
    flex-direction: column;
  }
}

@media (max-width: 760px) {
  .page-head {
    align-items: flex-start;
    flex-direction: column;
  }

  .page-head__meta {
    flex-wrap: wrap;
  }

  .demo-strip {
    align-items: flex-start;
    flex-wrap: wrap;
  }

  .demo-strip p {
    flex-basis: 100%;
    order: 3;
  }

  .stat-grid {
    grid-template-columns: 1fr;
  }

  .table-card {
    padding: 16px;
  }
}
</style>
