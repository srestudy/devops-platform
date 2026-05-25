<template>
  <div>
    <el-card>
      <template #header>
        <div class="card-header">
          <span>模板管理</span>
          <el-button type="primary" @click="handleAdd">新增模板</el-button>
        </div>
      </template>

      <el-form :inline="true" :model="queryForm" class="search-form">
        <el-form-item>
          <el-input v-model="queryForm.keyword" placeholder="名称/编码" clearable />
        </el-form-item>
        <el-form-item>
          <el-select v-model="queryForm.type" placeholder="类型" clearable>
            <el-option label="Jenkinsfile" value="jenkinsfile" />
            <el-option label="Dockerfile" value="dockerfile" />
            <el-option label="K8s YAML" value="k8s_yaml" />
            <el-option label="Shell脚本" value="shell" />
            <el-option label="SQL脚本" value="sql" />
            <el-option label="配置文件" value="config" />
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
        <el-table-column prop="type" label="类型" />
        <el-table-column prop="version" label="版本" width="100" />
        <el-table-column prop="status" label="状态">
          <template #default="{ row }">
            <el-tag :type="row.status ? 'success' : 'danger'">{{ row.status ? '启用' : '禁用' }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="260">
          <template #default="{ row }">
            <el-button type="primary" link @click="handleRender(row)">渲染测试</el-button>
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

    <el-dialog v-model="dialogVisible" :title="dialogTitle" width="800px">
      <el-form :model="form" :rules="rules" ref="formRef" label-width="100px">
        <el-form-item label="名称" prop="name">
          <el-input v-model="form.name" />
        </el-form-item>
        <el-form-item label="编码" prop="code">
          <el-input v-model="form.code" :disabled="isEdit" />
        </el-form-item>
        <el-form-item label="类型" prop="type">
          <el-select v-model="form.type">
            <el-option label="Jenkinsfile" value="jenkinsfile" />
            <el-option label="Dockerfile" value="dockerfile" />
            <el-option label="K8s YAML" value="k8s_yaml" />
            <el-option label="Shell脚本" value="shell" />
            <el-option label="SQL脚本" value="sql" />
            <el-option label="配置文件" value="config" />
          </el-select>
        </el-form-item>
        <el-form-item label="变量定义">
          <el-input v-model="form.variables" type="textarea" :rows="3" placeholder='{"app_name": "string", "branch": "string"}' />
        </el-form-item>
        <el-form-item label="模板内容" prop="content">
          <el-input v-model="form.content" type="textarea" :rows="15" />
        </el-form-item>
        <el-form-item label="版本">
          <el-input v-model="form.version" />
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

    <el-dialog v-model="renderVisible" title="渲染测试" width="700px">
      <el-form label-width="100px">
        <el-form-item label="变量(JSON)">
          <el-input v-model="renderVars" type="textarea" :rows="4" placeholder='{"app_name": "myapp", "branch": "main"}' />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="doRender">渲染</el-button>
        </el-form-item>
        <el-form-item label="结果">
          <pre class="render-result">{{ renderResult }}</pre>
        </el-form-item>
      </el-form>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import request from '@/utils/request'

const loading = ref(false)
const tableData = ref([])
const queryForm = reactive<any>({ keyword: '', type: '' })
const pagination = reactive({ page: 1, page_size: 10, total: 0 })

const dialogVisible = ref(false)
const dialogTitle = ref('')
const isEdit = ref(false)
const formRef = ref()
const form = reactive<any>({ name: '', code: '', type: 'jenkinsfile', content: '', variables: '{}', version: '1.0.0', description: '', status: true })
const rules = {
  name: [{ required: true, message: '请输入名称', trigger: 'blur' }],
  code: [{ required: true, message: '请输入编码', trigger: 'blur' }],
  content: [{ required: true, message: '请输入模板内容', trigger: 'blur' }],
}
const currentId = ref(0)

const renderVisible = ref(false)
const renderVars = ref('{}')
const renderResult = ref('')
const renderId = ref(0)

const fetchData = async () => {
  loading.value = true
  try {
    const res: any = await request.get('/repository/templates/', { params: { page: pagination.page, page_size: pagination.page_size, ...queryForm } })
    tableData.value = res.data.results
    pagination.total = res.data.total
  } finally {
    loading.value = false
  }
}

const handleSearch = () => { pagination.page = 1; fetchData() }
const resetQuery = () => { Object.assign(queryForm, { keyword: '', type: '' }); handleSearch() }

const handleAdd = () => {
  isEdit.value = false
  dialogTitle.value = '新增模板'
  Object.assign(form, { name: '', code: '', type: 'jenkinsfile', content: '', variables: '{}', version: '1.0.0', description: '', status: true })
  dialogVisible.value = true
}

const handleEdit = (row: any) => {
  isEdit.value = true
  dialogTitle.value = '编辑模板'
  currentId.value = row.id
  Object.assign(form, { name: row.name, code: row.code, type: row.type, content: row.content, variables: JSON.stringify(row.variables || {}), version: row.version, description: row.description, status: row.status })
  dialogVisible.value = true
}

const handleDelete = async (row: any) => {
  await ElMessageBox.confirm('确定删除吗？', '提示', { type: 'warning' })
  await request.delete(`/repository/templates/${row.id}/`)
  ElMessage.success('删除成功')
  fetchData()
}

const handleRender = (row: any) => {
  renderId.value = row.id
  renderVars.value = '{}'
  renderResult.value = ''
  renderVisible.value = true
}

const doRender = async () => {
  try {
    const vars = JSON.parse(renderVars.value)
    const res: any = await request.post(`/repository/templates/${renderId.value}/render/`, { variables: vars })
    renderResult.value = res.data
  } catch (e: any) {
    renderResult.value = '渲染失败: ' + (e.message || e)
  }
}

const handleSubmit = async () => {
  const valid = await formRef.value?.validate().catch(() => false)
  if (!valid) return
  const payload = { ...form }
  try { payload.variables = JSON.parse(payload.variables) } catch { payload.variables = {} }
  if (isEdit.value) {
    await request.put(`/repository/templates/${currentId.value}/`, payload)
  } else {
    await request.post('/repository/templates/', payload)
  }
  ElMessage.success(isEdit.value ? '更新成功' : '创建成功')
  dialogVisible.value = false
  fetchData()
}

onMounted(fetchData)
</script>

<style scoped>
.card-header { display: flex; justify-content: space-between; align-items: center; }
.search-form { margin-bottom: 20px; }
.render-result {
  background: #1e1e1e;
  color: #d4d4d4;
  padding: 15px;
  border-radius: 4px;
  max-height: 400px;
  overflow-y: auto;
  font-family: 'Courier New', monospace;
  font-size: 13px;
  white-space: pre-wrap;
  word-break: break-all;
}
</style>
