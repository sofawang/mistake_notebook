<template>
  <div class="api-keys">
    <el-card>
      <template #header>
        <div class="header-container">
          <span>API Key 管理</span>
          <el-button type="primary" @click="showCreateDialog = true">生成新 Key</el-button>
        </div>
      </template>

      <el-alert
        title="API Key 用于第三方应用访问"
        type="info"
        :closable="false"
        style="margin-bottom: 20px"
      >
        <p>API Key 可以让 OpenClaw 等第三方应用安全地访问您的错题数据，无需暴露密码。</p>
        <p>请妥善保管您的 API Key，不要分享给他人。</p>
      </el-alert>

      <el-table :data="apiKeys" style="width: 100%" v-loading="loading">
        <el-table-column prop="name" label="名称" width="150" />
        <el-table-column prop="key" label="Key" min-width="200">
          <template #default="{ row }">
            <code>{{ row.key }}</code>
          </template>
        </el-table-column>
        <el-table-column label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="row.is_active ? 'success' : 'danger'">
              {{ row.is_active ? '激活' : '已禁用' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="创建时间" width="180">
          <template #default="{ row }">
            {{ formatDate(row.created_at) }}
          </template>
        </el-table-column>
        <el-table-column label="最后使用" width="180">
          <template #default="{ row }">
            {{ row.last_used_at ? formatDate(row.last_used_at) : '从未使用' }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="100" fixed="right">
          <template #default="{ row }">
            <el-button type="danger" size="small" @click="handleRevoke(row.id)">撤销</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <el-dialog v-model="showCreateDialog" title="生成新的 API Key" width="500px">
      <el-form :model="createForm" :rules="rules" ref="formRef" label-width="100px">
        <el-form-item label="Key 名称" prop="name">
          <el-input v-model="createForm.name" placeholder="例如：OpenClaw" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showCreateDialog = false">取消</el-button>
        <el-button type="primary" @click="handleCreate" :loading="creating">生成</el-button>
      </template>
    </el-dialog>

    <el-dialog v-model="showKeyDialog" title="API Key 已生成" width="600px">
      <el-alert
        title="请立即复制保存，关闭后将无法再次查看完整 Key"
        type="warning"
        :closable="false"
        style="margin-bottom: 20px"
      />
      <div class="key-display">
        <el-input v-model="newApiKey" readonly>
          <template #append>
            <el-button @click="copyKey">复制</el-button>
          </template>
        </el-input>
      </div>
      <template #footer>
        <el-button type="primary" @click="showKeyDialog = false">我已保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { getApiKeys, createApiKey, revokeApiKey } from '@/api'

const apiKeys = ref([])
const loading = ref(false)
const showCreateDialog = ref(false)
const showKeyDialog = ref(false)
const creating = ref(false)
const newApiKey = ref('')
const formRef = ref(null)

const createForm = ref({
  name: ''
})

const rules = {
  name: [{ required: true, message: '请输入 Key 名称', trigger: 'blur' }]
}

onMounted(async () => {
  await loadApiKeys()
})

const loadApiKeys = async () => {
  loading.value = true
  try {
    apiKeys.value = await getApiKeys()
  } finally {
    loading.value = false
  }
}

const handleCreate = async () => {
  await formRef.value.validate()
  creating.value = true
  try {
    const result = await createApiKey(createForm.value.name)
    newApiKey.value = result.key
    showCreateDialog.value = false
    showKeyDialog.value = true
    createForm.value.name = ''
    await loadApiKeys()
  } finally {
    creating.value = false
  }
}

const copyKey = () => {
  navigator.clipboard.writeText(newApiKey.value)
  ElMessage.success('已复制到剪贴板')
}

const handleRevoke = async (id) => {
  await ElMessageBox.confirm('确定要撤销这个 API Key 吗？撤销后将无法恢复。', '提示', {
    type: 'warning'
  })
  await revokeApiKey(id)
  ElMessage.success('API Key 已撤销')
  await loadApiKeys()
}

const formatDate = (dateStr) => {
  return new Date(dateStr).toLocaleString('zh-CN')
}
</script>

<style scoped>
.header-container {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.key-display {
  margin: 20px 0;
}

code {
  font-family: 'Courier New', monospace;
  background: #f5f7fa;
  padding: 2px 6px;
  border-radius: 3px;
}
</style>

