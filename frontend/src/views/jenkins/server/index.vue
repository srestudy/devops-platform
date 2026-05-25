<template>
  <div>
    <el-card>
      <template #header>
        <div class="card-header">
          <span>Jenkins 服务器配置</span>
          <el-button type="primary" @click="handleAdd">新增服务器</el-button>
        </div>
      </template>
      
      <el-table :data="tableData" v-loading="loading" border stripe>
        <el-table-column prop="name" label="名称" min-width="120" />
        <el-table-column prop="url" label="Jenkins URL" min-width="200" show-overflow-tooltip />
        <el-table-column prop="username" label="用户名" width="120" />
        <el-table-column prop="status" label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="row.status === 'online' ? 'success' : 'danger'">
              {{ row.status === 'online' ? '在线' : '离线' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="description" label="描述" min-width="150" show-overflow-tooltip />
        <el-table-column label="操作" width="250" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" link @click="handleTest(row)">测试连接</el-button>
            <el-button type="primary" link @click="handleEdit(row)">编辑</el-button>
            <el-button type="danger" link @click="handleDelete(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>
    
    <el-dialog v-model="dialogVisible" :title="dialogTitle" width="600px">
      <el-form :model="form" :rules="rules" ref="formRef" label-width="100px">
        <el-form-item label="名称" prop="name">
          <el-input v-model="form.name" placeholder="请输入服务器名称" />
        </el-form-item>
        <el-form-item label="Jenkins URL" prop="url">
          <el-input v-model="form.url" placeholder="例如: http://jenkins.example.com" />
        </el-form-item>
        <el-form-item label="用户名" prop="username">
          <el-input v-model="form.username" placeholder="Jenkins 用户名" />
        </el-form-item>
        <el-form-item label="API Token" prop="api_token">
          <el-input v-model="form.api_token" type="password" show-password autocomplete="new-password" placeholder="Jenkins API Token" />
        </el-form-item>
        <el-form-item label="描述">
          <el-input v-model="form.description" type="textarea" :rows="3" placeholder="请输入描述" />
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
import { getServers, createServer, updateServer, deleteServer, testServer } from '@/api/jenkins'

const loading = ref(false)
const tableData = ref([])
const dialogVisible = ref(false)
const dialogTitle = ref('')
const formRef = ref()
const form = reactive<any>({
  name: '',
  url: '',
  username: '',
  api_token: '',
  description: '',
})
const rules = {
  name: [{ required: true, message: '请输入服务器名称', trigger: 'blur' }],
  url: [{ required: true, message: '请输入 Jenkins URL', trigger: 'blur' }],
  username: [{ required: true, message: '请输入用户名', trigger: 'blur' }],
  api_token: [{ required: true, message: '请输入 API Token', trigger: 'blur' }],
}

const currentId = ref(0)

const fetchData = async () => {
  loading.value = true
  try {
    const res: any = await getServers()
    tableData.value = res.data.results || res.data || []
  } finally {
    loading.value = false
  }
}

const handleAdd = () => {
  dialogTitle.value = '新增服务器'
  Object.assign(form, { name: '', url: '', username: '', api_token: '', description: '' })
  dialogVisible.value = true
}

const handleEdit = (row: any) => {
  dialogTitle.value = '编辑服务器'
  currentId.value = row.id
  Object.assign(form, { ...row, api_token: '' })
  dialogVisible.value = true
}

const handleDelete = async (row: any) => {
  await ElMessageBox.confirm(`确定删除服务器 ${row.name} 吗？`, '提示', { type: 'warning' })
  await deleteServer(row.id)
  ElMessage.success('删除成功')
  fetchData()
}

const handleTest = async (row: any) => {
  try {
    await testServer(row.id)
    ElMessage.success('连接测试成功')
  } catch (e) {
    ElMessage.error('连接测试失败')
  }
}

const handleSubmit = async () => {
  const valid = await formRef.value?.validate().catch(() => false)
  if (!valid) return
  
  try {
    if (currentId.value) {
      await updateServer(currentId.value, form)
    } else {
      await createServer(form)
    }
    ElMessage.success(currentId.value ? '更新成功' : '创建成功')
    dialogVisible.value = false
    fetchData()
  } catch (e) {
    ElMessage.error('操作失败')
  }
}

onMounted(() => {
  fetchData()
})
</script>

<style scoped>
.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
</style>
