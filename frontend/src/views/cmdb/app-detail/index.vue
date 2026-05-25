<template>
  <div class="app-detail-page">
    <el-page-header @back="goBack" :title="appData?.app?.name || '应用详情'" />
    
    <!-- 基本信息 -->
    <el-card class="info-card" v-loading="loading">
      <template #header>
        <span>基本信息</span>
      </template>
      <el-descriptions :column="4" border v-if="appData?.app">
        <el-descriptions-item label="应用名称">{{ appData.app.name }}</el-descriptions-item>
        <el-descriptions-item label="编码">{{ appData.app.code }}</el-descriptions-item>
        <el-descriptions-item label="类型">
          <el-tag>{{ appData.app.app_type }}</el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="状态">
          <el-tag :type="appData.app.status ? 'success' : 'danger'">{{ appData.app.status ? '启用' : '禁用' }}</el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="产品">{{ appData.app.product_name }}</el-descriptions-item>
        <el-descriptions-item label="业务线">{{ appData.app.business_line_name }}</el-descriptions-item>
        <el-descriptions-item label="Git地址" :span="2">
          <el-link v-if="appData.app.git_url" :href="appData.app.git_url" target="_blank" type="primary">{{ appData.app.git_url }}</el-link>
          <span v-else>-</span>
        </el-descriptions-item>
        <el-descriptions-item label="描述" :span="4">{{ appData.app.description || '-' }}</el-descriptions-item>
      </el-descriptions>
    </el-card>
    
    <!-- 统计卡片 -->
    <el-row :gutter="20" class="stats-row" v-if="appData?.stats">
      <el-col :span="6">
        <el-card>
          <div class="stat-item">
            <div class="stat-icon" style="background: #ecf5ff; color: #409eff;">
              <el-icon><Monitor /></el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-value">{{ appData.stats.host_count }}</div>
              <div class="stat-label">关联主机</div>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card>
          <div class="stat-item">
            <div class="stat-icon" style="background: #f0f9eb; color: #67c23a;">
              <el-icon><Setting /></el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-value">{{ appData.stats.config_count }}</div>
              <div class="stat-label">配置变量</div>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card>
          <div class="stat-item">
            <div class="stat-icon" style="background: #fdf6ec; color: #e6a23c;">
              <el-icon><Collection /></el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-value">{{ appData.stats.env_count }}</div>
              <div class="stat-label">关联环境</div>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card>
          <div class="stat-item">
            <div class="stat-icon" style="background: #fef0f0; color: #f56c6c;">
              <el-icon><MapLocation /></el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-value">{{ appData.environments?.length || 0 }}</div>
              <div class="stat-label">环境数量</div>
            </div>
          </div>
        </el-card>
      </el-col>
    </el-row>
    
    <!-- 主机分布 & 配置分布 -->
    <el-row :gutter="20" class="chart-row" v-if="appData?.stats">
      <el-col :span="12">
        <el-card>
          <template #header>主机环境分布</template>
          <div ref="hostChartRef" class="chart-container"></div>
        </el-card>
      </el-col>
      <el-col :span="12">
        <el-card>
          <template #header>配置环境分布</template>
          <div ref="configChartRef" class="chart-container"></div>
        </el-card>
      </el-col>
    </el-row>
    
    <!-- 关联主机 -->
    <el-card class="list-card">
      <template #header>
        <div class="card-header">
          <span>关联主机</span>
          <el-tag type="info">共 {{ appData?.hosts?.length || 0 }} 台</el-tag>
        </div>
      </template>
      <el-table :data="appData?.hosts || []" border size="small">
        <el-table-column prop="name" label="主机名" width="150" />
        <el-table-column prop="ip" label="IP地址" width="140" />
        <el-table-column prop="env_name" label="环境" width="120">
          <template #default="{ row }">
            <el-tag size="small">{{ row.env_name }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="os_type" label="系统" width="100">
          <template #default="{ row }">
            <el-tag :type="row.os_type === 'linux' ? 'success' : 'info'" size="small">{{ row.os_type }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="deploy_path" label="部署路径" min-width="200" show-overflow-tooltip />
        <el-table-column prop="status" label="状态" width="80">
          <template #default="{ row }">
            <el-tag :type="row.status ? 'success' : 'danger'" size="small">{{ row.status ? '正常' : '禁用' }}</el-tag>
          </template>
        </el-table-column>
      </el-table>
    </el-card>
    
    <!-- 配置变量 -->
    <el-card class="list-card">
      <template #header>
        <div class="card-header">
          <span>配置变量</span>
          <el-tag type="info">共 {{ appData?.configs?.length || 0 }} 个</el-tag>
        </div>
      </template>
      <el-table :data="appData?.configs || []" border size="small">
        <el-table-column prop="key" label="键" width="200" show-overflow-tooltip />
        <el-table-column prop="value" label="值" min-width="200" show-overflow-tooltip />
        <el-table-column prop="config_type" label="类型" width="100">
          <template #default="{ row }">
            <el-tag size="small">{{ row.config_type }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="env_name" label="环境" width="120">
          <template #default="{ row }">
            <el-tag type="info" size="small">{{ row.env_name }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="is_sensitive" label="敏感" width="80">
          <template #default="{ row }">
            <el-tag v-if="row.is_sensitive" type="danger" size="small">是</el-tag>
            <el-tag v-else type="info" size="small">否</el-tag>
          </template>
        </el-table-column>
      </el-table>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, nextTick } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import * as echarts from 'echarts'
import { Monitor, Setting, Collection, MapLocation } from '@element-plus/icons-vue'
import { getAppDashboard } from '@/api/cmdb'

const route = useRoute()
const router = useRouter()
const loading = ref(false)
const appData = ref<any>(null)
const hostChartRef = ref<HTMLElement>()
const configChartRef = ref<HTMLElement>()
let hostChart: echarts.ECharts | null = null
let configChart: echarts.ECharts | null = null

const goBack = () => {
  router.back()
}

const initHostChart = () => {
  if (!hostChartRef.value || !appData.value?.stats?.env_host_distribution) return
  const data = appData.value.stats.env_host_distribution
  const chartData = Object.entries(data).map(([name, value]) => ({ name, value }))
  
  hostChart = echarts.init(hostChartRef.value)
  hostChart.setOption({
    tooltip: { trigger: 'item' },
    legend: { bottom: '0%' },
    series: [{
      type: 'pie',
      radius: ['40%', '70%'],
      avoidLabelOverlap: false,
      itemStyle: { borderRadius: 8, borderColor: '#fff', borderWidth: 2 },
      label: { show: false },
      emphasis: { label: { show: true, fontSize: 14, fontWeight: 'bold' } },
      data: chartData,
    }]
  })
}

const initConfigChart = () => {
  if (!configChartRef.value || !appData.value?.stats?.env_config_distribution) return
  const data = appData.value.stats.env_config_distribution
  const chartData = Object.entries(data).map(([name, value]) => ({ name, value }))
  
  configChart = echarts.init(configChartRef.value)
  configChart.setOption({
    tooltip: { trigger: 'item' },
    legend: { bottom: '0%' },
    series: [{
      type: 'pie',
      radius: ['40%', '70%'],
      avoidLabelOverlap: false,
      itemStyle: { borderRadius: 8, borderColor: '#fff', borderWidth: 2 },
      label: { show: false },
      emphasis: { label: { show: true, fontSize: 14, fontWeight: 'bold' } },
      data: chartData,
    }]
  })
}

const fetchData = async () => {
  const appId = route.query.id as string
  if (!appId) {
    router.push('/cmdb/app')
    return
  }
  loading.value = true
  try {
    const res: any = await getAppDashboard(Number(appId))
    appData.value = res.data
    nextTick(() => {
      initHostChart()
      initConfigChart()
    })
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  fetchData()
  window.addEventListener('resize', () => {
    hostChart?.resize()
    configChart?.resize()
  })
})
</script>

<style scoped>
.app-detail-page {
  padding: 20px;
}
.info-card {
  margin-top: 20px;
}
.stats-row {
  margin-top: 20px;
}
.stat-item {
  display: flex;
  align-items: center;
  gap: 16px;
}
.stat-icon {
  width: 48px;
  height: 48px;
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 24px;
}
.stat-value {
  font-size: 24px;
  font-weight: bold;
  color: #303133;
}
.stat-label {
  font-size: 14px;
  color: #909399;
  margin-top: 4px;
}
.chart-row {
  margin-top: 20px;
}
.chart-container {
  height: 280px;
}
.list-card {
  margin-top: 20px;
}
.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
</style>
