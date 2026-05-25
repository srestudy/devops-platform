<template>
  <div class="app-config-page">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>应用配置变量</span>
          <el-button type="primary" @click="handleAdd" v-permission="'cmdb:appconfig:create'">新增配置</el-button>
        </div>
      </template>
      
      <el-form :inline="true" class="search-form">
        <el-form-item label="应用">
          <el-select v-model="searchForm.app" placeholder="选择应用" clearable filterable style="width: 200px">
            <el-option v-for="item in appList" :key="item.id" :label="item.name" :value="item.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="环境">
          <el-select v-model="searchForm.env" placeholder="选择环境" clearable style="width: 150px">
            <el-option v-for="item in envList" :key="item.id" :label="item.name" :value="item.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="类型">
          <el-select v-model="searchForm.config_type" placeholder="配置类型" clearable style="width: 150px">
            <el-option label="环境变量" value="env" />
            <el-option label="配置文件" value="file" />
            <el-option label="密钥" value="secret" />
            <el-option label="属性" value="property" />
          </el-select>
        </el-form-item>
        <el-form-item label="关键词">
          <el-input v-model="searchForm.keyword" placeholder="键/值" clearable style="width: 200px" />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleSearch">查询</el-button>
          <el-button @click="handleReset">重置</el-button>
        </el-form-item>
      </el-form>
      
      <el-table :data="tableData" v-loading="loading" border>
        <el-table-column prop="app_name" label="应用" width="150" />
        <el-table-column prop="env_name" label="环境" width="120">
          <template #default="{ row }">
            <el-tag v-if="row.env_name" size="small">{{ row.env_name }}</el-tag>
            <el-tag v-else type="info" size="small">全局</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="config_type" label="类型" width="100">
          <template #default="{ row }">
            <el-tag :type="configTypeColor(row.config_type)" size="small">{{ configTypeLabel(row.config_type) }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="key" label="键" width="200" show-overflow-tooltip />
        <el-table-column prop="value" label="值" min-width="200" show-overflow-tooltip>
          <template #default="{ row }">
            <span v-if="row.is_sensitive" class="sensitive-value">******</span>
            <span v-else>{{ row.value }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="description" label="描述" min-width="150" show-overflow-tooltip />
        <el-table-column prop="created_at" label="创建时间" width="160" />
        <el-table-column label="操作" width="150" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" link @click="handleEdit(row)" v-permission="'cmdb:appconfig:update'">编辑</el-button>
            <el-button type="danger" link @click="handleDelete(row)" v-permission="'cmdb:appconfig:delete'">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
      
      <el-pagination
        v-model:current-page="pagination.page"
        v-model:page-size="pagination.pageSize"
        :total="pagination.total"
        layout="total, sizes, prev, pager, next"
        :page-sizes="[10, 20, 50, 100]"
        @change="handleSearch"
        class="pagination"
      />
    </el-card>
    
    <!-- 新增/编辑弹窗 -->
    <el-dialog v-model="dialogVisible" :title="dialogTitle" width="600px">
      <el-form :model="form" :rules="rules" ref="formRef" label-width="100px">
        <el-form-item label="应用" prop="app">
          <el-select v-model="form.app" placeholder="选择应用" filterable style="width: 100%">
            <el-option v-for="item in appList" :key="item.id" :label="item.name" :value="item.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="环境">
          <el-select v-model="form.env" placeholder="全局配置（不选）" clearable style="width: 100%">
            <el-option v-for="item in envList" :key="item.id" :label="item.name" :value="item.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="配置类型" prop="config_type">
          <el-select v-model="form.config_type" placeholder="选择类型" style="width: 100%">
            <el-option label="环境变量" value="env" />
            <el-option label="配置文件" value="file" />
            <el-option label="密钥" value="secret" />
            <el-option label="属性" value="property" />
          </el-select>
        </el-form-item>
        <el-form-item label="键" prop="key">
          <el-input v-model="form.key" placeholder="配置键名" />
        </el-form-item>
        <el-form-item label="值" prop="value">
          <el-input v-model="form.value" type="textarea" :rows="3" placeholder="配置值" />
        </el-form-item>
        <el-form-item label="敏感信息">
          <el-switch v-model="form.is_sensitive" />
        </el-form-item>
        <el-form-item label="描述">
          <el-input v-model="form.description" type="textarea" :rows="2" placeholder="配置说明" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleSubmit" :loading="submitLoading">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { getApps, getEnvironments, getAppConfigs, createAppConfig, updateAppConfig, deleteAppConfig } from '@/api/cmdb'

const loading = ref(false)
const submitLoading = ref(false)
const dialogVisible = ref(false)
const dialogTitle = ref('新增配置')
const formRef = ref()
const tableData = ref([])
const appList = ref([])
const envList = ref([])

const searchForm = reactive({
  app: undefined as number | undefined,
  env: undefined as number | undefined,
  config_type: '',
  keyword: '',
})

const pagination = reactive({
  page: 1,
  pageSize: 20,
  total: 0,
})

const form = reactive({
  id: undefined as number | undefined,
  app: undefined as number | undefined,
  env: undefined as number | undefined,
  config_type: 'env',
  key: '',
  value: '',
  is_sensitive: false,
  description: '',
})

const rules = {
  app: [{ required: true, message: '请选择应用', trigger: 'change' }],
  config_type: [{ required: true, message: '请选择类型', trigger: 'change' }],
  key: [{ required: true, message: '请输入键', trigger: 'blur' }],
  value: [{ required: true, message: '请输入值', trigger: 'blur' }],
}

const configTypeLabel = (type: string) => {
  const map: Record<string, string> = { env: '环境变量', file: '配置文件', secret: '密钥', property: '属性' }
  return map[type] || type
}

const configTypeColor = (type: string) => {
  const map: Record<string, string> = { env: 'success', file: 'primary', secret: 'danger', property: 'warning' }
  return map[type] || ''
}

const fetchApps = async () => {
  const res: any = await getApps({ page_size: 1000 })
  appList.value = res.data?.results || res.data || []
}

const fetchEnvs = async () => {
  const res: any = await getEnvironments({ page_size: 1000 })
  envList.value = res.data?.results || res.data || []
}

const fetchData = async () => {
  loading.value = true
  try {
    const params = {
      page: pagination.page,
      page_size: pagination.pageSize,
      ...searchForm,
    }
    const res: any = await getAppConfigs(params)
    tableData.value = res.data?.results || res.data || []
    pagination.total = res.data?.count || 0
  } finally {
    loading.value = false
  }
}

const handleSearch = () => {
  pagination.page = 1
  fetchData()
}

const handleReset = () => {
  searchForm.app = undefined
  searchForm.env = undefined
  searchForm.config_type = ''
  searchForm.keyword = ''
  handleSearch()
}

const handleAdd = () => {
  dialogTitle.value = '新增配置'
  form.id = undefined
  form.app = undefined
  form.env = undefined
  form.config_type = 'env'
  form.key = ''
  form.value = ''
  form.is_sensitive = false
  form.description = ''
  dialogVisible.value = true
}

const handleEdit = (row: any) => {
  dialogTitle.value = '编辑配置'
  form.id = row.id
  form.app = row.app
  form.env = row.env
  form.config_type = row.config_type
  form.key = row.key
  form.value = row.value
  form.is_sensitive = row.is_sensitive
  form.description = row.description
  dialogVisible.value = true
}

const handleSubmit = async () => {
  const valid = await formRef.value?.validate().catch(() => false)
  if (!valid) return
  
  submitLoading.value = true
  try {
    const data = { ...form }
    if (!data.env) delete data.env
    if (form.id) {
      await updateAppConfig(form.id, data)
      ElMessage.success('更新成功')
    } else {
      await createAppConfig(data)
      ElMessage.success('创建成功')
    }
    dialogVisible.value = false
    fetchData()
  } finally {
    submitLoading.value = false
  }
}

const handleDelete = async (row: any) => {
  try {
    await ElMessageBox.confirm('确定删除该配置？', '提示', { type: 'warning' })
    await deleteAppConfig(row.id)
    ElMessage.success('删除成功')
    fetchData()
  } catch (e) {
    // cancel
  }
}

onMounted(() => {
  fetchApps()
  fetchEnvs()
  fetchData()
})
</script>

<style scoped>
.app-config-page {
  padding: 20px;
}
.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.search-form {
  margin-bottom: 20px;
}
.pagination {
  margin-top: 20px;
  justify-content: flex-end;
}
.sensitive-value {
  color: #909399;
  font-style: italic;
}
</style>
