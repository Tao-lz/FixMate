<template>
  <div class="knowledge-page">
    <section class="knowledge-panel">
      <div class="panel-header">
        <div>
          <h2>设备资料库</h2>
          <p>按设备型号、固件版本和手册版本管理售后资料</p>
        </div>

        <el-button type="primary" @click="openCreateDialog">
          新建资料库
        </el-button>
      </div>

      <el-skeleton
        v-if="store.loading"
        :rows="5"
        animated
      />

      <el-empty
        v-else-if="store.knowledgeBases.length === 0"
        description="还没有设备资料库"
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
            <div class="card-meta">
              <el-tag size="small" effect="plain">
                {{ item.equipment_name }}
              </el-tag>
              <el-tag size="small" effect="plain">
                {{ item.equipment_model }}
              </el-tag>
              <el-tag size="small" effect="plain">
                固件 {{ item.firmware_version }}
              </el-tag>
              <el-tag
                size="small"
                :type="lifecycleType(item.lifecycle_status)"
              >
                {{ lifecycleText(item.lifecycle_status) }}
              </el-tag>
            </div>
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
            <p>
              {{ store.selectedKnowledgeBase.equipment_name }}
              · {{ store.selectedKnowledgeBase.equipment_model }}
              · 固件 {{ store.selectedKnowledgeBase.firmware_version }}
              · 手册 {{ store.selectedKnowledgeBase.manual_revision }}
            </p>
            <p>支持 PDF、DOCX、TXT 和 Markdown，最大 10MB</p>
          </div>

          <el-button
            type="primary"
            @click="openUploadDialog"
          >
            上传资料
          </el-button>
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

          <el-table-column label="资料类型" width="130">
            <template #default="{ row }">
              {{ categoryText(row.doc_category) }}
            </template>
          </el-table-column>

          <el-table-column
            prop="version_label"
            label="资料版本"
            width="110"
          />

          <el-table-column label="生效日期" width="120">
            <template #default="{ row }">
              {{ row.effective_date || '-' }}
            </template>
          </el-table-column>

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

        <section
          v-loading="store.feedbackLoading"
          class="feedback-issues"
        >
          <header class="feedback-header">
            <div>
              <h3>待改进回答</h3>
              <p>来自售后工程师的负面反馈，可用于补充手册和构造评测集</p>
            </div>
            <el-tag type="warning" effect="plain">
              {{ store.feedbackIssues.length }} 条
            </el-tag>
          </header>

          <el-empty
            v-if="store.feedbackIssues.length === 0"
            description="暂无待改进回答"
            :image-size="72"
          />

          <div v-else class="feedback-list">
            <article
              v-for="issue in store.feedbackIssues"
              :key="issue.feedback_id"
              class="feedback-card"
            >
              <div class="feedback-card-head">
                <el-tag
                  v-if="issue.reason"
                  size="small"
                  type="warning"
                >
                  {{ feedbackReasonText(issue.reason) }}
                </el-tag>
                <span>{{ formatDate(issue.created_at) }}</span>
              </div>

              <p class="feedback-question">
                <strong>问题：</strong>{{ issue.question || '-' }}
              </p>
              <p class="feedback-answer">
                <strong>回答：</strong>{{ issue.answer }}
              </p>
              <p v-if="issue.comment" class="feedback-comment">
                备注：{{ issue.comment }}
              </p>
            </article>
          </div>
        </section>
      </div>

      <el-empty
        v-else
        description="请先选择一个知识库"
      />
    </section>

    <el-dialog
      v-model="dialogVisible"
      :title="editingId === null ? '新建设备资料库' : '编辑设备资料库'"
      width="640px"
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
            placeholder="例如：X200-A 售后资料库"
          />
        </el-form-item>

        <el-row :gutter="16">
          <el-col :xs="24" :sm="12">
            <el-form-item label="设备名称" prop="equipment_name">
              <el-input
                v-model="form.equipment_name"
                maxlength="100"
                placeholder="例如：高压清洗机"
              />
            </el-form-item>
          </el-col>

          <el-col :xs="24" :sm="12">
            <el-form-item label="设备型号" prop="equipment_model">
              <el-input
                v-model="form.equipment_model"
                maxlength="100"
                placeholder="例如：X200-A"
              />
            </el-form-item>
          </el-col>
        </el-row>

        <el-row :gutter="16">
          <el-col :xs="24" :sm="12">
            <el-form-item label="适用固件版本">
              <el-input
                v-model="form.firmware_version"
                maxlength="50"
                placeholder="例如：v2.3"
              />
            </el-form-item>
          </el-col>

          <el-col :xs="24" :sm="12">
            <el-form-item label="手册版本">
              <el-input
                v-model="form.manual_revision"
                maxlength="50"
                placeholder="例如：Rev.C"
              />
            </el-form-item>
          </el-col>
        </el-row>

        <el-form-item label="资料库状态">
          <el-select
            v-model="form.lifecycle_status"
            style="width: 100%"
          >
            <el-option
              v-for="option in lifecycleOptions"
              :key="option.value"
              :label="option.label"
              :value="option.value"
            />
          </el-select>
        </el-form-item>

        <el-form-item label="描述" prop="description">
          <el-input
            v-model="form.description"
            type="textarea"
            :rows="4"
            maxlength="500"
            show-word-limit
            placeholder="说明适用设备范围、禁用场景和资料边界"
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

    <el-dialog
      v-model="uploadDialogVisible"
      title="上传售后资料"
      width="560px"
      destroy-on-close
    >
      <el-form
        :model="uploadForm"
        label-position="top"
      >
        <el-form-item label="资料文件" required>
          <el-upload
            ref="uploadRef"
            class="document-uploader"
            drag
            :auto-upload="false"
            :limit="1"
            accept=".pdf,.docx,.txt,.md"
            :on-change="handleFileSelection"
            :on-remove="handleFileRemove"
          >
            <div class="upload-copy">
              将手册、故障码表或维修 SOP 拖到此处
            </div>
            <template #tip>
              <div class="upload-tip">
                支持 PDF、DOCX、TXT、Markdown，最大 10MB
              </div>
            </template>
          </el-upload>
        </el-form-item>

        <el-form-item label="资料类型">
          <el-select
            v-model="uploadForm.doc_category"
            style="width: 100%"
          >
            <el-option
              v-for="option in categoryOptions"
              :key="option.value"
              :label="option.label"
              :value="option.value"
            />
          </el-select>
        </el-form-item>

        <el-row :gutter="16">
          <el-col :xs="24" :sm="12">
            <el-form-item label="资料版本">
              <el-input
                v-model="uploadForm.version_label"
                maxlength="50"
                placeholder="例如：Rev.C"
              />
            </el-form-item>
          </el-col>

          <el-col :xs="24" :sm="12">
            <el-form-item label="生效日期">
              <el-date-picker
                v-model="uploadForm.effective_date"
                type="date"
                value-format="YYYY-MM-DD"
                placeholder="选择日期"
                style="width: 100%"
              />
            </el-form-item>
          </el-col>
        </el-row>

        <el-form-item label="当前有效资料">
          <el-switch v-model="uploadForm.is_active" />
        </el-form-item>
      </el-form>

      <template #footer>
        <el-button @click="uploadDialogVisible = false">
          取消
        </el-button>

        <el-button
          type="primary"
          :loading="uploadSubmitting"
          @click="handleUploadSubmit"
        >
          上传并解析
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
  UploadFile,
  UploadInstance
} from 'element-plus'

import { useKnowledgeBaseStore } from '../../stores/KnowledgeBases'
import type {
  Document as KnowledgeDocument,
  DocumentCategory,
  DocumentUploadMetadata,
  FeedbackReason,
  KnowledgeBase,
  LifecycleStatus
} from '../../type/types'

type TagType = 'success' | 'warning' | 'danger' | 'info'

const store = useKnowledgeBaseStore()

const lifecycleOptions: Array<{
  label: string
  value: LifecycleStatus
}> = [
  { label: '草稿', value: 'draft' },
  { label: '启用', value: 'active' },
  { label: '已归档', value: 'archived' }
]

const categoryOptions: Array<{
  label: string
  value: DocumentCategory
}> = [
  { label: '操作手册', value: 'operation_manual' },
  { label: '故障排查指南', value: 'troubleshooting' },
  { label: '故障码表', value: 'fault_code' },
  { label: '维修 SOP', value: 'maintenance_sop' },
  { label: '备件目录', value: 'parts_catalog' },
  { label: '安全须知', value: 'safety_notice' },
  { label: '服务公告', value: 'service_bulletin' },
  { label: '其他资料', value: 'other' }
]

const categoryLabels = Object.fromEntries(
  categoryOptions.map(option => [
    option.value,
    option.label
  ])
) as Record<DocumentCategory, string>

const formRef = ref<FormInstance>()
const dialogVisible = ref(false)
const editingId = ref<number | null>(null)
const submitting = ref(false)

const uploadRef = ref<UploadInstance>()
const uploadDialogVisible = ref(false)
const uploadSubmitting = ref(false)
const selectedUploadFile = ref<File | null>(null)

const form = reactive({
  name: '',
  description: '',
  equipment_name: '',
  equipment_model: '',
  firmware_version: '',
  manual_revision: '',
  lifecycle_status: 'active' as LifecycleStatus
})

const uploadForm = reactive<DocumentUploadMetadata>({
  doc_category: 'troubleshooting',
  version_label: '',
  effective_date: null,
  is_active: true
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
  equipment_name: [
    {
      required: true,
      message: '请输入设备名称',
      trigger: 'blur'
    }
  ],
  equipment_model: [
    {
      required: true,
      message: '请输入设备型号',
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
  form.equipment_name = ''
  form.equipment_model = ''
  form.firmware_version = ''
  form.manual_revision = ''
  form.lifecycle_status = 'active'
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
  form.equipment_name = item.equipment_name
  form.equipment_model = item.equipment_model
  form.firmware_version = item.firmware_version
  form.manual_revision = item.manual_revision
  form.lifecycle_status = item.lifecycle_status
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
      description: form.description.trim(),
      equipment_name: form.equipment_name.trim(),
      equipment_model: form.equipment_model.trim(),
      firmware_version:
        form.firmware_version.trim() || '未标注',
      manual_revision:
        form.manual_revision.trim() || '未标注',
      lifecycle_status: form.lifecycle_status
    }

    if (editingId.value === null) {
      const created =
        await store.createKnowledgeBase(data)

      await store.selectKnowledgeBase(created.id)
      ElMessage.success('设备资料库创建成功')
    } else {
      await store.updateKnowledgeBase(
        editingId.value,
        data
      )
      ElMessage.success('设备资料库更新成功')
    }

    dialogVisible.value = false
  } catch (error) {
    ElMessage.error(
      getErrorMessage(error, '保存设备资料库失败')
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

function resetUploadForm() {
  uploadForm.doc_category = 'troubleshooting'
  uploadForm.version_label = ''
  uploadForm.effective_date = null
  uploadForm.is_active = true
  selectedUploadFile.value = null
  uploadRef.value?.clearFiles()
}

function openUploadDialog() {
  if (!store.selectedKnowledgeBase) {
    ElMessage.warning('请先选择设备资料库')
    return
  }

  resetUploadForm()
  uploadDialogVisible.value = true
}

function validateFile(file: File): boolean {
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
    return false
  }

  const maxFileSize = 10 * 1024 * 1024

  if (file.size > maxFileSize) {
    ElMessage.warning('文件大小不能超过 10MB')
    return false
  }

  return true
}

function handleFileSelection(uploadFile: UploadFile) {
  const file = uploadFile.raw

  if (!file) {
    selectedUploadFile.value = null
    return
  }

  if (!validateFile(file)) {
    selectedUploadFile.value = null
    uploadRef.value?.clearFiles()
    return
  }

  selectedUploadFile.value = file
}

function handleFileRemove() {
  selectedUploadFile.value = null
}

async function handleUploadSubmit() {
  if (!selectedUploadFile.value) {
    ElMessage.warning('请选择要上传的资料文件')
    return
  }

  uploadSubmitting.value = true

  try {
    await store.uploadDocument(
      selectedUploadFile.value,
      {
        doc_category: uploadForm.doc_category,
        version_label: uploadForm.version_label.trim(),
        effective_date: uploadForm.effective_date,
        is_active: uploadForm.is_active
      }
    )

    uploadDialogVisible.value = false
    resetUploadForm()
    ElMessage.success('资料上传并向量化成功')
  } catch (error) {
    ElMessage.error(
      getErrorMessage(error, '资料上传失败')
    )
  } finally {
    uploadSubmitting.value = false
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

function categoryText(
  category: DocumentCategory
): string {
  return categoryLabels[category] ?? '其他资料'
}

function feedbackReasonText(
  reason: FeedbackReason | null
): string {
  const labels: Record<FeedbackReason, string> = {
    incorrect: '内容错误',
    wrong_citation: '引用错误',
    missing_info: '信息不完整',
    unsafe: '存在安全风险',
    unclear: '难以理解',
    other: '其他问题'
  }

  return reason ? labels[reason] : '待改进'
}

function lifecycleText(
  status: LifecycleStatus
): string {
  const labels: Record<LifecycleStatus, string> = {
    draft: '草稿',
    active: '启用',
    archived: '已归档'
  }

  return labels[status]
}

function lifecycleType(
  status: LifecycleStatus
): TagType {
  const types: Record<LifecycleStatus, TagType> = {
    draft: 'info',
    active: 'success',
    archived: 'warning'
  }

  return types[status]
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
  min-height: calc(100svh - 108px);
  padding: 22px;
  background: var(--fm-surface);
  border: 1px solid var(--fm-line);
  border-radius: 10px;
  box-shadow: var(--fm-shadow-sm);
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
  color: var(--fm-ink);
  font-size: 20px;
}

.panel-header p {
  margin: 0;
  color: var(--fm-muted);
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
  border: 1px solid var(--fm-line);
  border-radius: 7px;
  background: var(--fm-surface);
  cursor: pointer;
  transition:
    border-color 0.2s,
    background-color 0.2s,
    box-shadow 0.2s;
}

.knowledge-card:hover {
  border-color: var(--fm-line-strong);
  box-shadow: var(--fm-shadow-sm);
}

.knowledge-card.active {
  color: var(--fm-ink);
  background: #ecefe8;
  border-color: #b9cbbf;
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

.card-meta {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
  margin-bottom: 8px;
}

.card-content p {
  display: -webkit-box;
  margin: 0;
  overflow: hidden;
  color: var(--fm-muted);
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

.feedback-issues {
  padding-top: 24px;
  margin-top: 24px;
  border-top: 1px solid var(--fm-line);
}

.feedback-header {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 16px;
  margin-bottom: 14px;
}

.feedback-header h3 {
  margin: 0 0 4px;
  color: var(--fm-ink);
  font-size: 16px;
}

.feedback-header p {
  margin: 0;
  color: var(--fm-muted);
  font-size: 13px;
  line-height: 1.5;
}

.feedback-list {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.feedback-card {
  padding: 14px 16px;
  background: var(--fm-amber-soft);
  border: 1px solid #ecd3ab;
  border-radius: 7px;
}

.feedback-card-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  margin-bottom: 8px;
  color: var(--fm-muted);
  font-size: 12px;
}

.feedback-card p {
  margin: 6px 0 0;
  color: var(--fm-ink-soft);
  font-size: 13px;
  line-height: 1.6;
}

.feedback-card .feedback-answer {
  display: -webkit-box;
  overflow: hidden;
  -webkit-box-orient: vertical;
  -webkit-line-clamp: 3;
  line-clamp: 3;
}

.feedback-card .feedback-comment {
  color: #734c19;
}

.document-uploader {
  width: 100%;
}

.document-uploader :deep(.el-upload) {
  width: 100%;
}

.document-uploader :deep(.el-upload-dragger) {
  width: 100%;
  padding: 26px 16px;
}

.upload-copy {
  color: var(--fm-ink);
  font-size: 14px;
}

.upload-tip {
  margin-top: 8px;
  color: var(--fm-muted);
  font-size: 12px;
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
