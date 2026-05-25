<template>
  <div>
    <el-card>
      <template #header>
        <div class="card-header">
          <span>账单管理</span>
        </div>
      </template>

      <el-form :inline="true" :model="queryForm" class="search-form">
        <el-form-item>
          <el-date-picker v-model="queryForm.date_range" type="monthrange" range-separator="至" start-placeholder="开始月份" end-placeholder="结束月份" value-format="YYYY-MM" />
        </el-form-item>
        <el-form-item>
          <el-select v-model="queryForm.account" placeholder="云账号" clearable>
            <el-option v-for="a in accountList" :key="a.id" :label="a.name" :value="a.id" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleSearch">查询</el-button>
          <el-button @click="resetQuery">重置</el-button>
        </el-form-item>
      </el-form>

      <el-table :data="tableData" v-loading="loading" border>
        <el-table-column prop="bill_date" label="账单日期" />
        <el-table-column prop="account_name" label="云账号" />
        <el-table-column prop="resource_name" label="资源" />
        <el-table-column prop="product_name" label="产品" />
        <el-table-column prop="amount" label="金额">
          <template #default="{ row }">¥{{ row.amount }}</template>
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
const queryForm = reactive<any>({ date_range: [], account: '' })
const pagination = reactive({ page: 1, page_size: 10, total: 0 })
const accountList = ref([])

const fetchData = async () => {
  loading.value = true
  try {
    const params: any = { page: pagination.page, page_size: pagination.page_size }
    if (queryForm.account) params.account = queryForm.account
    if (queryForm.date_range && queryForm.date_range.length === 2) {
      params.bill_date__gte = queryForm.date_range[0] + '-01'
      params.bill_date__lte = queryForm.date_range[1] + '-01'
    }
    const res: any = await request.get('/cost/bills/', { params })
    tableData.value = res.data.results
    pagination.total = res.data.total
  } finally {
    loading.value = false
  }
}

const handleSearch = () => { pagination.page = 1; fetchData() }
const resetQuery = () => { Object.assign(queryForm, { date_range: [], account: '' }); handleSearch() }

onMounted(async () => {
  fetchData()
  const res: any = await request.get('/cost/accounts/', { params: { page_size: 1000 } })
  accountList.value = res.data.results
})
</script>

<style scoped>
.card-header { display: flex; justify-content: space-between; align-items: center; }
.search-form { margin-bottom: 20px; }
</style>
