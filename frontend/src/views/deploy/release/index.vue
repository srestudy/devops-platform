<template>
  <div>
    <el-card>
      <template #header>
        <div class="card-header">
          <span>发布单</span>
          <el-button type="primary" @click="handleAdd">新建发布单</el-button>
        </div>
      </template>

      <el-form :inline="true" :model="queryForm" class="search-form">
        <el-form-item>
          <el-input v-model="queryForm.keyword" placeholder="标题/版本" clearable />
        </el-form-item>
        <el-form-item>
          <el-select v-model="queryForm.status" placeholder="状态" clearable>
            <el-option label="草稿" value="draft" />
            <el-option label="待审批" value="pending" />
            <el-option label="已审批" value="approved" />
            <el-option label="已拒绝" value="rejected" />
            <el-option label="发布中" value="deploying" />
            <el-option label="发布成功" value="success" />
            <el-option label="发布失败" value="failure" />
            <el-option label="已回滚" value="rolled_back" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleSearch">查询</el-button>
          <el-button @click="resetQuery">重置</el-button>
        </el-form-item>
      </el-form>

      <el-table :data="tableData" v-loading="loading" border>
        <el-table-column prop="id" label="ID" width="80" />
        <el-table-column prop="title" label="标题" show-overflow-tooltip />
        <el-table-column prop="app_name" label="应用" />
        <el-table-column prop="env_name" label="环境" />
        <el-table-column prop="version" label="版本" />
        <el-table-column prop="deploy_type" label="发布类型">
          <template #default="{ row }">
            <el-tag>{{ typeMap[row.deploy_type] || row.deploy_type }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="status" label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="statusType(row.status)">{{ statusText(row.status) }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="approver_name" label="审批人" />
        <el-table-column prop="created_at" label="创建时间" />
        <el-table-column label="操作" width="280">
          <template #default="{ row }">
            <el-button v-if="row.status === 'draft'" type="primary" link @click="handleSubmit(row)">提交审批</el-button>
            <el-button v-if="row.status === 'pending'" type="success" link @click="handleApprove(row, true)">通过</el-button>
            <el-button v-if="row.status === 'pending'" type="danger" link @click="handleApprove(row, false)">拒绝</el-button>
            <el-button v-if="row.status === 'approved'" type="success" link @click="handleDeploy(row)">发布</el-button>
            <el-button v-if="['success','failure'].includes(row.status)" type="warning" link @click="handleRollback(row)">回滚</el-button>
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

    <el-dialog v-model="dialogVisible" :title="dialogTitle" width="600px">
      <el-form :model="form" :rules="rules" ref="formRef" label-width="100px">
        <el-form-item label="标题" prop="title">
          <el-input v-model="form.title" />
        </el-form-item>
        <el-form-item label="应用" prop="app">
          <el-select v-model="form.app">
            <el-option v-for="app in appList" :key="app.id" :label="app.name" :value="app.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="环境" prop="env">
          <el-select v-model="form.env">
            <el-option v-for="env in envList" :key="env.id" :label="env.name" :value="env.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="版本号" prop="version">
          <el-input v-model="form.version" placeholder="v1.0.0" />
        </el-form-item>
        <el-form-item label="Git标签">
          <el-input v-model="form.git_tag" />
        </el-form-item>
        <el-form-item label="发布类型">
          <el-select v-model="form.deploy_type">
            <el-option label="全量发布" value="full" />
            <el-option label="滚动发布" value="rolling" />
            <el-option label="蓝绿发布" value="blue_green" />
            <el-option label="灰度发布" value="canary" />
          </el-select>
        </el-form-item>
        <el-form-item label="发布说明">
          <el-input v-model="form.description" type="textarea" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleSubmitForm">确定</el-button>
      </template>
    </el-dialog>

    <el-dialog v-model="approveVisible" title="审批" width="400px">
      <el-form :model="approveForm" label-width="80px">
        <el-form-item label="意见">
          <el-input v-model="approveForm.comment" type="textarea" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="approveVisible = false">取消</el-button>
        <el-button type="primary" @click="confirmApprove">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { getReleases, createRelease, updateRelease, deleteRelease, submitRelease, approveRelease, deployRelease, rollbackRelease } from '@/api/deploy'
import { getApps } from '@/api/cmdb'
import request from '@/utils/request'

const typeMap: Record<string, string> = { full: '全量发布', rolling: '滚动发布', blue_green: '蓝绿发布', canary: '灰度发布' }
const loading = ref(false)
const tableData = ref([])
const queryForm = reactive<any>({ keyword: '', status: '' })
const pagination = reactive({ page: 1, page_size: 10, total: 0 })

const dialogVisible = ref(false)
const dialogTitle = ref('')
const isEdit = ref(false)
const formRef = ref()
const form = reactive<any>({ title: '', app: null, env: null, version: '', git_tag: '', deploy_type: 'full', description: '' })
const rules = {
  title: [{ required: true, message: '请输入标题', trigger: 'blur' }],
  app: [{ required: true, message: '请选择应用', trigger: 'change' }],
  env: [{ required: true, message: '请选择环境', trigger: 'change' }],
  version: [{ required: true, message: '请输入版本号', trigger: 'blur' }],
}
const currentId = ref(0)
const appList = ref([])
const envList = ref([])

const approveVisible = ref(false)
const approveForm = reactive({ approved: true, comment: '' })
const approveId = ref(0)

const statusType = (s: string) => {
  const map: Record<string, string> = { draft: 'info', pending: 'warning', approved: 'success', rejected: 'danger', deploying: 'warning', success: 'success', failure: 'danger', rolled_back: 'info' }
  return map[s] || 'info'
}
const statusText = (s: string) => {
  const map: Record<string, string> = { draft: '草稿', pending: '待审批', approved: '已审批', rejected: '已拒绝', deploying: '发布中', success: '发布成功', failure: '发布失败', rolled_back: '已回滚' }
  return map[s] || s
}

const fetchData = async () => {
  loading.value = true
  try {
    const res: any = await getReleases({ page: pagination.page, page_size: pagination.page_size, ...queryForm })
    tableData.value = res.data.results
    pagination.total = res.data.total
  } finally {
    loading.value = false
  }
}

const handleSearch = () => { pagination.page = 1; fetchData() }
const resetQuery = () => { Object.assign(queryForm, { keyword: '', status: '' }); handleSearch() }

const handleAdd = () => {
  isEdit.value = false
  dialogTitle.value = '新建发布单'
  Object.assign(form, { title: '', app: null, env: null, version: '', git_tag: '', deploy_type: 'full', description: '' })
  dialogVisible.value = true
}

const handleEdit = (row: any) => {
  if (row.status !== 'draft') { ElMessage.warning('只有草稿可编辑'); return }
  isEdit.value = true
  dialogTitle.value = '编辑发布单'
  currentId.value = row.id
  Object.assign(form, { title: row.title, app: row.app, env: row.env, version: row.version, git_tag: row.git_tag, deploy_type: row.deploy_type, description: row.description })
  dialogVisible.value = true
}

const handleDelete = async (row: any) => {
  await ElMessageBox.confirm('确定删除吗？', '提示', { type: 'warning' })
  await deleteRelease(row.id)
  ElMessage.success('删除成功')
  fetchData()
}

const handleSubmit = async (row: any) => {
  await submitRelease(row.id)
  ElMessage.success('已提交审批')
  fetchData()
}

const handleApprove = (row: any, approved: boolean) => {
  approveId.value = row.id
  approveForm.approved = approved
  approveForm.comment = ''
  approveVisible.value = true
}

const confirmApprove = async () => {
  await approveRelease(approveId.value, { approved: approveForm.approved, comment: approveForm.comment })
  ElMessage.success(approveForm.approved ? '已通过' : '已拒绝')
  approveVisible.value = false
  fetchData()
}

const handleDeploy = async (row: any) => {
  await ElMessageBox.confirm('确定开始发布吗？', '提示', { type: 'warning' })
  await deployRelease(row.id)
  ElMessage.success('发布已开始')
  fetchData()
}

const handleRollback = async (row: any) => {
  await ElMessageBox.confirm('确定回滚吗？', '提示', { type: 'warning' })
  await rollbackRelease(row.id)
  ElMessage.success('已回滚')
  fetchData()
}

const handleSubmitForm = async () => {
  const valid = await formRef.value?.validate().catch(() => false)
  if (!valid) return
  if (isEdit.value) {
    await updateRelease(currentId.value, form)
  } else {
    await createRelease(form)
  }
  ElMessage.success(isEdit.value ? '更新成功' : '创建成功')
  dialogVisible.value = false
  fetchData()
}

onMounted(async () => {
  fetchData()
  const [apps, envs] = await Promise.all([getApps({ page_size: 1000 }), request.get('/cmdb/environments/', { params: { page_size: 1000 } })])
  appList.value = (apps as any).data.results
  envList.value = (envs as any).data.results
})
</script>

<style scoped>
.card-header { display: flex; justify-content: space-between; align-items: center; }
.search-form { margin-bottom: 20px; }
</style>
