<script setup>
import { OfficeBuilding } from '@element-plus/icons-vue'

defineProps({
  collapsed: {
    type: Boolean,
    default: false,
  },
})
</script>

<template>
  <div class="brand-logo" :class="{ 'is-collapsed': collapsed }">
    <span class="brand-logo__mark">
      <el-icon :size="22"><OfficeBuilding /></el-icon>
    </span>
    <span v-if="!collapsed" class="brand-logo__text">
      <strong>恒信银行</strong>
      <span>客户管理系统</span>
    </span>
  </div>
</template>

<style scoped>
.brand-logo {
  display: flex;
  align-items: center;
  gap: 12px;
  min-width: 0;
  color: #fff;
}

.brand-logo__mark {
  display: grid;
  flex: none;
  place-items: center;
  width: 42px;
  height: 42px;
  border-radius: 13px;
  color: #0b1b3a;
  background: linear-gradient(135deg, #f0d9a8 0%, #c8a35a 58%, #a97c33 100%);
  box-shadow:
    0 10px 24px -10px rgba(200, 163, 90, 0.7),
    inset 0 1px 0 rgba(255, 255, 255, 0.45);
}

.brand-logo__text {
  display: flex;
  min-width: 0;
  flex-direction: column;
  line-height: 1.15;
}

.brand-logo__text strong {
  font-size: 18px;
  font-weight: 650;
  letter-spacing: 0.08em;
  white-space: nowrap;
}

.brand-logo__text span {
  margin-top: 3px;
  overflow: hidden;
  font-size: 10px;
  font-weight: 500;
  letter-spacing: 0.2em;
  color: rgba(255, 255, 255, 0.5);
  text-overflow: ellipsis;
  white-space: nowrap;
}

.brand-logo.is-collapsed {
  justify-content: center;
}
</style>
