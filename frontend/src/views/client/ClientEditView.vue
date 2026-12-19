<script setup>
import { onMounted, reactive, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { ArrowLeft } from '@element-plus/icons-vue'

import { fetchClientDetail, fetchManagers, updateClient } from '@/api/client'
import { RISK_LEVELS } from '@/utils/format'

const route = useRoute()
const router = useRouter()
const clientId = Number(route.params.id)

const loading = ref(false)
const saving = ref(false)
const formRef = ref(null)
const managers = ref([])

// 修改表单：字段和新增客户保持一致
const form = reactive({
  client_no: '',
  name: '',
  gender: '男',
  phone: '',
  manager: '',
  risk_level: '稳健型',
  aum: 0,
  products: '',
  status: '正常',
})

// 校验规则和新增客户保持一致
const rules = {
  client_no: [
    { required: true, message: '请输入客户编号', trigger: 'blur' },
    { max: 30, message: '客户编号最多 30 个字符', trigger: 'blur' },
  ],
  name: [
    { required: true, message: '请输入客户姓名', trigger: 'blur' },
    { max: 50, message: '客户姓名最多 50 个字符', trigger: 'blur' },
  ],
  manager: [
    { required: true, message: '请选择或输入客户经理', trigger: 'change' },
    { max: 50, message: '客户经理最多 50 个字符', trigger: 'change' },
  ],
  phone: [{ max: 20, message: '手机号最多 20 个字符', trigger: 'blur' }],
  products: [{ max: 2000, message: '持有产品最多 2000 个字符', trigger: 'blur' }],
}

async function loadManagers() {
  try {
    managers.value = (await fetchManagers()) || []
  } catch {
    managers.value = []
  }
}

async function loadClient() {
  loading.value = true
  try {
    // 先调用详情接口，把当前客户信息填进表单
    const data = await fetchClientDetail(clientId)
    Object.assign(form, {
      client_no: data.client_no || '',
      name: data.name || '',
      gender: data.gender || '男',
      phone: data.phone || '',
      manager: data.manager || '',
      risk_level: data.risk_level || '稳健型',
      aum: Number(data.aum) || 0,
      products: data.products || '',
      status: data.status || '正常',
    })
  } catch {
    // 错误提示由 axios 拦截器统一处理，加载失败就返回列表
    router.replace('/clients')
  } finally {
    loading.value = false
  }
}

function goBack() {
  router.push('/clients')
}

async function handleSave() {
  if (saving.value) return

  const valid = await formRef.value?.validate().catch(() => false)
  if (!valid) return

  saving.value = true
  try {
    // 后端接口：POST /api/v1/clients/modifyClient/{id}
    await updateClient(clientId, {
      client_no: String(form.client_no || '').trim(),
      name: String(form.name || '').trim(),
      gender: form.gender,
      phone: String(form.phone || '').trim() || null,
      manager: String(form.manager || '').trim(),
      risk_level: form.risk_level,
      aum: Number(form.aum) || 0,
      products: String(form.products || '').trim(),
      status: form.status,
    })

    ElMessage.success('修改客户成功')
    router.push('/clients')
  } catch {
    // 错误提示由 axios 拦截器统一处理
  } finally {
    saving.value = false
  }
}

onMounted(() => {
  loadManagers()
  loadClient()
})
</script>

<template>
  <div class="edit-page">
    <header class="edit-head">
      <div>
        <span class="edit-head__eyebrow">CLIENT PROFILE</span>
        <h1>修改客户</h1>
        <p>修改客户档案、风险评级与资产配置信息。</p>
      </div>
      <el-button :icon="ArrowLeft" @click="goBack">返回客户列表</el-button>
    </header>

    <section v-loading="loading" class="edit-card">
      <el-form
        ref="formRef"
        class="edit-form"
        :model="form"
        :rules="rules"
        label-width="100px"
      >
        <el-row :gutter="16">
          <el-col :span="12">
            <el-form-item label="客户编号" prop="client_no">
              <el-input
                v-model="form.client_no"
                placeholder="如 C20260009"
                maxlength="30"
                disabled
              />
              <div class="field-hint">客户编号不可修改</div>
            </el-form-item>
          </el-col>

          <el-col :span="12">
            <el-form-item label="客户姓名" prop="name">
              <el-input
                v-model="form.name"
                placeholder="请输入姓名"
                maxlength="50"
              />
            </el-form-item>
          </el-col>

          <el-col :span="12">
            <el-form-item label="性别" prop="gender">
              <el-select v-model="form.gender">
                <el-option label="男" value="男" />
                <el-option label="女" value="女" />
              </el-select>
            </el-form-item>
          </el-col>

          <el-col :span="12">
            <el-form-item label="手机号" prop="phone">
              <el-input
                v-model="form.phone"
                placeholder="选填"
                maxlength="20"
              />
            </el-form-item>
          </el-col>

          <el-col :span="12">
            <el-form-item label="客户经理" prop="manager">
              <el-select
                v-model="form.manager"
                filterable
                allow-create
                default-first-option
                placeholder="选择或输入客户经理"
              >
                <el-option
                  v-for="name in managers"
                  :key="name"
                  :label="name"
                  :value="name"
                />
              </el-select>
            </el-form-item>
          </el-col>

          <el-col :span="12">
            <el-form-item label="风险评级" prop="risk_level">
              <el-select v-model="form.risk_level">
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
                v-model="form.aum"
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
              <el-select v-model="form.status">
                <el-option label="正常" value="正常" />
                <el-option label="待跟进" value="待跟进" />
              </el-select>
            </el-form-item>
          </el-col>

          <el-col :span="24">
            <el-form-item label="持有产品" prop="products">
              <el-input
                v-model="form.products"
                placeholder="多个产品用英文逗号分隔，如：稳健理财A,债券基金"
                maxlength="2000"
              />
            </el-form-item>
          </el-col>
        </el-row>

        <footer class="edit-actions">
          <el-button @click="goBack">取消</el-button>
          <el-button
            type="primary"
            :loading="saving"
            :disabled="loading"
            @click="handleSave"
          >
            保存修改
          </el-button>
        </footer>
      </el-form>
    </section>
  </div>
</template>

<style scoped>
.edit-page {
  display: flex;
  flex-direction: column;
  gap: 18px;
}

.edit-head {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  gap: 20px;
}

.edit-head__eyebrow {
  font-size: 9.5px;
  font-weight: 600;
  letter-spacing: 0.2em;
  color: #1d4ed8;
}

.edit-head h1 {
  margin-top: 6px;
  font-size: 24px;
  font-weight: 650;
  letter-spacing: -0.02em;
  color: #0f172a;
}

.edit-head p {
  margin-top: 6px;
  font-size: 12px;
  color: #8492a6;
}

.edit-card {
  width: 100%;
  max-width: 980px;
  padding: 24px;
  border: 1px solid #eef2f8;
  border-radius: 18px;
  background: #fff;
  box-shadow: 0 10px 30px rgb(15 23 42 / 4%);
}

.edit-form :deep(.el-form-item) {
  margin-bottom: 18px;
}

.edit-form :deep(.el-select),
.edit-form :deep(.el-input-number) {
  width: 100%;
}

.field-hint {
  margin-top: 4px;
  font-size: 11px;
  line-height: 1.4;
  color: #94a3b8;
}

.edit-actions {
  display: flex;
  justify-content: flex-end;
  gap: 10px;
  margin-top: 4px;
  padding-top: 18px;
  border-top: 1px solid #f2f5fa;
}

@media (max-width: 760px) {
  .edit-head {
    align-items: flex-start;
    flex-direction: column;
  }

  .edit-card {
    padding: 16px;
  }
}
</style>
