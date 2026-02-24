<template>
  <div class="mistake-detail" v-loading="loading">
    <el-card v-if="mistake">
      <template #header>
        <div class="header">
          <span>错题详情</span>
          <el-tag :type="getStatusType(mistake.status)">{{ getStatusText(mistake.status) }}</el-tag>
        </div>
      </template>

      <el-descriptions :column="2" border>
        <el-descriptions-item label="科目">{{ getSubjectName(mistake.subject_id) }}</el-descriptions-item>
        <el-descriptions-item label="状态">{{ getStatusText(mistake.status) }}</el-descriptions-item>
        <el-descriptions-item label="章节">{{ mistake.chapter || '未分析' }}</el-descriptions-item>
        <el-descriptions-item label="题型">{{ mistake.question_type || '未分析' }}</el-descriptions-item>
        <el-descriptions-item label="来源" :span="2">{{ mistake.source || '无' }}</el-descriptions-item>
      </el-descriptions>

      <el-divider />

      <div class="section">
        <h3>题目图片</h3>
        <div class="images">
          <el-image
            v-for="img in mistake.images"
            :key="img.id"
            :src="`/uploads/${img.image_path}`"
            :preview-src-list="mistake.images.map(i => `/uploads/${i.image_path}`)"
            fit="cover"
            style="width: 200px; height: 200px; margin-right: 10px"
          />
        </div>
      </div>

      <div class="section">
        <h3>题目内容
          <el-tooltip content="修改后点击此按钮重新分析" placement="top">
            <el-button
              type="primary"
              size="small"
              :loading="reanalyzing"
              @click="handleReanalyze"
              style="margin-left: 10px"
            >
              重新分析
            </el-button>
          </el-tooltip>
        </h3>
        <div v-if="!isEditingContent" class="content-box" @click="isEditingContent = true" style="cursor: pointer;">
          <MathContent :content="mistake.content" />
          <el-text type="info" size="small" style="display: block; margin-top: 10px;">点击编辑</el-text>
        </div>
        <div v-else>
          <el-input v-model="mistake.content" type="textarea" :rows="6" @blur="handleContentBlur" />
          <el-text type="info" size="small" style="margin-top: 5px">提示：OCR识别可能不准确，可以手动修改后点击"重新分析"按钮。数学公式请用LaTeX格式，如 $x^2+1$</el-text>
        </div>
      </div>

      <div class="section" v-if="mistake.correct_answer">
        <h3>正确答案</h3>
        <div class="content-box">
          <MathContent :content="mistake.correct_answer" />
        </div>
      </div>

      <div class="section" v-if="mistake.analysis">
        <h3>错因分析</h3>
        <div class="content-box">
          <MathContent :content="mistake.analysis" />
        </div>
      </div>

      <div class="section" v-if="mistake.knowledge_points && mistake.knowledge_points.length > 0">
        <h3>知识点</h3>
        <el-tag v-for="(kp, idx) in mistake.knowledge_points" :key="idx" style="margin-right: 10px">{{ kp }}</el-tag>
      </div>

      <el-divider />

      <div class="actions">
        <el-button v-if="mistake.status === 'original'" type="primary" @click="showRedoDialog = true">重做</el-button>
        <el-button v-if="mistake.status === 'redone'" type="success" @click="handleGeneratePractice">生成练习题</el-button>
        <el-button @click="$router.back()">返回</el-button>
      </div>
    </el-card>

    <el-dialog v-model="showRedoDialog" title="重做错题" width="500px">
      <el-upload
        :auto-upload="false"
        :limit="1"
        accept="image/*"
        :on-change="handleRedoFileChange"
      >
        <el-button type="primary">上传答案图片</el-button>
      </el-upload>
      <template #footer>
        <el-button @click="showRedoDialog = false">取消</el-button>
        <el-button type="primary" :loading="redoLoading" @click="handleRedo">提交</el-button>
      </template>
    </el-dialog>

    <el-dialog v-model="showPracticeDialog" title="练习题" width="800px">
      <div v-for="(practice, idx) in practiceQuestions" :key="practice.id" class="practice-item">
        <h4>练习题 {{ idx + 1 }}</h4>
        <div class="content-box">
          <MathContent :content="practice.question_content" />
        </div>
        <div v-if="!practice.user_answer">
          <el-upload
            :auto-upload="false"
            :limit="1"
            accept="image/*"
            :on-change="(file) => handlePracticeFileChange(practice.id, file)"
          >
            <el-button size="small">上传答案</el-button>
          </el-upload>
        </div>
        <div v-else>
          <el-tag :type="practice.is_correct ? 'success' : 'danger'">
            {{ practice.is_correct ? '正确' : '错误' }}
          </el-tag>
        </div>
      </div>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { ElMessage } from 'element-plus'
import { getMistakeDetail, getSubjects, updateMistake, redoMistake, generatePractice, submitPracticeAnswer, reanalyzeMistake } from '@/api'
import MathContent from '@/components/MathContent.vue'

const route = useRoute()
const mistakeId = route.params.id

const mistake = ref(null)
const subjects = ref([])
const loading = ref(false)
const reanalyzing = ref(false)
const isEditingContent = ref(false)
const showRedoDialog = ref(false)
const showPracticeDialog = ref(false)
const redoLoading = ref(false)
const redoFile = ref(null)
const practiceQuestions = ref([])
const practiceFiles = ref({})

onMounted(async () => {
  subjects.value = await getSubjects()
  await loadDetail()
})

const loadDetail = async () => {
  loading.value = true
  try {
    mistake.value = await getMistakeDetail(mistakeId)
  } finally {
    loading.value = false
  }
}

const getSubjectName = (subjectId) => {
  const subject = subjects.value.find(s => s.id === subjectId)
  return subject?.name || ''
}

const getStatusType = (status) => {
  const map = { original: 'danger', redone: 'warning', mastered: 'success' }
  return map[status] || ''
}

const getStatusText = (status) => {
  const map = { original: '待订正', redone: '待巩固', mastered: '已巩固' }
  return map[status] || status
}

const handleUpdate = async () => {
  await updateMistake(mistakeId, { content: mistake.value.content })
  ElMessage.success('更新成功')
}

const handleContentBlur = async () => {
  await handleUpdate()
  isEditingContent.value = false
}

const handleReanalyze = async () => {
  if (!mistake.value.content || mistake.value.content.trim() === '') {
    ElMessage.warning('题目内容不能为空')
    return
  }

  reanalyzing.value = true
  try {
    mistake.value = await reanalyzeMistake(mistakeId)
    ElMessage.success('重新分析完成')
  } catch (error) {
    ElMessage.error('重新分析失败：' + (error.response?.data?.detail || error.message))
  } finally {
    reanalyzing.value = false
  }
}

const handleRedoFileChange = (file) => {
  redoFile.value = file
}

const handleRedo = async () => {
  if (!redoFile.value) {
    ElMessage.warning('请上传答案图片')
    return
  }

  redoLoading.value = true
  try {
    const formData = new FormData()
    formData.append('image', redoFile.value.raw)
    await redoMistake(mistakeId, formData)
    ElMessage.success('重做提交成功')
    showRedoDialog.value = false
    await loadDetail()
  } finally {
    redoLoading.value = false
  }
}

const handleGeneratePractice = async () => {
  loading.value = true
  try {
    practiceQuestions.value = await generatePractice(mistakeId)
    showPracticeDialog.value = true
    ElMessage.success('练习题生成成功')
  } finally {
    loading.value = false
  }
}

const handlePracticeFileChange = (practiceId, file) => {
  practiceFiles.value[practiceId] = file
  submitPractice(practiceId)
}

const submitPractice = async (practiceId) => {
  const file = practiceFiles.value[practiceId]
  if (!file) return

  const formData = new FormData()
  formData.append('image', file.raw)
  const result = await submitPracticeAnswer(practiceId, formData)

  const idx = practiceQuestions.value.findIndex(p => p.id === practiceId)
  if (idx !== -1) {
    practiceQuestions.value[idx] = result
  }

  if (result.is_correct) {
    ElMessage.success('回答正确！')
  } else {
    ElMessage.error('回答错误，请继续努力')
  }

  await loadDetail()
}
</script>

<style scoped>
.header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.section {
  margin: 20px 0;
}

.section h3 {
  margin-bottom: 10px;
  color: #303133;
}

.content-box {
  padding: 15px;
  background: #f5f7fa;
  border-radius: 4px;
}

.images {
  display: flex;
  flex-wrap: wrap;
}

.actions {
  margin-top: 20px;
}

.practice-item {
  margin-bottom: 20px;
  padding-bottom: 20px;
  border-bottom: 1px solid #ebeef5;
}

.practice-item:last-child {
  border-bottom: none;
}
</style>
