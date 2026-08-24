<template>
  <div class="knowledge-page">
    <section class="knowledge-panel">
      <div class="panel-header">
        <div>
          <h2>知识库</h2>
          <p>选择知识库后可以管理其中的技术文档</p>
        </div>

        <el-button type="primary" @click="openCreateDialog">
          新建知识库
        </el-button>
      </div>

      <el-skeleton
        v-if="store.loading"
        :rows="5"
        animated
      />

      <el-empty
        v-else-if="store.knowledgeBases.length === 0"
        description="还没有知识库"
      />

      <div v-else class="knowledge-list">
        <article
          v-for="item in store.knowledgeBases"
          :key="item.id"
          class="knowledge-card"
          :class="{ active: store.selectedId === item.id }"
          @click="handleSelect(item.id)"
        >
          <div class="card-content">
            <strong>{{ item.name }}</strong>
            <p>{{ item.description || '暂无描述' }}</p>
          </div>

          <div class="card-actions" @click.stop>
            <el-button
              link
              type="primary"
              @click="openEditDialog(item)"
            >
              编辑
            </el-button>

            <el-button
              link
              type="danger"
              @click="handleDeleteKnowledgeBase(item)"
            >
              删除
            </el-button>
          </div>
        </article>
      </div>
    </section>

    <section class="document-panel">
      <div v-if="store.selectedKnowledgeBase">
        <div class="panel-header">
          <div>
            <h2>{{ store.selectedKnowledgeBase.name }}</h2>
            <p>支持 PDF、DOCX、TXT 和 Markdown，最大 10MB</p>
          </div>

          <el-upload
            :show-file-list="false"
            :auto-upload="false"
            accept=".pdf,.docx,.txt,.md"
            :on-change="handleFileChange"
          >
            <el-button
              type="primary"
              :loading="store.documentLoading"
            >
              上传文档
            </el-button>
          </el-upload>
        </div>

        <el-table
          v-loading="store.documentLoading"
          :data="store.documents"
          empty-text="该知识库还没有文档"
        >
          <el-table-column
            prop="filename"
            label="文件名"
            min-width="220"
          />

          <el-table-column
            prop="file_type"
            label="类型"
            width="100"
          />

          <el-table-column label="状态" width="120">
            <template #default="{ row }">
              <el-tag :type="statusType(row.status)">
                {{ statusText(row.status) }}
              </el-tag>
            </template>
          </el-table-column>

          <el-table-column label="上传时间" width="180">
            <template #default="{ row }">
              {{ formatDate(row.created_at) }}
            </template>
          </el-table-column>

          <el-table-column label="操作" width="100">
            <template #default="{ row }">
              <el-button
                link
                type="danger"
                @click="handleDeleteDocument(row)"
              >
                删除
              </el-button>
            </template>
          </el-table-column>
        </el-table>
      </div>

      <el-empty
        v-else
        description="请先选择一个知识库"
      />
    </section>

    <el-dialog
      v-model="dialogVisible"
      :title="editingId === null ? '新建知识库' : '编辑知识库'"
      width="480px"
      destroy-on-close
    >
      <el-form
        ref="formRef"
        :model="form"
        :rules="formRules"
        label-position="top"
      >
        <el-form-item label="名称" prop="name">
          <el-input
            v-model="form.name"
            maxlength="100"
            show-word-limit
            placeholder="例如：Vue3 技术文档"
          />
        </el-form-item>

        <el-form-item label="描述" prop="description">
          <el-input
            v-model="form.description"
            type="textarea"
            :rows="4"
            maxlength="500"
            show-word-limit
            placeholder="简要说明知识库的内容"
          />
        </el-form-item>
      </el-form>

      <template #footer>
        <el-button @click="dialogVisible = false">
          取消
        </el-button>

        <el-button
          type="primary"
          :loading="submitting"
          @click="handleSubmit"
        >
          保存
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import axios from 'axios'
import {
  nextTick,
  onMounted,
  reactive,
  ref
} from 'vue'
import {
  ElMessage,
  ElMessageBox
} from 'element-plus'
import type {
  FormInstance,
  FormRules,
  UploadFile
} from 'element-plus'

import { useKnowledgeBaseStore } from '../../stores/KnowledgeBases'
import type {
  Document as KnowledgeDocument,
  KnowledgeBase
} from '../../type/types'

type TagType = 'success' | 'warning' | 'danger' | 'info'

const store = useKnowledgeBaseStore()

const formRef = ref<FormInstance>()
const dialogVisible = ref(false)
const editingId = ref<number | null>(null)
const submitting = ref(false)

const form = reactive({
  name: '',
  description: ''
})

const formRules: FormRules = {
  name: [
    {
      required: true,
      message: '请输入知识库名称',
      trigger: 'blur'
    },
    {
      validator: (_rule, value, callback) => {
        if (!String(value ?? '').trim()) {
          callback(new Error('知识库名称不能为空'))
          return
        }

        callback()
      },
      trigger: 'blur'
    }
  ],
  description: [
    {
      max: 500,
      message: '描述不能超过 500 个字符',
      trigger: 'blur'
    }
  ]
}

function getErrorMessage(
  error: unknown,
  fallback: string
): string {
  if (axios.isAxiosError<{ detail?: string }>(error)) {
    const detail = error.response?.data?.detail

    if (typeof detail === 'string') {
      return detail
    }
  }

  if (error instanceof Error) {
    return error.message
  }

  return fallback
}

async function loadPageData() {
  try {
    await store.fetchKnowledgeBases()

    const selectedExists =
      store.selectedId !== null &&
      store.knowledgeBases.some(
        item => item.id === store.selectedId
      )

    const targetId = selectedExists
      ? store.selectedId
      : store.knowledgeBases[0]?.id ?? null

    if (targetId !== null) {
      await store.selectKnowledgeBase(targetId)
    }
  } catch (error) {
    ElMessage.error(
      getErrorMessage(error, '知识库加载失败')
    )
  }
}

async function handleSelect(id: number) {
  try {
    await store.selectKnowledgeBase(id)
  } catch (error) {
    ElMessage.error(
      getErrorMessage(error, '文档列表加载失败')
    )
  }
}

function resetForm() {
  form.name = ''
  form.description = ''
}

function clearFormValidation() {
  nextTick(() => {
    formRef.value?.clearValidate()
  })
}

function openCreateDialog() {
  editingId.value = null
  resetForm()
  dialogVisible.value = true
  clearFormValidation()
}

function openEditDialog(item: KnowledgeBase) {
  editingId.value = item.id
  form.name = item.name
  form.description = item.description
  dialogVisible.value = true
  clearFormValidation()
}

async function handleSubmit() {
  if (!formRef.value) return

  const valid = await formRef.value
    .validate()
    .catch(() => false)

  if (!valid) return

  submitting.value = true

  try {
    const data = {
      name: form.name.trim(),
      description: form.description.trim()
    }

    if (editingId.value === null) {
      const created =
        await store.createKnowledgeBase(data)

      await store.selectKnowledgeBase(created.id)
      ElMessage.success('知识库创建成功')
    } else {
      await store.updateKnowledgeBase(
        editingId.value,
        data
      )
      ElMessage.success('知识库更新成功')
    }

    dialogVisible.value = false
  } catch (error) {
    ElMessage.error(
      getErrorMessage(error, '保存知识库失败')
    )
  } finally {
    submitting.value = false
  }
}

async function handleDeleteKnowledgeBase(
  item: KnowledgeBase
) {
  try {
    await ElMessageBox.confirm(
      `确定删除知识库“${item.name}”吗？此操作无法撤销。`,
      '删除知识库',
      {
        type: 'warning',
        confirmButtonText: '删除',
        cancelButtonText: '取消'
      }
    )
  } catch {
    return
  }

  try {
    await store.deleteKnowledgeBase(item.id)

    if (
      store.selectedId === null &&
      store.knowledgeBases.length > 0
    ) {
      await store.selectKnowledgeBase(
        store.knowledgeBases[0].id
      )
    }

    ElMessage.success('知识库已删除')
  } catch (error) {
    ElMessage.error(
      getErrorMessage(error, '删除知识库失败')
    )
  }
}

async function handleFileChange(
  uploadFile: UploadFile
) {
  const file = uploadFile.raw

  if (!file) return

  const extension =
    file.name.split('.').pop()?.toLowerCase() ?? ''

  const allowedExtensions = [
    'pdf',
    'docx',
    'txt',
    'md'
  ]

  if (!allowedExtensions.includes(extension)) {
    ElMessage.warning(
      '仅支持 PDF、DOCX、TXT 和 Markdown 文件'
    )
    return
  }

  const maxFileSize = 10 * 1024 * 1024

  if (file.size > maxFileSize) {
    ElMessage.warning('文件大小不能超过 10MB')
    return
  }

  try {
    await store.uploadDocument(file)
    ElMessage.success('文档上传并向量化成功')
  } catch (error) {
    ElMessage.error(
      getErrorMessage(error, '文档上传失败')
    )
  }
}

async function handleDeleteDocument(
  document: KnowledgeDocument
) {
  try {
    await ElMessageBox.confirm(
      `确定删除文档“${document.filename}”吗？`,
      '删除文档',
      {
        type: 'warning',
        confirmButtonText: '删除',
        cancelButtonText: '取消'
      }
    )
  } catch {
    return
  }

  try {
    await store.deleteDocument(document.id)
    ElMessage.success('文档已删除')
  } catch (error) {
    ElMessage.error(
      getErrorMessage(error, '删除文档失败')
    )
  }
}

function statusText(
  status: KnowledgeDocument['status']
): string {
  const texts = {
    processing: '处理中',
    vectorized: '已向量化',
    failed: '处理失败'
  }

  return texts[status]
}

function statusType(
  status: KnowledgeDocument['status']
): TagType {
  const types: Record<
    KnowledgeDocument['status'],
    TagType
  > = {
    processing: 'warning',
    vectorized: 'success',
    failed: 'danger'
  }

  return types[status]
}

function formatDate(value: string): string {
  const date = new Date(value)

  if (Number.isNaN(date.getTime())) {
    return '-'
  }

  return new Intl.DateTimeFormat('zh-CN', {
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit',
    hour12: false
  }).format(date)
}

onMounted(loadPageData)
</script>

<style scoped>
.knowledge-page {
  display: grid;
  grid-template-columns: minmax(280px, 360px) minmax(0, 1fr);
  gap: 20px;
  align-items: start;
}

.knowledge-panel,
.document-panel {
  min-height: calc(100vh - 100px);
  padding: 24px;
  background: #ffffff;
  border: 1px solid #e5e7eb;
  border-radius: 12px;
  box-shadow: 0 2px 10px rgb(0 0 0 / 4%);
}

.document-panel {
  min-width: 0;
  overflow: hidden;
}

.panel-header {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 16px;
  margin-bottom: 22px;
}

.panel-header h2 {
  margin: 0 0 6px;
  color: #303133;
  font-size: 20px;
}

.panel-header p {
  margin: 0;
  color: #909399;
  font-size: 14px;
  line-height: 1.6;
}

.knowledge-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.knowledge-card {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  padding: 16px;
  border: 1px solid #e4e7ed;
  border-radius: 8px;
  cursor: pointer;
  transition:
    border-color 0.2s,
    background-color 0.2s,
    box-shadow 0.2s;
}

.knowledge-card:hover {
  border-color: #a0cfff;
  box-shadow: 0 4px 12px rgb(64 158 255 / 10%);
}

.knowledge-card.active {
  color: #409eff;
  background: #ecf5ff;
  border-color: #409eff;
}

.card-content {
  flex: 1;
  min-width: 0;
}

.card-content strong {
  display: block;
  margin-bottom: 6px;
  overflow: hidden;
  font-size: 16px;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.card-content p {
  display: -webkit-box;
  margin: 0;
  overflow: hidden;
  color: #909399;
  font-size: 13px;
  line-height: 1.5;
  -webkit-box-orient: vertical;
  -webkit-line-clamp: 2;
  line-clamp: 2;
}

.card-actions {
  display: flex;
  flex-shrink: 0;
}

.document-panel :deep(.el-table) {
  width: 100%;
}

.document-panel :deep(.el-empty) {
  min-height: 300px;
}

:deep(.el-dialog) {
  max-width: calc(100vw - 32px);
  border-radius: 10px;
}

@media (max-width: 1000px) {
  .knowledge-page {
    grid-template-columns: 1fr;
  }

  .knowledge-panel,
  .document-panel {
    min-height: auto;
  }
}

@media (max-width: 640px) {
  .knowledge-panel,
  .document-panel {
    padding: 16px;
  }

  .panel-header {
    flex-direction: column;
    align-items: stretch;
  }

  .panel-header > .el-button,
  .panel-header :deep(.el-upload),
  .panel-header :deep(.el-upload .el-button) {
    width: 100%;
  }

  .knowledge-card {
    align-items: flex-start;
    flex-direction: column;
  }

  .card-actions {
    align-self: flex-end;
  }
}
</style>