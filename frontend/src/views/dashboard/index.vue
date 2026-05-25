<template>
  <div>
    <el-row :gutter="20">
      <el-col :span="6" v-for="item in stats" :key="item.title">
        <el-card shadow="hover">
          <div class="stat-item">
            <el-icon :size="40" :color="item.color"><component :is="item.icon" /></el-icon>
            <div class="stat-info">
              <div class="stat-title">{{ item.title }}</div>
              <div class="stat-value">{{ item.value }}</div>
            </div>
          </div>
        </el-card>
      </el-col>
    </el-row>
    
    <el-row :gutter="20" style="margin-top: 20px">
      <el-col :span="12">
        <el-card title="系统公告">
          <template #header>
            <span>系统公告</span>
          </template>
          <el-timeline>
            <el-timeline-item
              v-for="(notice, index) in notices"
              :key="index"
              :timestamp="notice.time"
            >
              {{ notice.content }}
            </el-timeline-item>
          </el-timeline>
        </el-card>
      </el-col>
      <el-col :span="12">
        <el-card>
          <template #header>
            <span>快速入口</span>
          </template>
          <div class="quick-links">
            <el-button type="primary" @click="$router.push('/jobs')">新建构建</el-button>
            <el-button type="success" @click="$router.push('/releases')">发布应用</el-button>
            <el-button type="warning" @click="$router.push('/apps')">应用管理</el-button>
            <el-button type="info" @click="$router.push('/users')">用户管理</el-button>
          </div>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'

const stats = ref([
  { title: '应用数量', value: 0, icon: 'Box', color: '#409EFF' },
  { title: 'Jenkins Job', value: 0, icon: 'Calendar', color: '#67C23A' },
  { title: '今日构建', value: 0, icon: 'VideoPlay', color: '#E6A23C' },
  { title: '待审批发布', value: 0, icon: 'Tickets', color: '#F56C6C' },
])

const notices = ref([
  { content: 'DevOps 效能平台正式上线', time: '2024-01-01' },
  { content: '新增 CI/CD 流水线功能', time: '2024-01-15' },
  { content: '支持 Jenkins 多服务器管理', time: '2024-02-01' },
])
</script>

<style scoped>
.stat-item {
  display: flex;
  align-items: center;
  gap: 15px;
}
.stat-info {
  flex: 1;
}
.stat-title {
  color: #909399;
  font-size: 14px;
}
.stat-value {
  font-size: 24px;
  font-weight: bold;
  color: #303133;
  margin-top: 5px;
}
.quick-links {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
}
</style>
