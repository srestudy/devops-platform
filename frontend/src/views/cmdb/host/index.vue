<template>
  <div>
    <el-card>
      <template #header>
        <div class="card-header">
          <span>主机管理</span>
          <div>
            <el-button type="warning" @click="importDialogVisible = true" style="margin-right: 10px;">批量导入</el-button>
            <el-button type="success" @click="handleBatchSSHTest" :disabled="selectedHosts.length === 0" style="margin-right: 10px;">
              批量SSH测试 ({{ selectedHosts.length }})
            </el-button>
            <el-button type="primary" @click="handleAdd">新增主机</el-button>
          </div>
        </div>
      </template>

      <el-form :inline="true" :model="queryForm" class="search-form">
        <el-form-item>
          <el-input v-model="queryForm.keyword" placeholder="名称/IP" clearable />
        </el-form-item>
        <el-form-item>
          <el-select v-model="queryForm.os_type" placeholder="系统" clearable>
            <el-option label="Linux" value="linux" />
            <el-option label="Windows" value="windows" />
            <el-option label="macOS" value="macos" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-select v-model="queryForm.environment" placeholder="环境" clearable filterable>
            <el-option v-for="env in environmentList" :key="env.id" :label="`${env.name} (${env.env_type})`" :value="env.id" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-input v-model="queryForm.tags" placeholder="标签搜索,逗号分隔" clearable style="width: 180px" />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleSearch">查询</el-button>
          <el-button @click="resetQuery">重置</el-button>
        </el-form-item>
      </el-form>

      <el-table :data="tableData" v-loading="loading" border @selection-change="handleSelectionChange">
        <el-table-column type="selection" width="50" />
        <el-table-column prop="name" label="名称" />
        <el-table-column prop="ip" label="IP" />
        <el-table-column prop="port" label="端口" width="80" />
        <el-table-column prop="os_type" label="系统">
          <template #default="{ row }">
            <el-tag>{{ row.os_type }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="environment_name" label="环境">
          <template #default="{ row }">
            <el-tag v-if="row.environment_name" type="success">{{ row.environment_name }}</el-tag>
            <span v-else style="color: #999">未关联</span>
          </template>
        </el-table-column>
        <el-table-column prop="tags" label="标签" min-width="150">
          <template #default="{ row }">
            <el-tag v-for="tag in (row.tags || [])" :key="tag" size="small" style="margin-right: 4px; margin-bottom: 2px;">{{ tag }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="status" label="状态" width="80">
          <template #default="{ row }">
            <el-tag :type="row.status ? 'success' : 'danger'">{{ row.status ? '启用' : '禁用' }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="220">
          <template #default="{ row }">
            <el-button type="primary" link @click="handleEdit(row)">编辑</el-button>
            <el-button type="success" link @click="handleSSHTest(row)">SSH测试</el-button>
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

    <!-- 新增/编辑弹窗 -->
    <el-dialog v-model="dialogVisible" :title="dialogTitle" width="600px">
      <el-form :model="form" :rules="rules" ref="formRef" label-width="100px">
        <el-form-item label="名称" prop="name">
          <el-input v-model="form.name" />
        </el-form-item>
        <el-form-item label="IP" prop="ip">
          <el-input v-model="form.ip" />
        </el-form-item>
        <el-form-item label="端口">
          <el-input-number v-model="form.port" :min="1" :max="65535" />
        </el-form-item>
        <el-form-item label="操作系统">
          <el-select v-model="form.os_type">
            <el-option label="Linux" value="linux" />
            <el-option label="Windows" value="windows" />
            <el-option label="macOS" value="macos" />
          </el-select>
        </el-form-item>
        <el-form-item label="所属环境" prop="environment">
          <el-select v-model="form.environment" placeholder="选择环境" clearable filterable>
            <el-option v-for="env in environmentList" :key="env.id" :label="`${env.name} (${env.env_type})`" :value="env.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="CPU">
          <el-input v-model="form.cpu" placeholder="8核" />
        </el-form-item>
        <el-form-item label="内存">
          <el-input v-model="form.memory" placeholder="16GB" />
        </el-form-item>
        <el-form-item label="磁盘">
          <el-input v-model="form.disk" placeholder="500GB" />
        </el-form-item>
        <el-form-item label="标签">
          <el-select v-model="form.tags" multiple filterable allow-create placeholder="输入标签回车">
            <el-option v-for="tag in form.tags" :key="tag" :label="tag" :value="tag" />
          </el-select>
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

    <!-- 批量导入弹窗 -->
    <el-dialog v-model="importDialogVisible" title="批量导入主机" width="700px">
      <el-alert type="info" :closable="false" style="margin-bottom: 16px;">
        <template #default>
          <div>
            <p>支持JSON数组格式，每行一个对象：</p>
            <pre style="margin: 8px 0; background: #f5f7fa; padding: 8px; border-radius: 4px; font-size: 12px;">[{"name":"web-01","ip":"192.168.1.10","port":22,"os_type":"linux","environment":1,"cpu":"8核","memory":"16GB","tags":["web"]}]</pre>
            <p>或简化格式（name和ip必填）：</p>
            <pre style="margin: 8px 0; background: #f5f7fa; padding: 8px; border-radius: 4px; font-size: 12px;">[{"name":"web-01","ip":"192.168.1.10"}]</pre>
          </div>
        </template>
      </el-alert>
      <el-input
        v-model="importText"
        type="textarea"
        :rows="12"
        placeholder="粘贴JSON数组..."
      />
      <template #footer>
        <el-button @click="importDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleBatchImport" :loading="importLoading">导入</el-button>
      </template>
    </el-dialog>

    <!-- SSH测试结果弹窗 -->
    <el-dialog v-model="sshDialogVisible" title="SSH连接测试结果" width="700px">
      <div v-if="sshLoading" class="ssh-loading">
        <el-icon class="is-loading" size="32"><Loading /></el-icon>
        <p>正在测试中...</p>
      </div>
      <el-table v-else :data="sshResults" border size="small">
        <el-table-column prop="name" label="主机名" width="150" />
        <el-table-column prop="ip" label="IP" width="140" />
        <el-table-column prop="port" label="端口" width="70" />
        <el-table-column prop="success" label="结果" width="80">
          <template #default="{ row }">
            <el-tag :type="row.success ? 'success' : 'danger'" size="small">{{ row.success ? '成功' : '失败' }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="latency_ms" label="延迟" width="90">
          <template #default="{ row }">
            <span v-if="row.latency_ms">{{ row.latency_ms }}ms</span>
            <span v-else>-</span>
          </template>
        </el-table-column>
        <el-table-column prop="message" label="信息" min-width="200" show-overflow-tooltip />
      </el-table>
      <template #footer>
        <el-button @click="sshDialogVisible = false">关闭</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Loading } from '@element-plus/icons-vue'
import { getHosts, createHost, updateHost, deleteHost, getEnvironments, testHostSSH, batchTestHostSSH, batchImportHosts } from '@/api/cmdb'

const loading = ref(false)
const tableData = ref([])
const queryForm = reactive<any>({ keyword: '', os_type: '', environment: '', tags: '' })
const pagination = reactive({ page: 1, page_size: 10, total: 0 })

const dialogVisible = ref(false)
const dialogTitle = ref('')
const isEdit = ref(false)
const formRef = ref()
const form = reactive<any>({ name: '', ip: '', port: 22, os_type: 'linux', environment: null, cpu: '', memory: '', disk: '', tags: [], description: '', status: true })
const rules = {
  name: [{ required: true, message: '请输入名称', trigger: 'blur' }],
  ip: [{ required: true, message: '请输入IP', trigger: 'blur' }],
}
const currentId = ref(0)
const environmentList = ref<any[]>([])
const selectedHosts = ref<any[]>([])

// SSH测试相关
const sshDialogVisible = ref(false)
const sshLoading = ref(false)
const sshResults = ref<any[]>([])

// 批量导入相关
const importDialogVisible = ref(false)
const importLoading = ref(false)
const importText = ref('')

const fetchData = async () => {
  loading.value = true
  try {
    const res: any = await getHosts({ page: pagination.page, page_size: pagination.page_size, ...queryForm })
    tableData.value = res.data.results
    pagination.total = res.data.total
  } finally {
    loading.value = false
  }
}

const fetchEnvironments = async () => {
  const res: any = await getEnvironments({ page_size: 1000 })
  environmentList.value = res.data.results || []
}

const handleSearch = () => { pagination.page = 1; fetchData() }
const resetQuery = () => { Object.assign(queryForm, { keyword: '', os_type: '', environment: '', tags: '' }); handleSearch() }

const handleSelectionChange = (rows: any[]) => {
  selectedHosts.value = rows
}

const handleAdd = () => {
  isEdit.value = false
  dialogTitle.value = '新增主机'
  Object.assign(form, { name: '', ip: '', port: 22, os_type: 'linux', environment: null, cpu: '', memory: '', disk: '', tags: [], description: '', status: true })
  dialogVisible.value = true
}

const handleEdit = (row: any) => {
  isEdit.value = true
  dialogTitle.value = '编辑主机'
  currentId.value = row.id
  Object.assign(form, { name: row.name, ip: row.ip, port: row.port, os_type: row.os_type, environment: row.environment, cpu: row.cpu, memory: row.memory, disk: row.disk, tags: row.tags || [], description: row.description, status: row.status })
  dialogVisible.value = true
}

const handleDelete = async (row: any) => {
  await ElMessageBox.confirm(`确定删除 ${row.name} 吗？`, '提示', { type: 'warning' })
  await deleteHost(row.id)
  ElMessage.success('删除成功')
  fetchData()
}

const handleSubmit = async () => {
  const valid = await formRef.value?.validate().catch(() => false)
  if (!valid) return
  const payload = { ...form }
  if (!payload.environment) {
    payload.environment = null
  }
  if (isEdit.value) {
    await updateHost(currentId.value, payload)
  } else {
    await createHost(payload)
  }
  ElMessage.success(isEdit.value ? '更新成功' : '创建成功')
  dialogVisible.value = false
  fetchData()
}

// SSH测试
const handleSSHTest = async (row: any) => {
  sshDialogVisible.value = true
  sshLoading.value = true
  sshResults.value = []
  try {
    const res: any = await testHostSSH(row.id)
    sshResults.value = [res.data]
  } catch (e: any) {
    sshResults.value = [{ name: row.name, ip: row.ip, port: row.port, success: false, message: e.response?.data?.message || '测试失败', latency_ms: 0 }]
  } finally {
    sshLoading.value = false
  }
}

const handleBatchImport = async () => {
  if (!importText.value.trim()) {
    ElMessage.warning('请输入导入数据')
    return
  }
  let hosts: any[] = []
  try {
    hosts = JSON.parse(importText.value.trim())
    if (!Array.isArray(hosts)) {
      ElMessage.error('数据格式错误，应为JSON数组')
      return
    }
  } catch (e) {
    ElMessage.error('JSON解析失败，请检查格式')
    return
  }
  importLoading.value = true
  try {
    const res: any = await batchImportHosts({ hosts })
    const { created, errors, error_details } = res.data
    if (errors === 0) {
      ElMessage.success(`成功导入 ${created} 台主机`)
      importDialogVisible.value = false
      importText.value = ''
      fetchData()
    } else {
      ElMessage.warning(`导入 ${created} 台成功，${errors} 台失败`)
      if (error_details && error_details.length > 0) {
        console.error('导入错误详情:', error_details)
      }
      fetchData()
    }
  } catch (e: any) {
    ElMessage.error(e.response?.data?.detail || '导入失败')
  } finally {
    importLoading.value = false
  }
}

const handleBatchSSHTest = async () => {
  if (selectedHosts.value.length === 0) {
    ElMessage.warning('请先选择主机')
    return
  }
  sshDialogVisible.value = true
  sshLoading.value = true
  sshResults.value = []
  try {
    const hostIds = selectedHosts.value.map(h => h.id)
    const res: any = await batchTestHostSSH({ host_ids: hostIds })
    sshResults.value = res.data.results
    const { success, failed, total } = res.data
    ElMessage.success(`测试完成: ${success}/${total} 成功, ${failed}/${total} 失败`)
  } catch (e: any) {
    ElMessage.error(e.response?.data?.message || '批量测试失败')
  } finally {
    sshLoading.value = false
  }
}

onMounted(() => {
  fetchData()
  fetchEnvironments()
})
</script>

<style scoped>
.card-header { display: flex; justify-content: space-between; align-items: center; }
.search-form { margin-bottom: 20px; }
.ssh-loading {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 40px;
  color: #909399;
}
.ssh-loading p {
  margin-top: 12px;
}
</style>
