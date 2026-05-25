<template>
  <div>
    <el-card>
      <template #header>
        <div class="card-header">
          <span>IP白名单</span>
          <el-button type="primary" @click="handleAdd">新增</el-button>
        </div>
      </template>

      <el-form :inline="true" :model="queryForm" class="search-form">
        <el-form-item>
          <el-input v-model="queryForm.keyword" placeholder="IP/描述" clearable />
        </el-form-item>
        <el-form-item>
          <el-select v-model="queryForm.type" placeholder="类型" clearable>
            <el-option label="全局" value="global" />
            <el-option label="指定用户" value="user" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleSearch">查询</el-button>
          <el-button @click="resetQuery">重置</el-button>
        </el-form-item>
      </el-form>

      <el-table :data="tableData" v-loading="loading" border>
        <el-table-column prop="ip" label="IP地址" />
        <el-table-column prop="type" label="类型">
          <template #default="{ row }">
            <el-tag>{{ row.type === 'global' ? '全局' : '指定用户' }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="username" label="用户" />
        <el-table-column prop="description" label="描述" />
        <el-table-column prop="status" label="状态">
          <template #default="{ row }">
            <el-tag :type="row.status ? 'success' : 'danger'">{{ row.status ? '启用' : '禁用' }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="200">
          <template #default="{ row }">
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

    <el-dialog v-model="dialogVisible" :title="dialogTitle" width="500px">
      <el-form :model="form" :rules="rules" ref="formRef" label-width="100px">
        <el-form-item label="IP地址" prop="ip">
          <el-input v-model="form.ip" />
        </el-form-item>
        <el-form-item label="类型" prop="type">
          <el-select v-model="form.type">
            <el-option label="全局" value="global" />
            <el-option label="指定用户" value="user" />
          </el-select>
        </el-form-item>
        <el-form-item label="用户" v-if="form.type === 'user'">
          <el-select v-model="form.user" placeholder="选择用户" clearable>
            <el-option v-for="u in userList" :key="u.id" :label="u.username" :value="u.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="描述">
          <el-input v-model="form.description" />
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
import { getIPWhitelist, createIPWhitelist, updateIPWhitelist, deleteIPWhitelist, getUsers } from '@/api/system'

const loading = ref(false)
const tableData = ref([])
const queryForm = reactive<any>({ keyword: '', type: '' })
const pagination = reactive({ page: 1, page_size: 10, total: 0 })

const dialogVisible = ref(false)
const dialogTitle = ref('')
const isEdit = ref(false)
const formRef = ref()
const form = reactive<any>({ ip: '', type: 'global', user: null, description: '', status: true })
const rules = {
  ip: [{ required: true, message: '请输入IP', trigger: 'blur' }],
  type: [{ required: true, message: '请选择类型', trigger: 'change' }],
}
const currentId = ref(0)
const userList = ref([])

const fetchData = async () => {
  loading.value = true
  try {
    const res: any = await getIPWhitelist({ page: pagination.page, page_size: pagination.page_size, ...queryForm })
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
  dialogTitle.value = '新增白名单'
  Object.assign(form, { ip: '', type: 'global', user: null, description: '', status: true })
  dialogVisible.value = true
}

const handleEdit = (row: any) => {
  isEdit.value = true
  dialogTitle.value = '编辑白名单'
  currentId.value = row.id
  Object.assign(form, { ip: row.ip, type: row.type, user: row.user, description: row.description, status: row.status })
  dialogVisible.value = true
}

const handleDelete = async (row: any) => {
  await ElMessageBox.confirm('确定删除吗？', '提示', { type: 'warning' })
  await deleteIPWhitelist(row.id)
  ElMessage.success('删除成功')
  fetchData()
}

const handleSubmit = async () => {
  const valid = await formRef.value?.validate().catch(() => false)
  if (!valid) return
  if (isEdit.value) {
    await updateIPWhitelist(currentId.value, form)
  } else {
    await createIPWhitelist(form)
  }
  ElMessage.success(isEdit.value ? '更新成功' : '创建成功')
  dialogVisible.value = false
  fetchData()
}

onMounted(async () => {
  fetchData()
  const res: any = await getUsers({ page_size: 1000 })
  userList.value = res.data.results
})
</script>

<style scoped>
.card-header { display: flex; justify-content: space-between; align-items: center; }
.search-form { margin-bottom: 20px; }
</style>
