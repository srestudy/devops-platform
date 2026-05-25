<template>
  <div class="app-topology-page">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>应用依赖拓扑</span>
          <el-button type="primary" @click="handleAdd">新增依赖</el-button>
        </div>
      </template>
      
      <div ref="chartRef" class="topology-chart" v-loading="chartLoading"></div>
    </el-card>
    
    <el-card style="margin-top: 20px;">
      <template #header>
        <div class="card-header">
          <span>依赖关系列表</span>
        </div>
      </template>
      
      <el-form :inline="true" class="search-form">
        <el-form-item label="源应用">
          <el-select v-model="searchForm.source_app" placeholder="选择源应用" clearable filterable style="width: 200px" @change="fetchDeps">
            <el-option v-for="item in appList" :key="item.id" :label="item.name" :value="item.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="目标应用">
          <el-select v-model="searchForm.target_app" placeholder="选择目标应用" clearable filterable style="width: 200px" @change="fetchDeps">
            <el-option v-for="item in appList" :key="item.id" :label="item.name" :value="item.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="类型">
          <el-select v-model="searchForm.dep_type" placeholder="依赖类型" clearable style="width: 150px" @change="fetchDeps">
            <el-option label="API调用" value="api" />
            <el-option label="数据库" value="db" />
            <el-option label="缓存" value="cache" />
            <el-option label="消息队列" value="mq" />
            <el-option label="RPC调用" value="rpc" />
            <el-option label="其他" value="other" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button @click="handleReset">重置</el-button>
        </el-form-item>
      </el-form>
      
      <el-table :data="depList" v-loading="depLoading" border>
        <el-table-column prop="source_app_name" label="源应用" width="150" />
        <el-table-column prop="target_app_name" label="目标应用" width="150" />
        <el-table-column prop="dep_type" label="类型" width="120">
          <template #default="{ row }">
            <el-tag :type="depTypeColor(row.dep_type)" size="small">{{ depTypeLabel(row.dep_type) }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="description" label="描述" min-width="200" show-overflow-tooltip />
        <el-table-column prop="created_at" label="创建时间" width="160" />
        <el-table-column label="操作" width="120" fixed="right">
          <template #default="{ row }">
            <el-button type="danger" link @click="handleDelete(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>
    
    <!-- 新增依赖弹窗 -->
    <el-dialog v-model="dialogVisible" title="新增依赖关系" width="500px">
      <el-form :model="form" :rules="rules" ref="formRef" label-width="100px">
        <el-form-item label="源应用" prop="source_app">
          <el-select v-model="form.source_app" placeholder="选择源应用" filterable style="width: 100%">
            <el-option v-for="item in appList" :key="item.id" :label="item.name" :value="item.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="目标应用" prop="target_app">
          <el-select v-model="form.target_app" placeholder="选择目标应用" filterable style="width: 100%">
            <el-option v-for="item in appList" :key="item.id" :label="item.name" :value="item.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="依赖类型" prop="dep_type">
          <el-select v-model="form.dep_type" placeholder="选择类型" style="width: 100%">
            <el-option label="API调用" value="api" />
            <el-option label="数据库" value="db" />
            <el-option label="缓存" value="cache" />
            <el-option label="消息队列" value="mq" />
            <el-option label="RPC调用" value="rpc" />
            <el-option label="其他" value="other" />
          </el-select>
        </el-form-item>
        <el-form-item label="描述">
          <el-input v-model="form.description" type="textarea" :rows="2" placeholder="依赖说明" />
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
import { ref, reactive, onMounted, nextTick } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import * as echarts from 'echarts'
import { getApps, getAppDependencies, createAppDependency, deleteAppDependency, getAppTopology } from '@/api/cmdb'

const chartRef = ref<HTMLElement>()
const chartLoading = ref(false)
const depLoading = ref(false)
const dialogVisible = ref(false)
const submitLoading = ref(false)
const formRef = ref()
let chartInstance: echarts.ECharts | null = null

const appList = ref([])
const depList = ref([])

const searchForm = reactive({
  source_app: undefined as number | undefined,
  target_app: undefined as number | undefined,
  dep_type: '',
})

const form = reactive({
  source_app: undefined as number | undefined,
  target_app: undefined as number | undefined,
  dep_type: 'api',
  description: '',
})

const rules = {
  source_app: [{ required: true, message: '请选择源应用', trigger: 'change' }],
  target_app: [{ required: true, message: '请选择目标应用', trigger: 'change' }],
  dep_type: [{ required: true, message: '请选择类型', trigger: 'change' }],
}

const depTypeLabel = (type: string) => {
  const map: Record<string, string> = { api: 'API调用', db: '数据库', cache: '缓存', mq: '消息队列', rpc: 'RPC调用', other: '其他' }
  return map[type] || type
}

const depTypeColor = (type: string) => {
  const map: Record<string, string> = { api: 'primary', db: 'success', cache: 'warning', mq: 'danger', rpc: 'info', other: '' }
  return map[type] || ''
}

const initChart = (nodes: any[], links: any[]) => {
  if (!chartRef.value) return
  chartInstance = echarts.init(chartRef.value)
  
  const typeColors: Record<string, string> = {
    java: '#5470c6', go: '#91cc75', node: '#fac858', python: '#ee6666', php: '#73c0de', other: '#3ba272'
  }
  
  const option = {
    tooltip: {
      formatter: (params: any) => {
        if (params.dataType === 'edge') {
          return `${params.data.source} → ${params.data.target}<br/>类型: ${depTypeLabel(params.data.dep_type)}`
        }
        return `${params.data.name} (${params.data.code})<br/>类型: ${params.data.app_type}`
      }
    },
    legend: {
      data: ['Java', 'Go', 'Node.js', 'Python', 'PHP', '其他'],
      bottom: 10,
    },
    series: [{
      type: 'graph',
      layout: 'force',
      animation: true,
      roam: true,
      label: { show: true, position: 'bottom', formatter: '{b}' },
      edgeLabel: { show: true, formatter: (p: any) => depTypeLabel(p.data.dep_type), fontSize: 10 },
      edgeSymbol: ['circle', 'arrow'],
      edgeSymbolSize: [4, 10],
      draggable: true,
      force: {
        repulsion: 300,
        edgeLength: 150,
        gravity: 0.1,
      },
      data: nodes.map(n => ({
        ...n,
        itemStyle: { color: typeColors[n.app_type] || '#999' },
        category: n.app_type,
      })),
      links: links.map(l => ({
        ...l,
        lineStyle: { curveness: 0.2, width: 2 },
      })),
      categories: [
        { name: 'java' }, { name: 'go' }, { name: 'node' },
        { name: 'python' }, { name: 'php' }, { name: 'other' },
      ],
    }]
  }
  
  chartInstance.setOption(option)
}

const fetchApps = async () => {
  const res: any = await getApps({ page_size: 1000 })
  appList.value = res.data?.results || res.data || []
}

const fetchTopology = async () => {
  chartLoading.value = true
  try {
    const res: any = await getAppTopology()
    const data = res.data
    nextTick(() => {
      initChart(data.nodes || [], data.links || [])
    })
  } finally {
    chartLoading.value = false
  }
}

const fetchDeps = async () => {
  depLoading.value = true
  try {
    const params: any = {}
    if (searchForm.source_app) params.source_app = searchForm.source_app
    if (searchForm.target_app) params.target_app = searchForm.target_app
    if (searchForm.dep_type) params.dep_type = searchForm.dep_type
    const res: any = await getAppDependencies(params)
    depList.value = res.data?.results || res.data || []
  } finally {
    depLoading.value = false
  }
}

const handleReset = () => {
  searchForm.source_app = undefined
  searchForm.target_app = undefined
  searchForm.dep_type = ''
  fetchDeps()
}

const handleAdd = () => {
  form.source_app = undefined
  form.target_app = undefined
  form.dep_type = 'api'
  form.description = ''
  dialogVisible.value = true
}

const handleSubmit = async () => {
  const valid = await formRef.value?.validate().catch(() => false)
  if (!valid) return
  if (form.source_app === form.target_app) {
    ElMessage.warning('源应用和目标应用不能相同')
    return
  }
  submitLoading.value = true
  try {
    await createAppDependency({ ...form })
    ElMessage.success('创建成功')
    dialogVisible.value = false
    fetchDeps()
    fetchTopology()
  } catch (e: any) {
    ElMessage.error(e.response?.data?.detail || '创建失败')
  } finally {
    submitLoading.value = false
  }
}

const handleDelete = async (row: any) => {
  try {
    await ElMessageBox.confirm('确定删除该依赖关系？', '提示', { type: 'warning' })
    await deleteAppDependency(row.id)
    ElMessage.success('删除成功')
    fetchDeps()
    fetchTopology()
  } catch (e) {
    // cancel
  }
}

onMounted(() => {
  fetchApps()
  fetchTopology()
  fetchDeps()
  window.addEventListener('resize', () => chartInstance?.resize())
})
</script>

<style scoped>
.app-topology-page {
  padding: 20px;
}
.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.topology-chart {
  height: 500px;
  width: 100%;
}
.search-form {
  margin-bottom: 20px;
}
</style>
