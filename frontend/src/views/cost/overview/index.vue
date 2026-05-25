<template>
  <div>
    <el-row :gutter="20">
      <el-col :span="6">
        <el-card shadow="hover">
          <div class="stat-item">
            <el-icon :size="40" color="#F56C6C"><Money /></el-icon>
            <div class="stat-info">
              <div class="stat-title">本月费用</div>
              <div class="stat-value">¥{{ overview.total_monthly.toFixed(2) }}</div>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover">
          <div class="stat-item">
            <el-icon :size="40" color="#409EFF"><Box /></el-icon>
            <div class="stat-info">
              <div class="stat-title">资源数量</div>
              <div class="stat-value">{{ overview.total_resources }}</div>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover">
          <div class="stat-item">
            <el-icon :size="40" color="#67C23A"><OfficeBuilding /></el-icon>
            <div class="stat-info">
              <div class="stat-title">云账号</div>
              <div class="stat-value">{{ overview.total_accounts }}</div>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover">
          <div class="stat-item">
            <el-icon :size="40" color="#E6A23C"><TrendCharts /></el-icon>
            <div class="stat-info">
              <div class="stat-title">预算使用率</div>
              <div class="stat-value">{{ budgetPercent }}%</div>
            </div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="20" style="margin-top: 20px">
      <el-col :span="12">
        <el-card>
          <template #header><span>近6个月费用趋势</span></template>
          <div ref="trendChart" style="height: 300px"></div>
        </el-card>
      </el-col>
      <el-col :span="12">
        <el-card>
          <template #header><span>费用Top10资源</span></template>
          <el-table :data="overview.top_resources" size="small">
            <el-table-column prop="name" label="资源" show-overflow-tooltip />
            <el-table-column prop="type" label="类型" width="80" />
            <el-table-column prop="cost" label="月费用" width="100">
              <template #default="{ row }">¥{{ row.cost.toFixed(2) }}</template>
            </el-table-column>
          </el-table>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="20" style="margin-top: 20px">
      <el-col :span="12">
        <el-card>
          <template #header><span>按应用分摊</span></template>
          <div ref="appChart" style="height: 300px"></div>
        </el-card>
      </el-col>
      <el-col :span="12">
        <el-card>
          <template #header><span>预算预警</span></template>
          <el-empty v-if="budgets.length === 0" description="暂无预算配置" />
          <div v-else>
            <div v-for="b in budgets" :key="b.id" class="budget-item">
              <div class="budget-header">
                <span>{{ b.name }}</span>
                <span :class="b.percent >= b.alert_threshold ? 'text-danger' : 'text-success'">
                  {{ b.percent }}% / {{ b.alert_threshold }}%
                </span>
              </div>
              <el-progress :percentage="Math.min(b.percent, 100)" :status="b.percent >= b.alert_threshold ? 'exception' : ''" />
            </div>
          </div>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted, nextTick } from 'vue'
import request from '@/utils/request'
import * as echarts from 'echarts'

const overview = reactive<any>({ total_monthly: 0, total_resources: 0, total_accounts: 0, trend: [], top_resources: [], by_app: [] })
const budgets = ref<any[]>([])
const budgetPercent = ref(0)
const trendChart = ref<HTMLElement>()
const appChart = ref<HTMLElement>()

const fetchData = async () => {
  const res: any = await request.get('/cost/bills/overview/')
  Object.assign(overview, res.data)
  
  // 获取预算
  const budgetRes: any = await request.get('/cost/budgets/', { params: { page_size: 1000 } })
  const list = budgetRes.data.results || []
  budgets.value = []
  let totalUsed = 0, totalAmount = 0
  for (const b of list) {
    try {
      const usage: any = await request.get(`/cost/budgets/${b.id}/usage/`)
      budgets.value.push({ ...b, ...usage.data })
      totalUsed += usage.data.used
      totalAmount += usage.data.budget
    } catch {}
  }
  budgetPercent.value = totalAmount > 0 ? Math.round(totalUsed / totalAmount * 100) : 0
  
  nextTick(() => {
    initTrendChart()
    initAppChart()
  })
}

const initTrendChart = () => {
  if (!trendChart.value || overview.trend.length === 0) return
  const chart = echarts.init(trendChart.value)
  chart.setOption({
    tooltip: { trigger: 'axis' },
    xAxis: { type: 'category', data: overview.trend.map((t: any) => t.month) },
    yAxis: { type: 'value', axisLabel: { formatter: '¥{value}' } },
    series: [{
      data: overview.trend.map((t: any) => t.amount),
      type: 'line',
      smooth: true,
      areaStyle: { color: 'rgba(64,158,255,0.2)' },
      lineStyle: { color: '#409EFF' },
      itemStyle: { color: '#409EFF' },
    }]
  })
}

const initAppChart = () => {
  if (!appChart.value || overview.by_app.length === 0) return
  const chart = echarts.init(appChart.value)
  chart.setOption({
    tooltip: { trigger: 'item' },
    series: [{
      type: 'pie',
      radius: ['40%', '70%'],
      data: overview.by_app.map((a: any) => ({ name: a.app, value: a.amount })),
      label: { formatter: '{b}: ¥{c}' }
    }]
  })
}

onMounted(fetchData)
</script>

<style scoped>
.stat-item { display: flex; align-items: center; gap: 15px; }
.stat-info { flex: 1; }
.stat-title { color: #909399; font-size: 14px; }
.stat-value { font-size: 24px; font-weight: bold; color: #303133; margin-top: 5px; }
.budget-item { margin-bottom: 15px; }
.budget-header { display: flex; justify-content: space-between; margin-bottom: 5px; font-size: 14px; }
.text-danger { color: #F56C6C; }
.text-success { color: #67C23A; }
</style>
