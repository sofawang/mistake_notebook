<template>
  <div class="mistake-add">
    <el-card>
      <template #header>
        <span>添加错题</span>
      </template>
      <el-form :model="form" :rules="rules" ref="formRef" label-width="100px">
        <el-form-item label="科目" prop="subject_id">
          <el-select v-model="form.subject_id" placeholder="请选择科目">
            <el-option v-for="subject in subjects" :key="subject.id" :label="subject.name" :value="subject.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="来源">
          <el-input v-model="form.source" placeholder="如：期中考试、作业等（可选）" />
        </el-form-item>
        <el-form-item label="日期">
          <el-date-picker v-model="form.source_date" type="date" placeholder="选择日期（可选）" value-format="YYYY-MM-DD" />
        </el-form-item>
        <el-form-item label="上传图片" prop="images">
          <el-upload
            v-model:file-list="fileList"
            :auto-upload="false"
            :limit="5"
            list-type="picture-card"
            accept="image/*"
            :on-preview="handlePreview"
            :on-remove="handleRemove"
          >
            <el-icon><Plus /></el-icon>
          </el-upload>
          <div class="upload-tip">支持上传多张图片，最多5张</div>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" :loading="loading" @click="handleSubmit">提交</el-button>
          <el-button @click="handleReset">重置</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <el-dialog v-model="previewVisible" title="图片预览">
      <img :src="previewUrl" style="width: 100%" />
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { getSubjects, createMistake } from '@/api'

const router = useRouter()

const form = ref({
  subject_id: null,
  source: '',
  source_date: ''
})

const rules = {
  subject_id: [{ required: true, message: '请选择科目', trigger: 'change' }]
}

const formRef = ref(null)
const fileList = ref([])
const subjects = ref([])
const loading = ref(false)
const previewVisible = ref(false)
const previewUrl = ref('')

onMounted(async () => {
  subjects.value = await getSubjects()
})

const handlePreview = (file) => {
  previewUrl.value = file.url
  previewVisible.value = true
}

const handleRemove = (file, uploadFiles) => {
  fileList.value = uploadFiles
}

const handleSubmit = async () => {
  // 先验证表单
  try {
    await formRef.value.validate()
  } catch (error) {
    return
  }

  // 再检查图片
  if (fileList.value.length === 0) {
    ElMessage.warning('请上传图片')
    return
  }

  loading.value = true
  try {
    const formData = new FormData()
    formData.append('subject_id', form.value.subject_id)
    if (form.value.source) {
      formData.append('source', form.value.source)
    }
    if (form.value.source_date) {
      formData.append('source_date', form.value.source_date)
    }
    fileList.value.forEach(file => {
      formData.append('images', file.raw)
    })

    await createMistake(formData)
    ElMessage.success('错题添加成功，正在进行AI分析...')
    router.push('/mistakes')
  } catch (error) {
    console.error(error)
  } finally {
    loading.value = false
  }
}

const handleReset = () => {
  formRef.value.resetFields()
  fileList.value = []
}
</script>

<style scoped>
.upload-tip {
  font-size: 12px;
  color: #909399;
  margin-top: 5px;
}
</style>
