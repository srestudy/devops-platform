<template>
  <div class="app-host-mapping-page">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>应用主机关联</span>
          <el-button type="primary" @click="handleAdd" v-permission="'cmdb:apphostmapping:create'">新增关联</el-button>
        </div>
      </template>
      
      <el-form :inline="true" class="search-form">
        <el-form-item label="应用">
          <el-select v-model="searchForm.app" placeholder="选择应用" clearable filterable style="width: 200px" @change="handleSearch">
            <el-option v-for="item in appList" :key="item.id" :label="item.name" :value="item.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="环境">
          <el-select v-model="searchForm.env" placeholder="选择环境" clearable style="width: 150px" @change="handleSearch">
            <el-option v-for="item in envList" :key="item.id" :label="item.name" :value="item.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="主机">
          <el-select v-model="searchForm.host" placeholder="选择主机" clearable filterable style="width: 200px" @change="handleSearch">
            <el-option v-for="item in hostList" :key="item.id" :label="`${item.name}(${item.ip})`" :value="item.id" />
          </el-select>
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
            <el-tag size="small">{{ row.env_name }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="host_name" label="主机名" width="150" />
        <el-table-column prop="host_ip" label="IP地址" width="140" />
        <el-table-column prop="deploy_path" label="部署路径" min-width="250" show-overflow-tooltip />
        <el-table-column prop="created_at" label="创建时间" width="160" />
        <el-table-column label="操作" width="150" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" link @click="handleEdit(row)" v-permission="'cmdb:apphostmapping:update'">编辑</el-button>
            <el-button type="danger" link @click="handleDelete(row)" v-permission="'cmdb:apphostmapping:delete'">删除</el-button>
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
    <el-dialog v-model="dialogVisible" :title="dialogTitle" width="550px">
      <el-form :model="form" :rules="rules" ref="formRef" label-width="100px">
        <el-form-item label="应用" prop="app">
          <el-select v-model="form.app" placeholder="选择应用" filterable style="width: 100%">
            <el-option v-for="item in appList" :key="item.id" :label="item.name" :value="item.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="环境" prop="env">
          <el-select v-model="form.env" placeholder="选择环境" style="width: 100%">
            <el-option v-for="item in envList" :key="item.id" :label="item.name" :value="item.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="主机" prop="host">
          <el-select v-model="form.host" placeholder="选择主机" filterable style="width: 100%">
            <el-option v-for="item in hostList" :key="item.id" :label="`${item.name}(${item.ip})`" :value="item.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="部署路径">
          <el-input v-model="form.deploy_path" placeholder="如 /opt/apps/myapp" />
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
import { getApps, getEnvironments, getHosts, getAppHostMappings, createAppHostMapping, updateAppHostMapping, deleteAppHostMapping } from '@/api/cmdb'

const loading = ref(false)
const submitLoading = ref(false)
const dialogVisible = ref(false)
const dialogTitle = ref('新增关联')
const formRef = ref()
const tableData = ref([])
const appList = ref([])
const envList = ref([])
const hostList = ref([])

const searchForm = reactive({
  app: undefined as number | undefined,
  env: undefined as number | undefined,
  host: undefined as number | undefined,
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
  host: undefined as number | undefined,
  deploy_path: '',
})

const rules = {
  app: [{ required: true, message: '请选择应用', trigger: 'change' }],
  env: [{ required: true, message: '请选择环境', trigger: 'change' }],
  host: [{ required: true, message: '请选择主机', trigger: 'change' }],
}

const fetchApps = async () => {
  const res: any = await getApps({ page_size: 1000 })
  appList.value = res.data?.results || res.data || []
}

const fetchEnvs = async () => {
  const res: any = await getEnvironments({ page_size: 1000 })
  envList.value = res.data?.results || res.data || []
}

const fetchHosts = async () => {
  const res: any = await getHosts({ page_size: 1000 })
  hostList.value = res.data?.results || res.data || []
}

const fetchData = async () => {
  loading.value = true
  try {
    const params = {
      page: pagination.page,
      page_size: pagination.pageSize,
      ...searchForm,
    }
    const res: any = await getAppHostMappings(params)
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
  searchForm.host = undefined
  handleSearch()
}

const handleAdd = () => {
  dialogTitle.value = '新增关联'
  form.id = undefined
  form.app = undefined
  form.env = undefined
  form.host = undefined
  form.deploy_path = ''
  dialogVisible.value = true
}

const handleEdit = (row: any) => {
  dialogTitle.value = '编辑关联'
  form.id = row.id
  form.app = row.app
  form.env = row.env
  form.host = row.host
  form.deploy_path = row.deploy_path
  dialogVisible.value = true
}

const handleSubmit = async () => {
  const valid = await formRef.value?.validate().catch(() => false)
  if (!valid) return
  
  submitLoading.value = true
  try {
    if (form.id) {
      await updateAppHostMapping(form.id, { ...form })
      ElMessage.success('更新成功')
    } else {
      await createAppHostMapping({ ...form })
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
    await ElMessageBox.confirm('确定删除该关联？', '提示', { type: 'warning' })
    await deleteAppHostMapping(row.id)
    ElMessage.success('删除成功')
    fetchData()
  } catch (e) {
    // cancel
  }
}

onMounted(() => {
  fetchApps()
  fetchEnvs()
  fetchHosts()
  fetchData()
})
</script>

<style scoped>
.app-host-mapping-page {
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
</style>
