<template>
  <div class="dashboard">
    <el-row :gutter="20">
      <el-col :span="6">
        <el-card>
          <div class="stat-card">
            <div class="stat-icon" style="background: #409eff">
              <el-icon><Document /></el-icon>
            </div>
            <div class="stat-content">
              <div class="stat-value">{{ stats.total_mistakes || 0 }}</div>
              <div class="stat-label">错题总数</div>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card>
          <div class="stat-card">
            <div class="stat-icon" style="background: #67c23a">
              <el-icon><Check /></el-icon>
            </div>
            <div class="stat-content">
              <div class="stat-value">{{ stats.mastered_count || 0 }}</div>
              <div class="stat-label">已掌握</div>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card>
          <div class="stat-card">
            <div class="stat-icon" style="background: #e6a23c">
              <el-icon><Edit /></el-icon>
            </div>
            <div class="stat-content">
              <div class="stat-value">{{ stats.redone_count || 0 }}</div>
              <div class="stat-label">待巩固</div>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card>
          <div class="stat-card">
            <div class="stat-icon" style="background: #f56c6c">
              <el-icon><Warning /></el-icon>
            </div>
            <div class="stat-content">
              <div class="stat-value">{{ stats.weak_points_count || 0 }}</div>
              <div class="stat-label">知识薄弱点</div>
            </div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="20" style="margin-top: 20px">
      <el-col :span="12">
        <el-card>
          <template #header>
            <span>按科目统计</span>
          </template>
          <el-table :data="subjectStats" style="width: 100%">
            <el-table-column prop="subject_name" label="科目" />
            <el-table-column prop="total_mistakes" label="错题数" />
            <el-table-column prop="mastered_count" label="已掌握" />
            <el-table-column prop="mastery_rate" label="掌握率">
              <template #default="{ row }">
                {{ row.mastery_rate }}%
              </template>
            </el-table-column>
          </el-table>
        </el-card>
      </el-col>
      <el-col :span="12">
        <el-card>
          <template #header>
            <span>最近学习动态</span>
          </template>
          <div v-if="stats.recent_stats && stats.recent_stats.length > 0">
            <div v-for="stat in stats.recent_stats" :key="stat.date" class="recent-item">
              <div class="recent-date">{{ stat.date }}</div>
              <div class="recent-stats">
                <span>新增: {{ stat.mistakes_added }}</span>
                <span>重做: {{ stat.mistakes_redone }}</span>
                <span>掌握: {{ stat.mistakes_mastered }}</span>
              </div>
            </div>
          </div>
          <el-empty v-else description="暂无学习记录" />
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { getOverviewStatistics, getStatisticsBySubject } from '@/api'

const stats = ref({})
const subjectStats = ref([])

onMounted(async () => {
  await loadData()
})

const loadData = async () => {
  stats.value = await getOverviewStatistics()
  subjectStats.value = await getStatisticsBySubject()
}
</script>

<style scoped>
.stat-card {
  display: flex;
  align-items: center;
}

.stat-icon {
  width: 60px;
  height: 60px;
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 28px;
  color: #fff;
  margin-right: 15px;
}

.stat-content {
  flex: 1;
}

.stat-value {
  font-size: 28px;
  font-weight: bold;
  color: #303133;
}

.stat-label {
  font-size: 14px;
  color: #909399;
  margin-top: 5px;
}

.recent-item {
  padding: 10px 0;
  border-bottom: 1px solid #ebeef5;
}

.recent-item:last-child {
  border-bottom: none;
}

.recent-date {
  font-weight: bold;
  margin-bottom: 5px;
}

.recent-stats span {
  margin-right: 15px;
  font-size: 14px;
  color: #606266;
}
</style>
