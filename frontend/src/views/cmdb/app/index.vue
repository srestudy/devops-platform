<template>
  <div>
    <el-card>
      <template #header>
        <div class="card-header">
          <span>应用管理</span>
          <el-button type="primary" @click="handleAdd">新增应用</el-button>
        </div>
      </template>

      <el-form :inline="true" :model="queryForm" class="search-form">
        <el-form-item>
          <el-input v-model="queryForm.keyword" placeholder="名称/编码" clearable />
        </el-form-item>
        <el-form-item>
          <el-select v-model="queryForm.app_type" placeholder="类型" clearable>
            <el-option label="Java" value="java" />
            <el-option label="Go" value="go" />
            <el-option label="Node.js" value="node" />
            <el-option label="Python" value="python" />
            <el-option label="PHP" value="php" />
            <el-option label="其他" value="other" />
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
        <el-table-column prop="app_type" label="类型">
          <template #default="{ row }">
            <el-tag>{{ typeMap[row.app_type] || row.app_type }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="product_name" label="产品" />
        <el-table-column prop="git_url" label="Git地址" show-overflow-tooltip />
        <el-table-column prop="status" label="状态">
          <template #default="{ row }">
            <el-tag :type="row.status ? 'success' : 'danger'">{{ row.status ? '启用' : '禁用' }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="280">
          <template #default="{ row }">
            <el-button type="primary" link @click="handleEdit(row)">编辑</el-button>
            <el-button type="info" link @click="goDetail(row)">详情</el-button>
            <el-button type="warning" link @click="goConfig(row)">配置</el-button>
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

    <el-dialog v-model="dialogVisible" :title="dialogTitle" width="600px">
      <el-form :model="form" :rules="rules" ref="formRef" label-width="100px">
        <el-form-item label="名称" prop="name">
          <el-input v-model="form.name" />
        </el-form-item>
        <el-form-item label="编码" prop="code">
          <el-input v-model="form.code" :disabled="isEdit" />
        </el-form-item>
        <el-form-item label="产品" prop="product">
          <el-select v-model="form.product" placeholder="选择产品">
            <el-option v-for="p in productList" :key="p.id" :label="p.name" :value="p.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="类型" prop="app_type">
          <el-select v-model="form.app_type">
            <el-option label="Java" value="java" />
            <el-option label="Go" value="go" />
            <el-option label="Node.js" value="node" />
            <el-option label="Python" value="python" />
            <el-option label="PHP" value="php" />
            <el-option label="其他" value="other" />
          </el-select>
        </el-form-item>
        <el-form-item label="Git地址">
          <el-input v-model="form.git_url" />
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
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import request from '@/utils/request'

const router = useRouter()
const typeMap: Record<string, string> = { java: 'Java', go: 'Go', node: 'Node.js', python: 'Python', php: 'PHP', other: '其他' }

const loading = ref(false)
const tableData = ref([])
const queryForm = reactive<any>({ keyword: '', app_type: '' })
const pagination = reactive({ page: 1, page_size: 10, total: 0 })

const dialogVisible = ref(false)
const dialogTitle = ref('')
const isEdit = ref(false)
const formRef = ref()
const form = reactive<any>({ name: '', code: '', product: null, app_type: 'java', git_url: '', description: '', status: true })
const rules = {
  name: [{ required: true, message: '请输入名称', trigger: 'blur' }],
  code: [{ required: true, message: '请输入编码', trigger: 'blur' }],
  product: [{ required: true, message: '请选择产品', trigger: 'change' }],
}
const currentId = ref(0)
const productList = ref([])

const fetchData = async () => {
  loading.value = true
  try {
    const res: any = await request.get('/cmdb/apps/', { params: { page: pagination.page, page_size: pagination.page_size, ...queryForm } })
    tableData.value = res.data.results
    pagination.total = res.data.total
  } finally {
    loading.value = false
  }
}

const handleSearch = () => { pagination.page = 1; fetchData() }
const resetQuery = () => { Object.assign(queryForm, { keyword: '', app_type: '' }); handleSearch() }

const handleAdd = () => {
  isEdit.value = false
  dialogTitle.value = '新增应用'
  Object.assign(form, { name: '', code: '', product: null, app_type: 'java', git_url: '', description: '', status: true })
  dialogVisible.value = true
}

const handleEdit = (row: any) => {
  isEdit.value = true
  dialogTitle.value = '编辑应用'
  currentId.value = row.id
  Object.assign(form, { name: row.name, code: row.code, product: row.product, app_type: row.app_type, git_url: row.git_url, description: row.description, status: row.status })
  dialogVisible.value = true
}

const handleDelete = async (row: any) => {
  await ElMessageBox.confirm(`确定删除 ${row.name} 吗？`, '提示', { type: 'warning' })
  await request.delete(`/cmdb/apps/${row.id}/`)
  ElMessage.success('删除成功')
  fetchData()
}

const goDetail = (row: any) => {
  router.push({ path: '/cmdb/app-detail', query: { id: row.id } })
}

const goConfig = (row: any) => {
  router.push({ path: '/cmdb/app-config', query: { app: row.id } })
}

const handleSubmit = async () => {
  const valid = await formRef.value?.validate().catch(() => false)
  if (!valid) return
  if (isEdit.value) {
    await request.put(`/cmdb/apps/${currentId.value}/`, form)
  } else {
    await request.post('/cmdb/apps/', form)
  }
  ElMessage.success(isEdit.value ? '更新成功' : '创建成功')
  dialogVisible.value = false
  fetchData()
}

onMounted(async () => {
  fetchData()
  const res: any = await request.get('/cmdb/products/', { params: { page_size: 1000 } })
  productList.value = res.data.results
})
</script>

<style scoped>
.card-header { display: flex; justify-content: space-between; align-items: center; }
.search-form { margin-bottom: 20px; }
</style>
