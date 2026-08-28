<template>
  <div class="chat-page">
    <aside class="conversation-panel">
      <div class="panel-header">
        <h2>对话列表</h2>

        <el-button
          type="primary"
          @click="openCreateDialog"
        >
          新建对话
        </el-button>
      </div>

      <div
        v-loading="chatStore.conversationLoading"
        class="conversation-list"
      >
        <el-empty
          v-if="chatStore.conversations.length === 0"
          description="暂无对话"
        />

        <div
          v-for="item in chatStore.conversations"
          :key="item.id"
          class="conversation-item"
          :class="{ active: chatStore.selectedId === item.id }"
          @click="handleSelectConversation(item.id)"
        >
          <span class="conversation-title">
  {{ item.title }}
</span>

<div class="conversation-actions">
  <el-button
    link
    type="primary"
    :disabled="chatStore.sending"
    @click.stop="handleOpenEdit(item.id, item.title)"
  >
    编辑
  </el-button>

  <el-button
    link
    type="danger"
    :disabled="chatStore.sending"
    @click.stop="handleDeleteConversation(item.id)"
  >
    删除
  </el-button>
</div>
        </div>
      </div>
    </aside>

    <section class="message-panel">
      <header class="message-header">
        <h2>
          {{ chatStore.selectedConversation?.title || '智能问答' }}
        </h2>
      </header>

      <div
        ref="messageContainer"
        v-loading="chatStore.messageLoading"
        class="message-list"
      >
        <el-empty
          v-if="chatStore.selectedId === null"
          description="请选择或创建一个对话"
        />

        <el-empty
          v-else-if="chatStore.messages.length === 0"
          description="发送一条消息开始问答"
        />

        <div
          v-for="message in chatStore.messages"
          :key="message.id"
          class="message-row"
          :class="message.role"
        >
          <div class="message-bubble">
            <div class="message-content">
              {{ message.content || '正在思考...' }}
            </div>

            <div
              v-if="message.sources.length > 0"
              class="message-sources"
            >
              <strong>参考来源</strong>
              <div
                v-for="(source, index) in message.sources"
                :key="`${message.id}-${index}`"
              >
                {{ source.source }}
              </div>
            </div>
          </div>
        </div>
      </div>

      <footer class="message-input">
        <el-input
          v-model="messageText"
          type="textarea"
          :rows="3"
          maxlength="4000"
          show-word-limit
          placeholder="请输入问题，Enter 发送，Shift + Enter 换行"
          :disabled="chatStore.selectedId === null"
          @keydown.enter.exact.prevent="handleSend"
        />

        <el-button
          type="primary"
          :loading="chatStore.sending"
          :disabled="chatStore.selectedId === null"
          @click="handleSend"
        >
          发送
        </el-button>
      </footer>
    </section>

    <el-dialog
      v-model="createDialogVisible"
      title="新建对话"
      width="480px"
    >
      <el-form label-width="80px">
        <el-form-item label="知识库">
          <el-select
            v-model="conversationForm.knowledgeBaseId"
            placeholder="请选择知识库"
          >
            <el-option
              v-for="item in knowledgeBaseStore.knowledgeBases"
              :key="item.id"
              :label="item.name"
              :value="item.id"
            />
          </el-select>
        </el-form-item>

        <el-form-item label="标题">
          <el-input
            v-model="conversationForm.title"
            maxlength="100"
          />
        </el-form-item>
      </el-form>

      <template #footer>
        <el-button @click="createDialogVisible = false">
          取消
        </el-button>
        <el-button type="primary" @click="handleCreateConversation">
          创建
        </el-button>
      </template>
    </el-dialog>
    <el-dialog
  v-model="editDialogVisible"
  title="修改对话标题"
  width="480px"
>
  <el-form label-width="80px">
    <el-form-item label="标题">
      <el-input
        v-model="editingTitle"
        maxlength="100"
        show-word-limit
        @keyup.enter="handleUpdateConversation"
      />
    </el-form-item>
  </el-form>

  <template #footer>
    <el-button @click="editDialogVisible = false">
      取消
    </el-button>

    <el-button
      type="primary"
      @click="handleUpdateConversation"
    >
      保存
    </el-button>
  </template>
</el-dialog>
  </div>
</template>
<script setup lang="ts">
import { nextTick, onMounted, reactive, ref, watch } from 'vue'
import {
  ElMessage,
  ElMessageBox
} from 'element-plus'

import { useChatStore } from '../../stores/chat'
import { useKnowledgeBaseStore } from '../../stores/KnowledgeBases'

const chatStore = useChatStore()
const knowledgeBaseStore = useKnowledgeBaseStore()

const messageText = ref('')
const createDialogVisible = ref(false)
const editDialogVisible = ref(false)
const editingId = ref<number | null>(null)
const editingTitle = ref('')
const messageContainer = ref<HTMLElement | null>(null)

const conversationForm = reactive<{
  knowledgeBaseId: number | null
  title: string
}>({
  knowledgeBaseId: null,
  title: '新对话'
})

function showError(error: unknown, fallback: string) {
  ElMessage.error(
    error instanceof Error ? error.message : fallback
  )
}

async function scrollToBottom() {
  await nextTick()

  if (messageContainer.value) {
    messageContainer.value.scrollTop =
      messageContainer.value.scrollHeight
  }
}

async function loadPageData() {
  try {
    await Promise.all([
      chatStore.fetchConversations(),
      knowledgeBaseStore.fetchKnowledgeBases()
    ])

    const selectedExists = chatStore.conversations.some(
      item => item.id === chatStore.selectedId
    )

    const initialId = selectedExists
      ? chatStore.selectedId
      : chatStore.conversations[0]?.id

    if (initialId !== null && initialId !== undefined) {
      await chatStore.selectConversation(initialId)
      await scrollToBottom()
    }
  } catch (error) {
    showError(error, '页面数据加载失败')
  }
}

function openCreateDialog() {
  const firstKnowledgeBase =
    knowledgeBaseStore.knowledgeBases[0]

  if (!firstKnowledgeBase) {
    ElMessage.warning('请先创建知识库')
    return
  }

  conversationForm.knowledgeBaseId = firstKnowledgeBase.id
  conversationForm.title = '新对话'
  createDialogVisible.value = true
}

async function handleSelectConversation(id: number) {
  if (chatStore.sending || chatStore.selectedId === id) return

  try {
    await chatStore.selectConversation(id)
    await scrollToBottom()
  } catch (error) {
    showError(error, '消息加载失败')
  }
}

async function handleCreateConversation() {
  if (conversationForm.knowledgeBaseId === null) {
    ElMessage.warning('请选择知识库')
    return
  }

  try {
    await chatStore.createConversation({
      knowledge_base_id: conversationForm.knowledgeBaseId,
      title: conversationForm.title.trim() || '新对话'
    })

    createDialogVisible.value = false
    ElMessage.success('对话创建成功')
    await scrollToBottom()
  } catch (error) {
    showError(error, '对话创建失败')
  }
}

function handleOpenEdit(id: number, title: string) {
  editingId.value = id
  editingTitle.value = title
  editDialogVisible.value = true
}

async function handleUpdateConversation() {
  if (editingId.value === null) return

  const title = editingTitle.value.trim()

  if (!title) {
    ElMessage.warning('对话标题不能为空')
    return
  }

  try {
    await chatStore.updateConversation(
      editingId.value,
      { title }
    )

    editDialogVisible.value = false
    ElMessage.success('对话标题已更新')
  } catch (error) {
    showError(error, '对话更新失败')
  }
}

async function handleDeleteConversation(id: number) {
  if (chatStore.sending) {
    ElMessage.warning('回答生成期间不能删除对话')
    return
  }

  const confirmed = await ElMessageBox.confirm(
    '删除后，该对话的全部消息也会被删除，是否继续？',
    '删除对话',
    {
      type: 'warning',
      confirmButtonText: '删除',
      cancelButtonText: '取消'
    }
  )
    .then(() => true)
    .catch(() => false)

  if (!confirmed) return

  const wasSelected = chatStore.selectedId === id

  try {
    await chatStore.deleteConversation(id)

    if (wasSelected && chatStore.conversations.length > 0) {
      await chatStore.selectConversation(
        chatStore.conversations[0].id
      )
    }

    ElMessage.success('对话已删除')
  } catch (error) {
    showError(error, '对话删除失败')
  }
}

async function handleSend() {
  const content = messageText.value.trim()

  if (!content || chatStore.sending) return

  messageText.value = ''

  try {
    await chatStore.sendStreamMessage(content)
  } catch (error) {
    messageText.value = content
    showError(error, '消息发送失败')
  }
}

watch(
  () => [
    chatStore.messages.length,
    chatStore.messages.at(-1)?.content
  ],
  () => void scrollToBottom()
)

onMounted(loadPageData)
</script>
<style scoped>
.chat-page {
  display: grid;
  grid-template-columns: minmax(240px, 300px) minmax(0, 1fr);
  gap: 16px;
  height: calc(100vh - 100px);
  min-height: 560px;
}

.conversation-panel,
.message-panel {
  min-width: 0;
  background: #fff;
  border: 1px solid #e5e7eb;
  border-radius: 16px;
  overflow: hidden;
  box-shadow: 0 8px 30px rgb(0 0 0 / 6%);
}

.conversation-panel,
.message-panel {
  display: flex;
  flex-direction: column;
}

.panel-header,
.message-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  flex-shrink: 0;
  min-height: 64px;
  padding: 0 18px;
  border-bottom: 1px solid #e5e7eb;
}

.panel-header h2,
.message-header h2 {
  margin: 0;
  overflow: hidden;
  font-size: 17px;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.conversation-list {
  flex: 1;
  min-height: 0;
  padding: 12px;
  overflow-y: auto;
}

.conversation-item {
  padding: 14px;
  margin-bottom: 8px;
  overflow: hidden;
  color: #303133;
  text-overflow: ellipsis;
  white-space: nowrap;
  cursor: pointer;
  border-radius: 8px;
  transition: background-color 0.2s;
}

.conversation-item {
  display: flex;
  align-items: center;
  gap: 8px;
}

.conversation-title {
  flex: 1;
  min-width: 0;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.conversation-actions {
  display: flex;
  flex-shrink: 0;
  opacity: 0;
  transition: opacity 0.2s;
}

.conversation-item:hover .conversation-actions,
.conversation-item.active .conversation-actions {
  opacity: 1;
}

.conversation-actions :deep(.el-button + .el-button) {
  margin-left: 4px;
}

.conversation-item:hover {
  background: #f5f7fa;
}

.conversation-item.active {
  color: #1f2937;
  background: #f3f4f6;
}

.message-list {
  flex: 1;
  min-height: 0;
  padding: 24px;
  overflow-y: auto;
  background: #f8fafc;
}

.message-row {
  display: flex;
  margin-bottom: 20px;
}

.message-row.user {
  justify-content: flex-end;
}

.message-row.assistant {
  justify-content: flex-start;
}

.message-bubble {
  max-width: min(75%, 760px);
  padding: 12px 16px;
  line-height: 1.7;
  border-radius: 12px;
}

.message-row.user .message-bubble {
  color: #fff;
  background: #1f2937;
  border-bottom-right-radius: 4px;
}

.message-row.assistant .message-bubble {
  color: #303133;
  background: #fff;
  border: 1px solid #e5e7eb;
  border-bottom-left-radius: 4px;
}

.message-content {
  overflow-wrap: anywhere;
  white-space: pre-wrap;
}

.message-sources {
  padding-top: 10px;
  margin-top: 12px;
  font-size: 13px;
  color: #606266;
  border-top: 1px solid #dcdfe6;
}

.message-input {
  display: flex;
  align-items: flex-end;
  flex-shrink: 0;
  gap: 12px;
  padding: 16px;
  border-top: 1px solid #e5e7eb;
}

.message-input :deep(.el-textarea) {
  flex: 1;
}

:deep(.el-dialog .el-select) {
  width: 100%;
}

@media (max-width: 900px) {
  .chat-page {
    grid-template-columns: 1fr;
    height: auto;
    min-height: 0;
  }

  .conversation-panel {
    max-height: 280px;
  }

  .message-panel {
    min-height: 620px;
  }

  .message-bubble {
    max-width: 88%;
  }
}

@media (max-width: 600px) {
  .message-list {
    padding: 14px;
  }

  .message-input {
    flex-direction: column;
    align-items: stretch;
  }

  :deep(.el-dialog) {
    max-width: calc(100vw - 32px);
  }
}
</style>