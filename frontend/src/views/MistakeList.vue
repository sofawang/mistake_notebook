<template>
  <div class="mistake-list">
    <el-card>
      <template #header>
        <div class="header">
          <span>错题列表</span>
          <el-button type="primary" @click="$router.push('/mistakes/add')">添加错题</el-button>
        </div>
      </template>

      <el-form :inline="true" :model="filters">
        <el-form-item label="科目">
          <el-select v-model="filters.subject_id" placeholder="全部" clearable @change="loadMistakes">
            <el-option v-for="subject in subjects" :key="subject.id" :label="subject.name" :value="subject.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="状态">
          <el-select v-model="filters.status" placeholder="全部" clearable @change="loadMistakes">
            <el-option label="待订正" value="original" />
            <el-option label="待巩固" value="redone" />
            <el-option label="已巩固" value="mastered" />
          </el-select>
        </el-form-item>
      </el-form>

      <el-table :data="mistakes" style="width: 100%" v-loading="loading">
        <el-table-column prop="id" label="ID" width="80" />
        <el-table-column label="题目" min-width="200">
          <template #default="{ row }">
            <div class="title-cell">
              <MathContent :content="row.title || row.content?.substring(0, 100) || '暂无内容'" />
            </div>
          </template>
        </el-table-column>
        <el-table-column label="科目" width="100">
          <template #default="{ row }">
            {{ getSubjectName(row.subject_id) }}
          </template>
        </el-table-column>
        <el-table-column label="知识点" width="150">
          <template #default="{ row }">
            <el-tag v-for="(kp, idx) in row.knowledge_points?.slice(0, 2)" :key="idx" size="small" style="margin-right: 5px">
              {{ kp }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="getStatusType(row.status)">{{ getStatusText(row.status) }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="创建时间" width="180">
          <template #default="{ row }">
            {{ formatDate(row.created_at) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="200" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" size="small" @click="viewDetail(row.id)">查看</el-button>
            <el-button type="danger" size="small" @click="handleDelete(row.id)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>

      <el-pagination
        v-model:current-page="pagination.page"
        :page-size="pagination.limit"
        :total="pagination.total"
        layout="total, prev, pager, next"
        @current-change="loadMistakes"
        style="margin-top: 20px; justify-content: center"
      />
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessageBox, ElMessage } from 'element-plus'
import { getMistakes, getSubjects, deleteMistake } from '@/api'
import MathContent from '@/components/MathContent.vue'

const router = useRouter()

const mistakes = ref([])
const subjects = ref([])
const loading = ref(false)

const filters = ref({
  subject_id: null,
  status: null
})

const pagination = ref({
  page: 1,
  limit: 20,
  total: 0
})

onMounted(async () => {
  subjects.value = await getSubjects()
  await loadMistakes()
})

const loadMistakes = async () => {
  loading.value = true
  try {
    const params = {
      skip: (pagination.value.page - 1) * pagination.value.limit,
      limit: pagination.value.limit
    }
    if (filters.value.subject_id) {
      params.subject_id = filters.value.subject_id
    }
    if (filters.value.status) {
      params.status = filters.value.status
    }
    mistakes.value = await getMistakes(params)
  } finally {
    loading.value = false
  }
}

const getSubjectName = (subjectId) => {
  const subject = subjects.value.find(s => s.id === subjectId)
  return subject?.name || ''
}

const getStatusType = (status) => {
  const map = {
    original: 'danger',
    redone: 'warning',
    mastered: 'success'
  }
  return map[status] || ''
}

const getStatusText = (status) => {
  const map = {
    original: '待订正',
    redone: '待巩固',
    mastered: '已巩固'
  }
  return map[status] || status
}

const formatDate = (dateStr) => {
  return new Date(dateStr).toLocaleString('zh-CN')
}

const viewDetail = (id) => {
  router.push(`/mistakes/${id}`)
}

const handleDelete = async (id) => {
  await ElMessageBox.confirm('确定要删除这道错题吗？', '提示', {
    type: 'warning'
  })
  await deleteMistake(id)
  ElMessage.success('删除成功')
  await loadMistakes()
}
</script>

<style scoped>
.header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.title-cell {
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}
</style>
