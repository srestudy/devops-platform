<template>
  <div>
    <el-card>
      <template #header>
        <div class="card-header">
          <span>告警规则</span>
          <el-button type="primary" @click="handleAdd">新增规则</el-button>
        </div>
      </template>
      <el-empty description="功能开发中" />
    </el-card>
  </div>
</template>
<script setup>
const handleAdd = () => {}
</script>
<style scoped>.card-header { display: flex; justify-content: space-between; align-items: center; }</style>
