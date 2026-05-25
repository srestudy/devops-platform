<template>
  <div>
    <el-card>
      <template #header>
        <div class="card-header">
          <span>操作日志</span>
        </div>
      </template>

      <el-form :inline="true" :model="queryForm" class="search-form">
        <el-form-item>
          <el-input v-model="queryForm.keyword" placeholder="用户/路径" clearable />
        </el-form-item>
        <el-form-item>
          <el-select v-model="queryForm.module" placeholder="模块" clearable>
            <el-option label="system" value="system" />
            <el-option label="jenkins" value="jenkins" />
            <el-option label="cmdb" value="cmdb" />
            <el-option label="cicd" value="cicd" />
            <el-option label="deploy" value="deploy" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleSearch">查询</el-button>
          <el-button @click="resetQuery">重置</el-button>
        </el-form-item>
      </el-form>

      <el-table :data="tableData" v-loading="loading" border>
        <el-table-column prop="user" label="用户" width="120">
          <template #default="{ row }">{{ row.user || '-' }}</template>
        </el-table-column>
        <el-table-column prop="module" label="模块" width="120" />
        <el-table-column prop="action" label="操作" width="100" />
        <el-table-column prop="request_method" label="方法" width="80" />
        <el-table-column prop="request_path" label="路径" show-overflow-tooltip />
        <el-table-column prop="response_code" label="状态码" width="100">
          <template #default="{ row }">
            <el-tag :type="row.response_code >= 200 && row.response_code < 300 ? 'success' : 'danger'">{{ row.response_code }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="ip" label="IP" width="140" />
        <el-table-column prop="duration" label="耗时(s)" width="100" />
        <el-table-column prop="created_at" label="时间" />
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
const queryForm = reactive<any>({ keyword: '', module: '' })
const pagination = reactive({ page: 1, page_size: 10, total: 0 })

const fetchData = async () => {
  loading.value = true
  try {
    const res: any = await request.get('/system/logs/', { params: { page: pagination.page, page_size: pagination.page_size, ...queryForm } })
    tableData.value = res.data.results
    pagination.total = res.data.total
  } finally {
    loading.value = false
  }
}

const handleSearch = () => { pagination.page = 1; fetchData() }
const resetQuery = () => { Object.assign(queryForm, { keyword: '', module: '' }); handleSearch() }

onMounted(fetchData)
</script>

<style scoped>
.card-header { display: flex; justify-content: space-between; align-items: center; }
.search-form { margin-bottom: 20px; }
</style>
