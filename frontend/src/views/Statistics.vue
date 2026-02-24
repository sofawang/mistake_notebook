<template>
  <div class="statistics">
    <el-card>
      <template #header>
        <span>统计报表</span>
      </template>

      <el-tabs v-model="activeTab">
        <el-tab-pane label="按科目统计" name="subject">
          <el-table :data="subjectStats" style="width: 100%">
            <el-table-column prop="subject_name" label="科目" />
            <el-table-column prop="total_mistakes" label="错题总数" />
            <el-table-column prop="mastered_count" label="已掌握" />
            <el-table-column label="掌握率">
              <template #default="{ row }">
                <el-progress :percentage="row.mastery_rate" />
              </template>
            </el-table-column>
          </el-table>
        </el-tab-pane>

        <el-tab-pane label="按知识点统计" name="knowledge">
          <el-form :inline="true">
            <el-form-item label="科目">
              <el-select v-model="selectedSubject" placeholder="全部" clearable @change="loadKnowledgeStats">
                <el-option v-for="subject in subjects" :key="subject.id" :label="subject.name" :value="subject.id" />
              </el-select>
            </el-form-item>
          </el-form>

          <el-table :data="knowledgeStats" style="width: 100%">
            <el-table-column prop="knowledge_point_name" label="知识点" min-width="150" />
            <el-table-column prop="chapter" label="章节" width="150" />
            <el-table-column prop="mistake_count" label="错题数" width="100" />
            <el-table-column prop="mastered_count" label="已掌握" width="100" />
            <el-table-column label="最近出错时间" width="180">
              <template #default="{ row }">
                {{ row.last_mistake_at ? new Date(row.last_mistake_at).toLocaleString('zh-CN') : '-' }}
              </template>
            </el-table-column>
          </el-table>
        </el-tab-pane>
      </el-tabs>
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { getStatisticsBySubject, getStatisticsByKnowledgePoint, getSubjects } from '@/api'

const activeTab = ref('subject')
const subjectStats = ref([])
const knowledgeStats = ref([])
const subjects = ref([])
const selectedSubject = ref(null)

onMounted(async () => {
  subjects.value = await getSubjects()
  await loadSubjectStats()
  await loadKnowledgeStats()
})

const loadSubjectStats = async () => {
  subjectStats.value = await getStatisticsBySubject()
}

const loadKnowledgeStats = async () => {
  knowledgeStats.value = await getStatisticsByKnowledgePoint(selectedSubject.value)
}
</script>

<style scoped>
</style>
