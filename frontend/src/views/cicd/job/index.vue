<template>
  <div>
    <el-card>
      <template #header>
        <div class="card-header">
          <span>Job 管理</span>
          <el-button type="primary" @click="handleAdd">新增 Job</el-button>
        </div>
      </template>

      <el-form :inline="true" :model="queryForm" class="search-form">
        <el-form-item>
          <el-input v-model="queryForm.keyword" placeholder="名称/编码" clearable />
        </el-form-item>
        <el-form-item>
          <el-select v-model="queryForm.job_type" placeholder="类型" clearable>
            <el-option label="构建" value="build" />
            <el-option label="部署" value="deploy" />
            <el-option label="测试" value="test" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleSearch">查询</el-button>
          <el-button @click="resetQuery">重置</el-button>
        </el-form-item>
      </el-form>

      <el-table :data="tableData" v-loading="loading" border>
        <el-table-column prop="name" label="名称" />
        <el-table-column prop="code" label="编码" />
        <el-table-column prop="job_type" label="类型">
          <template #default="{ row }">
            <el-tag>{{ row.job_type === 'build' ? '构建' : row.job_type === 'deploy' ? '部署' : '测试' }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="app_name" label="应用" />
        <el-table-column prop="jenkins_server_name" label="Jenkins" />
        <el-table-column prop="jenkins_job_name" label="Jenkins Job" show-overflow-tooltip />
        <el-table-column prop="status" label="状态">
          <template #default="{ row }">
            <el-tag :type="row.status ? 'success' : 'danger'">{{ row.status ? '启用' : '禁用' }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="260">
          <template #default="{ row }">
            <el-button type="success" link @click="handleBuild(row)">构建</el-button>
            <el-button type="primary" link @click="handleEdit(row)">编辑</el-button>
            <el-button type="danger" link @click="handleDelete(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>

      <el-pagination
        v-model:current-page="pagination.page"
        v-model:page-size="pagination.page_size"
        :total="pagination.total"
        layout="total, sizes, prev, pager, next"
        @change="handleSearch"
        style="margin-top: 20px; justify-content: flex-end"
      />
    </el-card>

    <el-dialog v-model="dialogVisible" :title="dialogTitle" width="700px">
      <el-form :model="form" :rules="rules" ref="formRef" label-width="120px">
        <el-form-item label="名称" prop="name">
          <el-input v-model="form.name" />
        </el-form-item>
        <el-form-item label="编码" prop="code">
          <el-input v-model="form.code" :disabled="isEdit" />
        </el-form-item>
        <el-form-item label="类型" prop="job_type">
          <el-select v-model="form.job_type">
            <el-option label="构建" value="build" />
            <el-option label="部署" value="deploy" />
            <el-option label="测试" value="test" />
          </el-select>
        </el-form-item>
        <el-form-item label="关联应用">
          <el-select v-model="form.app" placeholder="选择应用" clearable>
            <el-option v-for="app in appList" :key="app.id" :label="app.name" :value="app.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="Jenkins服务器" prop="jenkins_server">
          <el-select v-model="form.jenkins_server">
            <el-option v-for="s in serverList" :key="s.id" :label="s.name" :value="s.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="Jenkins Job名" prop="jenkins_job_name">
          <el-input v-model="form.jenkins_job_name" placeholder="Jenkins上已有的Job名称" />
        </el-form-item>
        <el-form-item label="关联模板">
          <el-select v-model="form.template" placeholder="选择模板" clearable>
            <el-option v-for="t in templateList" :key="t.id" :label="t.name" :value="t.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="构建参数">
          <el-input v-model="form.parameters" type="textarea" :rows="3" placeholder='{"branch": "main", "env": "dev"}' />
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
import { useRouter } from 'vue-router'
import request from '@/utils/request'

const router = useRouter()
const loading = ref(false)
const tableData = ref([])
const queryForm = reactive<any>({ keyword: '', job_type: '' })
const pagination = reactive({ page: 1, page_size: 10, total: 0 })

const dialogVisible = ref(false)
const dialogTitle = ref('')
const isEdit = ref(false)
const formRef = ref()
const form = reactive<any>({ name: '', code: '', job_type: 'build', app: null, jenkins_server: null, jenkins_job_name: '', template: null, parameters: '{}', description: '', status: true })
const rules = {
  name: [{ required: true, message: '请输入名称', trigger: 'blur' }],
  code: [{ required: true, message: '请输入编码', trigger: 'blur' }],
  jenkins_server: [{ required: true, message: '请选择Jenkins服务器', trigger: 'change' }],
  jenkins_job_name: [{ required: true, message: '请输入Jenkins Job名', trigger: 'blur' }],
}
const currentId = ref(0)
const serverList = ref([])
const appList = ref([])
const templateList = ref([])

const fetchData = async () => {
  loading.value = true
  try {
    const res: any = await request.get('/cicd/jobs/', { params: { page: pagination.page, page_size: pagination.page_size, ...queryForm } })
    tableData.value = res.data.results
    pagination.total = res.data.total
  } finally {
    loading.value = false
  }
}

const handleSearch = () => { pagination.page = 1; fetchData() }
const resetQuery = () => { Object.assign(queryForm, { keyword: '', job_type: '' }); handleSearch() }

const handleAdd = () => {
  isEdit.value = false
  dialogTitle.value = '新增 Job'
  Object.assign(form, { name: '', code: '', job_type: 'build', app: null, jenkins_server: null, jenkins_job_name: '', template: null, parameters: '{}', description: '', status: true })
  dialogVisible.value = true
}

const handleEdit = (row: any) => {
  isEdit.value = true
  dialogTitle.value = '编辑 Job'
  currentId.value = row.id
  Object.assign(form, {
    name: row.name, code: row.code, job_type: row.job_type, app: row.app,
    jenkins_server: row.jenkins_server, jenkins_job_name: row.jenkins_job_name,
    template: row.template, parameters: JSON.stringify(row.parameters || {}),
    description: row.description, status: row.status
  })
  dialogVisible.value = true
}

const handleDelete = async (row: any) => {
  await ElMessageBox.confirm(`确定删除 ${row.name} 吗？`, '提示', { type: 'warning' })
  await request.delete(`/cicd/jobs/${row.id}/`)
  ElMessage.success('删除成功')
  fetchData()
}

const handleBuild = async (row: any) => {
  try {
    const res: any = await request.post(`/cicd/jobs/${row.id}/build/`)
    ElMessage.success(res.message)
    router.push(`/cicd/build`)
  } catch (e: any) {
    if (e.response?.status === 429) {
      ElMessage.warning('该Job正在构建中，请等待')
    } else {
      ElMessage.error(e.message || '构建失败')
    }
  }
}

const handleSubmit = async () => {
  const valid = await formRef.value?.validate().catch(() => false)
  if (!valid) return
  const payload = { ...form }
  try { payload.parameters = JSON.parse(payload.parameters) } catch { payload.parameters = {} }
  if (isEdit.value) {
    await request.put(`/cicd/jobs/${currentId.value}/`, payload)
  } else {
    await request.post('/cicd/jobs/', payload)
  }
  ElMessage.success(isEdit.value ? '更新成功' : '创建成功')
  dialogVisible.value = false
  fetchData()
}

onMounted(async () => {
  fetchData()
  const [servers, apps, templates] = await Promise.all([
    request.get('/jenkins/servers/', { params: { page_size: 1000 } }),
    request.get('/cmdb/apps/', { params: { page_size: 1000 } }),
    request.get('/repository/templates/', { params: { page_size: 1000 } }),
  ])
  serverList.value = (servers as any).data.results
  appList.value = (apps as any).data.results
  templateList.value = (templates as any).data.results
})
</script>

<style scoped>
.card-header { display: flex; justify-content: space-between; align-items: center; }
.search-form { margin-bottom: 20px; }
</style>
