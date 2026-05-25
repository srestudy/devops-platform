<template>
  <div>
    <el-card>
      <template #header>
        <div class="card-header">
          <span>云账号管理</span>
          <el-button type="primary" @click="handleAdd">新增账号</el-button>
        </div>
      </template>

      <el-table :data="tableData" v-loading="loading" border>
        <el-table-column prop="name" label="名称" />
        <el-table-column prop="provider" label="厂商">
          <template #default="{ row }">
            <el-tag>{{ providerMap[row.provider] || row.provider }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="account_id" label="账号ID" />
        <el-table-column prop="region" label="默认区域" />
        <el-table-column prop="status" label="状态">
          <template #default="{ row }">
            <el-tag :type="row.status ? 'success' : 'danger'">{{ row.status ? '启用' : '禁用' }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="260">
          <template #default="{ row }">
            <el-button type="success" link @click="handleSync(row)">同步资源</el-button>
            <el-button type="primary" link @click="handleEdit(row)">编辑</el-button>
            <el-button type="danger" link @click="handleDelete(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <el-dialog v-model="dialogVisible" :title="dialogTitle" width="600px">
      <el-form :model="form" :rules="rules" ref="formRef" label-width="120px">
        <el-form-item label="名称" prop="name">
          <el-input v-model="form.name" />
        </el-form-item>
        <el-form-item label="云厂商" prop="provider">
          <el-select v-model="form.provider">
            <el-option label="阿里云" value="aliyun" />
            <el-option label="腾讯云" value="tencent" />
            <el-option label="AWS" value="aws" />
            <el-option label="华为云" value="huawei" />
          </el-select>
        </el-form-item>
        <el-form-item label="账号ID" prop="account_id">
          <el-input v-model="form.account_id" />
        </el-form-item>
        <el-form-item label="AccessKey" prop="access_key">
          <el-input v-model="form.access_key" />
        </el-form-item>
        <el-form-item label="SecretKey" prop="secret_key">
          <el-input v-model="form.secret_key" type="password" show-password />
        </el-form-item>
        <el-form-item label="默认区域">
          <el-input v-model="form.region" placeholder="cn-hangzhou" />
        </el-form-item>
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

const providerMap: Record<string, string> = { aliyun: '阿里云', tencent: '腾讯云', aws: 'AWS', huawei: '华为云' }
const loading = ref(false)
const tableData = ref([])

const dialogVisible = ref(false)
const dialogTitle = ref('')
const isEdit = ref(false)
const formRef = ref()
const form = reactive<any>({ name: '', provider: 'aliyun', account_id: '', access_key: '', secret_key: '', region: 'cn-hangzhou', description: '', status: true })
const rules = {
  name: [{ required: true, message: '请输入名称', trigger: 'blur' }],
  provider: [{ required: true, message: '请选择厂商', trigger: 'change' }],
  account_id: [{ required: true, message: '请输入账号ID', trigger: 'blur' }],
  access_key: [{ required: true, message: '请输入AccessKey', trigger: 'blur' }],
  secret_key: [{ required: true, message: '请输入SecretKey', trigger: 'blur' }],
}
const currentId = ref(0)

const fetchData = async () => {
  loading.value = true
  try {
    const res: any = await request.get('/cost/accounts/', { params: { page_size: 1000 } })
    tableData.value = res.data.results
  } finally {
    loading.value = false
  }
}

const handleAdd = () => {
  isEdit.value = false
  dialogTitle.value = '新增账号'
  Object.assign(form, { name: '', provider: 'aliyun', account_id: '', access_key: '', secret_key: '', region: 'cn-hangzhou', description: '', status: true })
  dialogVisible.value = true
}

const handleEdit = (row: any) => {
  isEdit.value = true
  dialogTitle.value = '编辑账号'
  currentId.value = row.id
  Object.assign(form, { name: row.name, provider: row.provider, account_id: row.account_id, access_key: '', secret_key: '', region: row.region, description: row.description, status: row.status })
  dialogVisible.value = true
}

const handleDelete = async (row: any) => {
  await ElMessageBox.confirm('确定删除吗？', '提示', { type: 'warning' })
  await request.delete(`/cost/accounts/${row.id}/`)
  ElMessage.success('删除成功')
  fetchData()
}

const handleSync = async (row: any) => {
  try {
    const res: any = await request.post(`/cost/accounts/${row.id}/sync/`)
    ElMessage.success(res.message)
  } catch (e: any) {
    ElMessage.error(e.message || '同步失败')
  }
}

const handleSubmit = async () => {
  const valid = await formRef.value?.validate().catch(() => false)
  if (!valid) return
  if (isEdit.value) {
    await request.put(`/cost/accounts/${currentId.value}/`, form)
  } else {
    await request.post('/cost/accounts/', form)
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
