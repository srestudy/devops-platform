<template>
  <div>
    <el-card>
      <template #header>
        <div class="card-header">
          <span>告警渠道</span>
          <el-button type="primary" @click="handleAdd">新增渠道</el-button>
        </div>
      </template>

      <el-table :data="tableData" v-loading="loading" border>
        <el-table-column prop="name" label="名称" />
        <el-table-column prop="channel_type" label="类型">
          <template #default="{ row }">
            <el-tag>{{ typeMap[row.channel_type] || row.channel_type }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="config" label="配置" show-overflow-tooltip>
          <template #default="{ row }">
            <span v-if="row.config">{{ JSON.stringify(row.config).slice(0, 50) }}...</span>
          </template>
        </el-table-column>
        <el-table-column prop="status" label="状态">
          <template #default="{ row }">
            <el-tag :type="row.status ? 'success' : 'danger'">{{ row.status ? '启用' : '禁用' }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="260">
          <template #default="{ row }">
            <el-button type="success" link @click="handleTest(row)">测试</el-button>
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
        <el-form-item label="类型" prop="channel_type">
          <el-select v-model="form.channel_type" @change="onTypeChange">
            <el-option label="Webhook" value="webhook" />
            <el-option label="钉钉" value="dingtalk" />
            <el-option label="企业微信" value="wechat" />
            <el-option label="飞书" value="lark" />
          </el-select>
        </el-form-item>
        <template v-if="form.channel_type === 'webhook'">
          <el-form-item label="URL">
            <el-input v-model="form.config.url" placeholder="https://example.com/webhook" />
          </el-form-item>
        </template>
        <template v-if="['dingtalk','wechat','lark'].includes(form.channel_type)">
          <el-form-item label="Webhook">
            <el-input v-model="form.config.webhook" placeholder="https://oapi.dingtalk.com/robot/send?access_token=xxx" />
          </el-form-item>
          <el-form-item label="Secret">
            <el-input v-model="form.config.secret" type="password" show-password />
          </el-form-item>
        </template>
        <el-form-item label="描述">
          <el-input v-model="form.description" type="textarea" />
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
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import request from '@/utils/request'

const typeMap: Record<string, string> = { webhook: 'Webhook', dingtalk: '钉钉', wechat: '企业微信', lark: '飞书' }
const loading = ref(false)
const tableData = ref([])

const dialogVisible = ref(false)
const dialogTitle = ref('')
const isEdit = ref(false)
const formRef = ref()
const form = reactive<any>({ name: '', channel_type: 'webhook', config: {}, description: '', status: true })
const rules = {
  name: [{ required: true, message: '请输入名称', trigger: 'blur' }],
  channel_type: [{ required: true, message: '请选择类型', trigger: 'change' }],
}
const currentId = ref(0)

const fetchData = async () => {
  loading.value = true
  try {
    const res: any = await request.get('/alert/channels/', { params: { page_size: 1000 } })
    tableData.value = res.data.results
  } finally {
    loading.value = false
  }
}

const handleAdd = () => {
  isEdit.value = false
  dialogTitle.value = '新增渠道'
  Object.assign(form, { name: '', channel_type: 'webhook', config: {}, description: '', status: true })
  dialogVisible.value = true
}

const handleEdit = (row: any) => {
  isEdit.value = true
  dialogTitle.value = '编辑渠道'
  currentId.value = row.id
  Object.assign(form, { name: row.name, channel_type: row.channel_type, config: row.config || {}, description: row.description, status: row.status })
  dialogVisible.value = true
}

const handleDelete = async (row: any) => {
  await ElMessageBox.confirm('确定删除吗？', '提示', { type: 'warning' })
  await request.delete(`/alert/channels/${row.id}/`)
  ElMessage.success('删除成功')
  fetchData()
}

const handleTest = async (row: any) => {
  try {
    const res: any = await request.post(`/alert/channels/${row.id}/test/`)
    ElMessage.success(res.message)
  } catch (e: any) {
    ElMessage.error(e.message || '测试失败')
  }
}

const onTypeChange = () => {
  form.config = {}
}

const handleSubmit = async () => {
  const valid = await formRef.value?.validate().catch(() => false)
  if (!valid) return
  if (isEdit.value) {
    await request.put(`/alert/channels/${currentId.value}/`, form)
  } else {
    await request.post('/alert/channels/', form)
  }
  ElMessage.success(isEdit.value ? '更新成功' : '创建成功')
  dialogVisible.value = false
  fetchData()
}

onMounted(fetchData)
</script>

<style scoped>
.card-header { display: flex; justify-content: space-between; align-items: center; }
</style>
