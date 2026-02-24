<template>
  <div class="weak-points">
    <el-card>
      <template #header>
        <div class="header-container">
          <span>知识薄弱点</span>
          <el-select v-model="selectedSubject" placeholder="全部科目" clearable @change="loadWeakPoints" style="width: 150px">
            <el-option label="全部科目" :value="null" />
            <el-option v-for="subject in subjects" :key="subject.id" :label="subject.name" :value="subject.id" />
          </el-select>
        </div>
      </template>

      <el-table :data="weakPoints" style="width: 100%" v-loading="loading">
        <el-table-column prop="knowledge_point_name" label="知识点" min-width="150" />
        <el-table-column prop="subject_name" label="科目" width="100" />
        <el-table-column prop="chapter" label="章节" width="150" />
        <el-table-column prop="mistake_count" label="错题数" width="100" />
        <el-table-column prop="mastered_count" label="已掌握" width="100" />
        <el-table-column label="掌握率" width="100">
          <template #default="{ row }">
            {{ calculateMasteryRate(row) }}%
          </template>
        </el-table-column>
        <el-table-column label="操作" width="250" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" size="small" @click="viewMistakes(row.knowledge_point_id)">查看错题</el-button>
            <el-button type="success" size="small" @click="generatePractice(row.knowledge_point_id)">生成练习</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <el-dialog v-model="showMistakesDialog" title="相关错题" width="80%">
      <el-table :data="relatedMistakes">
        <el-table-column label="题目" min-width="200">
          <template #default="{ row }">
            <MathContent :content="row.title || row.content?.substring(0, 100) || '暂无内容'" />
          </template>
        </el-table-column>
        <el-table-column label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="getStatusType(row.status)">{{ getStatusText(row.status) }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="100">
          <template #default="{ row }">
            <el-button type="primary" size="small" @click="viewDetail(row.id)">查看</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-dialog>

    <el-dialog v-model="showPracticeDialog" title="练习题" width="800px">
      <div v-for="(practice, idx) in practiceQuestions" :key="practice.id" class="practice-item">
        <h4>练习题 {{ idx + 1 }}</h4>
        <div class="content-box">
          <MathContent :content="practice.question_content" />
        </div>
        <div class="answer-box">
          <strong>正确答案：</strong>
          <MathContent :content="practice.correct_answer" />
        </div>
      </div>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { getWeakPoints, getWeakPointMistakes, generateWeakPointPractice, getSubjects } from '@/api'
import MathContent from '@/components/MathContent.vue'

const router = useRouter()

const weakPoints = ref([])
const subjects = ref([])
const selectedSubject = ref(null)
const loading = ref(false)
const showMistakesDialog = ref(false)
const showPracticeDialog = ref(false)
const relatedMistakes = ref([])
const practiceQuestions = ref([])

onMounted(async () => {
  await loadSubjects()
  await loadWeakPoints()
})

const loadSubjects = async () => {
  try {
    subjects.value = await getSubjects()
  } catch (error) {
    console.error('加载科目失败:', error)
  }
}

const loadWeakPoints = async () => {
  loading.value = true
  try {
    weakPoints.value = await getWeakPoints(selectedSubject.value)
  } finally {
    loading.value = false
  }
}

const calculateMasteryRate = (row) => {
  if (row.mistake_count === 0) return 0
  return Math.round((row.mastered_count / row.mistake_count) * 100)
}

const viewMistakes = async (knowledgePointId) => {
  relatedMistakes.value = await getWeakPointMistakes(knowledgePointId)
  showMistakesDialog.value = true
}

const generatePractice = async (knowledgePointId) => {
  loading.value = true
  try {
    practiceQuestions.value = await generateWeakPointPractice(knowledgePointId)
    showPracticeDialog.value = true
    ElMessage.success('练习题生成成功')
  } finally {
    loading.value = false
  }
}

const getStatusType = (status) => {
  const map = { original: 'danger', redone: 'warning', mastered: 'success' }
  return map[status] || ''
}

const getStatusText = (status) => {
  const map = { original: '待订正', redone: '待巩固', mastered: '已巩固' }
  return map[status] || status
}

const viewDetail = (id) => {
  router.push(`/mistakes/${id}`)
  showMistakesDialog.value = false
}
</script>

<style scoped>
.header-container {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.practice-item {
  margin-bottom: 20px;
  padding-bottom: 20px;
  border-bottom: 1px solid #ebeef5;
}

.practice-item:last-child {
  border-bottom: none;
}

.content-box {
  padding: 15px;
  background: #f5f7fa;
  border-radius: 4px;
  margin: 10px 0;
  line-height: 1.6;
}

.answer-box {
  padding: 10px;
  background: #e6f7ff;
  border-radius: 4px;
  margin-top: 10px;
}
</style>
