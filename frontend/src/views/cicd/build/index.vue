<template>
  <div>
    <el-card>
      <template #header>
        <div class="card-header">
          <span>构建记录</span>
        </div>
      </template>

      <el-form :inline="true" :model="queryForm" class="search-form">
        <el-form-item>
          <el-select v-model="queryForm.job" placeholder="Job" clearable>
            <el-option v-for="job in jobList" :key="job.id" :label="job.name" :value="job.id" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-select v-model="queryForm.status" placeholder="状态" clearable>
            <el-option label="等待中" value="pending" />
            <el-option label="构建中" value="running" />
            <el-option label="成功" value="success" />
            <el-option label="失败" value="failure" />
            <el-option label="已取消" value="aborted" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleSearch">查询</el-button>
          <el-button @click="resetQuery">重置</el-button>
        </el-form-item>
      </el-form>

      <el-table :data="tableData" v-loading="loading" border>
        <el-table-column prop="id" label="ID" width="80" />
        <el-table-column prop="job_name" label="Job" />
        <el-table-column prop="build_number" label="构建号" width="100" />
        <el-table-column prop="status" label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="statusType(row.status)">{{ statusText(row.status) }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="triggered_by_name" label="触发人" width="120" />
        <el-table-column prop="duration" label="耗时" width="100">
          <template #default="{ row }">{{ row.duration ? row.duration + 's' : '-' }}</template>
        </el-table-column>
        <el-table-column prop="created_at" label="时间" />
        <el-table-column label="操作" width="200">
          <template #default="{ row }">
            <el-button type="primary" link @click="handleViewLog(row)">查看日志</el-button>
            <el-button v-if="row.status === 'running'" type="danger" link @click="handleAbort(row)">取消</el-button>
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

    <el-dialog v-model="logVisible" title="构建日志" width="900px" :close-on-click-modal="false">
      <div class="log-container" ref="logRef">
        <pre class="log-content">{{ logContent }}</pre>
      </div>
      <template #footer>
        <el-button @click="logVisible = false">关闭</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted, onUnmounted, nextTick } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import request from '@/utils/request'

const loading = ref(false)
const tableData = ref([])
const queryForm = reactive<any>({ job: '', status: '' })
const pagination = reactive({ page: 1, page_size: 10, total: 0 })
const jobList = ref([])

const logVisible = ref(false)
const logContent = ref('')
const logRef = ref<HTMLElement>()
let eventSource: EventSource | null = null

const statusType = (s: string) => {
  const map: Record<string, string> = { pending: 'info', running: 'warning', success: 'success', failure: 'danger', aborted: 'info' }
  return map[s] || 'info'
}
const statusText = (s: string) => {
  const map: Record<string, string> = { pending: '等待中', running: '构建中', success: '成功', failure: '失败', aborted: '已取消' }
  return map[s] || s
}

const fetchData = async () => {
  loading.value = true
  try {
    const res: any = await request.get('/cicd/builds/', { params: { page: pagination.page, page_size: pagination.page_size, ...queryForm } })
    tableData.value = res.data.results
    pagination.total = res.data.total
  } finally {
    loading.value = false
  }
}

const handleSearch = () => { pagination.page = 1; fetchData() }
const resetQuery = () => { Object.assign(queryForm, { job: '', status: '' }); handleSearch() }

const handleViewLog = (row: any) => {
  logVisible.value = true
  logContent.value = row.console_output || ''
  
  if (row.status === 'running') {
    const token = localStorage.getItem('token')
    eventSource = new EventSource(`/api/cicd/builds/${row.id}/logs/?token=${token}`)
    
    eventSource.onmessage = (e) => {
      const data = JSON.parse(e.data)
      if (data.type === 'log') {
        logContent.value += data.content
        nextTick(() => {
          if (logRef.value) logRef.value.scrollTop = logRef.value.scrollHeight
        })
      } else if (data.type === 'complete') {
        logContent.value += `\n\n[构建${statusText(data.status)}]`
        eventSource?.close()
        eventSource = null
        fetchData()
      } else if (data.type === 'error') {
        logContent.value += `\n\n[错误: ${data.content}]`
      }
    }
    
    eventSource.onerror = () => {
      eventSource?.close()
      eventSource = null
    }
  }
}

const handleAbort = async (row: any) => {
  await ElMessageBox.confirm('确定取消该构建吗？', '提示', { type: 'warning' })
  await request.post(`/cicd/builds/${row.id}/abort/`)
  ElMessage.success('已取消')
  fetchData()
}

onMounted(async () => {
  fetchData()
  const res: any = await request.get('/cicd/jobs/', { params: { page_size: 1000 } })
  jobList.value = res.data.results
})

onUnmounted(() => {
  if (eventSource) { eventSource.close(); eventSource = null }
})
</script>

<style scoped>
.card-header { display: flex; justify-content: space-between; align-items: center; }
.search-form { margin-bottom: 20px; }
.log-container {
  background: #1e1e1e;
  color: #d4d4d4;
  padding: 15px;
  border-radius: 4px;
  max-height: 500px;
  overflow-y: auto;
  font-family: 'Courier New', monospace;
  font-size: 13px;
  line-height: 1.6;
}
.log-content {
  margin: 0;
  white-space: pre-wrap;
  word-break: break-all;
}
</style>
