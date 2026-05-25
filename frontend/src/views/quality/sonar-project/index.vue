<template>
  <div>
    <el-card>
      <template #header>
        <div class="card-header">
          <span>SonarQube 项目</span>
          <el-button type="primary" @click="handleAdd">新增项目</el-button>
        </div>
      </template>

      <el-table :data="tableData" v-loading="loading" border>
        <el-table-column prop="name" label="名称" />
        <el-table-column prop="key" label="Key" />
        <el-table-column prop="app_name" label="关联应用" />
        <el-table-column prop="sonar_url" label="Sonar地址" show-overflow-tooltip />
        <el-table-column prop="status" label="状态">
          <template #default="{ row }">
            <el-tag :type="row.status ? 'success' : 'danger'">{{ row.status ? '启用' : '禁用' }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="260">
          <template #default="{ row }">
            <el-button type="success" link @click="handleSync(row)">同步</el-button>
            <el-button type="primary" link @click="handleEdit(row)">编辑</el-button>
            <el-button type="danger" link @click="handleDelete(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <el-dialog v-model="dialogVisible" :title="dialogTitle" width="600px">
      <el-form :model="form" :rules="rules" ref="formRef" label-width="120px">
        <el-form-item label="项目名称" prop="name">
          <el-input v-model="form.name" />
        </el-form-item>
        <el-form-item label="项目Key" prop="key">
          <el-input v-model="form.key" />
        </el-form-item>
        <el-form-item label="关联应用" prop="app">
          <el-select v-model="form.app">
            <el-option v-for="app in appList" :key="app.id" :label="app.name" :value="app.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="Sonar地址" prop="sonar_url">
          <el-input v-model="form.sonar_url" placeholder="https://sonar.example.com" />
        </el-form-item>
        <el-form-item label="Sonar Token" prop="sonar_token">
          <el-input v-model="form.sonar_token" type="password" show-password />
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
import { getApps } from '@/api/cmdb'

const loading = ref(false)
const tableData = ref([])

const dialogVisible = ref(false)
const dialogTitle = ref('')
const isEdit = ref(false)
const formRef = ref()
const form = reactive<any>({ name: '', key: '', app: null, sonar_url: '', sonar_token: '', description: '', status: true })
const rules = {
  name: [{ required: true, message: '请输入名称', trigger: 'blur' }],
  key: [{ required: true, message: '请输入Key', trigger: 'blur' }],
  app: [{ required: true, message: '请选择应用', trigger: 'change' }],
  sonar_url: [{ required: true, message: '请输入地址', trigger: 'blur' }],
  sonar_token: [{ required: true, message: '请输入Token', trigger: 'blur' }],
}
const currentId = ref(0)
const appList = ref([])

const fetchData = async () => {
  loading.value = true
  try {
    const res: any = await request.get('/quality/sonar-projects/', { params: { page_size: 1000 } })
    tableData.value = res.data.results
  } finally {
    loading.value = false
  }
}

const handleAdd = () => {
  isEdit.value = false
  dialogTitle.value = '新增项目'
  Object.assign(form, { name: '', key: '', app: null, sonar_url: '', sonar_token: '', description: '', status: true })
  dialogVisible.value = true
}

const handleEdit = (row: any) => {
  isEdit.value = true
  dialogTitle.value = '编辑项目'
  currentId.value = row.id
  Object.assign(form, { name: row.name, key: row.key, app: row.app, sonar_url: row.sonar_url, sonar_token: '', description: row.description, status: row.status })
  dialogVisible.value = true
}

const handleDelete = async (row: any) => {
  await ElMessageBox.confirm('确定删除吗？', '提示', { type: 'warning' })
  await request.delete(`/quality/sonar-projects/${row.id}/`)
  ElMessage.success('删除成功')
  fetchData()
}

const handleSync = async (row: any) => {
  try {
    const res: any = await request.post(`/quality/sonar-projects/${row.id}/sync/`, { version: 'latest' })
    ElMessage.success('同步成功')
  } catch (e: any) {
    ElMessage.error(e.message || '同步失败')
  }
}

const handleSubmit = async () => {
  const valid = await formRef.value?.validate().catch(() => false)
  if (!valid) return
  if (isEdit.value) {
    await request.put(`/quality/sonar-projects/${currentId.value}/`, form)
  } else {
    await request.post('/quality/sonar-projects/', form)
  }
  ElMessage.success(isEdit.value ? '更新成功' : '创建成功')
  dialogVisible.value = false
  fetchData()
}

onMounted(async () => {
  fetchData()
  const res: any = await getApps({ page_size: 1000 })
  appList.value = res.data.results
})
</script>

<style scoped>
.card-header { display: flex; justify-content: space-between; align-items: center; }
</style>
