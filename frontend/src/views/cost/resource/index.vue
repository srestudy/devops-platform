<template>
  <div>
    <el-card>
      <template #header>
        <div class="card-header">
          <span>云资源管理</span>
        </div>
      </template>

      <el-form :inline="true" :model="queryForm" class="search-form">
        <el-form-item>
          <el-input v-model="queryForm.keyword" placeholder="名称/ID" clearable />
        </el-form-item>
        <el-form-item>
          <el-select v-model="queryForm.resource_type" placeholder="类型" clearable>
            <el-option label="ECS" value="ecs" />
            <el-option label="RDS" value="rds" />
            <el-option label="SLB" value="slb" />
            <el-option label="OSS" value="oss" />
            <el-option label="Redis" value="redis" />
            <el-option label="K8s" value="k8s" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleSearch">查询</el-button>
          <el-button @click="resetQuery">重置</el-button>
        </el-form-item>
      </el-form>

      <el-table :data="tableData" v-loading="loading" border>
        <el-table-column prop="resource_name" label="名称" />
        <el-table-column prop="resource_id" label="资源ID" show-overflow-tooltip />
        <el-table-column prop="resource_type" label="类型">
          <template #default="{ row }">
            <el-tag>{{ row.resource_type.toUpperCase() }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="account_name" label="账号" />
        <el-table-column prop="region" label="区域" />
        <el-table-column prop="status" label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="row.status === 'running' ? 'success' : 'info'">{{ row.status }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="monthly_cost" label="月费用" width="120">
          <template #default="{ row }">¥{{ row.monthly_cost }}</template>
        </el-table-column>
        <el-table-column prop="app_name" label="归属应用" />
        <el-table-column prop="env_name" label="归属环境" />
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
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'
import request from '@/utils/request'

const loading = ref(false)
const tableData = ref([])
const queryForm = reactive<any>({ keyword: '', resource_type: '' })
const pagination = reactive({ page: 1, page_size: 10, total: 0 })

const fetchData = async () => {
  loading.value = true
  try {
    const res: any = await request.get('/cost/resources/', { params: { page: pagination.page, page_size: pagination.page_size, ...queryForm } })
    tableData.value = res.data.results
    pagination.total = res.data.total
  } finally {
    loading.value = false
  }
}

const handleSearch = () => { pagination.page = 1; fetchData() }
const resetQuery = () => { Object.assign(queryForm, { keyword: '', resource_type: '' }); handleSearch() }

onMounted(fetchData)
</script>

<style scoped>
.card-header { display: flex; justify-content: space-between; align-items: center; }
.search-form { margin-bottom: 20px; }
</style>
