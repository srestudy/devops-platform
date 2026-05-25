<template>
  <div>
    <el-card>
      <template #header>
        <div class="card-header">
          <span>预算管理</span>
          <el-button type="primary" @click="handleAdd">新增预算</el-button>
        </div>
      </template>

      <el-table :data="tableData" v-loading="loading" border>
        <el-table-column prop="name" label="名称" />
        <el-table-column prop="period" label="周期">
          <template #default="{ row }">
            <el-tag>{{ periodMap[row.period] || row.period }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="amount" label="预算金额">
          <template #default="{ row }">¥{{ row.amount }}</template>
        </el-table-column>
        <el-table-column prop="alert_threshold" label="预警阈值" width="100">
          <template #default="{ row }">{{ row.alert_threshold }}%</template>
        </el-table-column>
        <el-table-column prop="status" label="状态">
          <template #default="{ row }">
            <el-tag :type="row.status ? 'success' : 'danger'">{{ row.status ? '启用' : '禁用' }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="260">
          <template #default="{ row }">
            <el-button type="success" link @click="handleUsage(row)">使用情况</el-button>
            <el-button type="primary" link @click="handleEdit(row)">编辑</el-button>
            <el-button type="danger" link @click="handleDelete(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <el-dialog v-model="dialogVisible" :title="dialogTitle" width="600px">
      <el-form :model="form" :rules="rules" ref="formRef" label-width="100px">
        <el-form-item label="名称" prop="name">
          <el-input v-model="form.name" />
        </el-form-item>
        <el-form-item label="周期" prop="period">
          <el-select v-model="form.period">
            <el-option label="月度" value="monthly" />
            <el-option label="季度" value="quarterly" />
            <el-option label="年度" value="yearly" />
          </el-select>
        </el-form-item>
        <el-form-item label="预算金额" prop="amount">
          <el-input-number v-model="form.amount" :min="0" :precision="2" />
        </el-form-item>
        <el-form-item label="预警阈值">
          <el-slider v-model="form.alert_threshold" :max="100" show-input />
        </el-form-item>
        <el-form-item label="告警渠道">
          <el-select v-model="form.alert_channels" multiple placeholder="选择渠道">
            <el-option v-for="c in channelList" :key="c.id" :label="c.name" :value="c.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="关联应用">
          <el-select v-model="form.apps" multiple placeholder="选择应用">
            <el-option v-for="a in appList" :key="a.id" :label="a.name" :value="a.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="关联环境">
          <el-select v-model="form.envs" multiple placeholder="选择环境">
            <el-option v-for="e in envList" :key="e.id" :label="e.name" :value="e.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="启用">
          <el-switch v-model="form.status" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleSubmit">确定</el-button>
      </template>
    </el-dialog>

    <el-dialog v-model="usageVisible" title="预算使用情况" width="500px">
      <div v-if="usageData">
        <div class="usage-row">
          <span>预算金额</span>
          <span class="amount">¥{{ usageData.budget.toFixed(2) }}</span>
        </div>
        <div class="usage-row">
          <span>已使用</span>
          <span class="amount">¥{{ usageData.used.toFixed(2) }}</span>
        </div>
        <div class="usage-row">
          <span>剩余</span>
          <span class="amount">¥{{ usageData.remaining.toFixed(2) }}</span>
        </div>
        <el-progress :percentage="Math.min(usageData.percent, 100)" :status="usageData.alert ? 'exception' : ''" />
        <div v-if="usageData.alert" class="alert-text">⚠️ 已超过预警阈值！</div>
      </div>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import request from '@/utils/request'
import { getApps } from '@/api/cmdb'

const periodMap: Record<string, string> = { monthly: '月度', quarterly: '季度', yearly: '年度' }
const loading = ref(false)
const tableData = ref([])

const dialogVisible = ref(false)
const dialogTitle = ref('')
const isEdit = ref(false)
const formRef = ref()
const form = reactive<any>({ name: '', period: 'monthly', amount: 10000, alert_threshold: 80, alert_channels: [], apps: [], envs: [], status: true })
const rules = {
  name: [{ required: true, message: '请输入名称', trigger: 'blur' }],
  period: [{ required: true, message: '请选择周期', trigger: 'change' }],
  amount: [{ required: true, message: '请输入金额', trigger: 'blur' }],
}
const currentId = ref(0)
const channelList = ref([])
const appList = ref([])
const envList = ref([])

const usageVisible = ref(false)
const usageData = ref<any>(null)

const fetchData = async () => {
  loading.value = true
  try {
    const res: any = await request.get('/cost/budgets/', { params: { page_size: 1000 } })
    tableData.value = res.data.results
  } finally {
    loading.value = false
  }
}

const handleAdd = () => {
  isEdit.value = false
  dialogTitle.value = '新增预算'
  Object.assign(form, { name: '', period: 'monthly', amount: 10000, alert_threshold: 80, alert_channels: [], apps: [], envs: [], status: true })
  dialogVisible.value = true
}

const handleEdit = (row: any) => {
  isEdit.value = true
  dialogTitle.value = '编辑预算'
  currentId.value = row.id
  Object.assign(form, { name: row.name, period: row.period, amount: row.amount, alert_threshold: row.alert_threshold, alert_channels: row.alert_channels || [], apps: row.apps || [], envs: row.envs || [], status: row.status })
  dialogVisible.value = true
}

const handleDelete = async (row: any) => {
  await ElMessageBox.confirm('确定删除吗？', '提示', { type: 'warning' })
  await request.delete(`/cost/budgets/${row.id}/`)
  ElMessage.success('删除成功')
  fetchData()
}

const handleUsage = async (row: any) => {
  const res: any = await request.get(`/cost/budgets/${row.id}/usage/`)
  usageData.value = res.data
  usageVisible.value = true
}

const handleSubmit = async () => {
  const valid = await formRef.value?.validate().catch(() => false)
  if (!valid) return
  if (isEdit.value) {
    await request.put(`/cost/budgets/${currentId.value}/`, form)
  } else {
    await request.post('/cost/budgets/', form)
  }
  ElMessage.success(isEdit.value ? '更新成功' : '创建成功')
  dialogVisible.value = false
  fetchData()
}

onMounted(async () => {
  fetchData()
  const [apps, envs, channels] = await Promise.all([
    getApps({ page_size: 1000 }),
    request.get('/cmdb/environments/', { params: { page_size: 1000 } }),
    request.get('/alert/channels/', { params: { page_size: 1000 } }),
  ])
  appList.value = (apps as any).data.results
  envList.value = (envs as any).data.results
  channelList.value = (channels as any).data.results
})
</script>

<style scoped>
.card-header { display: flex; justify-content: space-between; align-items: center; }
.usage-row { display: flex; justify-content: space-between; margin-bottom: 15px; font-size: 16px; }
.amount { font-weight: bold; color: #303133; }
.alert-text { color: #F56C6C; text-align: center; margin-top: 15px; font-size: 16px; }
</style>
