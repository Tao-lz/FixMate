<template>
  <div class="chat-page" @keydown.esc="conversationDrawerOpen = false">
    <div
      v-if="conversationDrawerOpen"
      class="conversation-scrim"
      @click="conversationDrawerOpen = false"
    ></div>

    <aside
      class="conversation-panel"
      :class="{ 'is-open': conversationDrawerOpen }"
    >
      <header class="conversation-header">
        <div>
          <h2>排查记录</h2>
          <p>{{ chatStore.conversations.length }} 个会话</p>
        </div>
        <div class="conversation-header-actions">
          <button
            class="close-conversation-button"
            type="button"
            aria-label="关闭排查记录"
            @click="conversationDrawerOpen = false"
          >
            <el-icon><Close /></el-icon>
          </button>
          <el-tooltip content="新建问答" placement="top">
            <button
              class="new-conversation-button"
              type="button"
              aria-label="新建问答"
              @click="openCreateDialog"
            >
              <el-icon><Plus /></el-icon>
            </button>
          </el-tooltip>
        </div>
      </header>

      <div
        v-loading="chatStore.conversationLoading"
        class="conversation-list"
      >
        <div
          v-if="chatStore.conversations.length === 0"
          class="conversation-empty"
        >
          <strong>还没有排查记录</strong>
          <span>创建会话后，问题和回答会保留在这里。</span>
          <el-button type="primary" @click="openCreateDialog">
            新建问答
          </el-button>
        </div>

        <div
          v-for="item in chatStore.conversations"
          :key="item.id"
          class="conversation-item"
          :class="{ active: chatStore.selectedId === item.id }"
          role="button"
          tabindex="0"
          @click="handleSelectConversation(item.id)"
          @keydown.enter.prevent="handleSelectConversation(item.id)"
          @keydown.space.prevent="handleSelectConversation(item.id)"
        >
          <span class="conversation-marker" aria-hidden="true"></span>
          <span class="conversation-copy">
            <span class="conversation-title">{{ item.title }}</span>
            <span class="conversation-context">
              {{ conversationContext(item.knowledge_base_id) }}
            </span>
          </span>
          <span class="conversation-actions" @click.stop>
            <el-tooltip content="修改标题" placement="top">
              <button
                type="button"
                class="icon-button"
                aria-label="修改标题"
                :disabled="chatStore.sending"
                @click.stop="handleOpenEdit(item.id, item.title)"
              >
                <el-icon><EditPen /></el-icon>
              </button>
            </el-tooltip>
            <el-tooltip content="删除会话" placement="top">
              <button
                type="button"
                class="icon-button danger"
                aria-label="删除会话"
                :disabled="chatStore.sending"
                @click.stop="handleDeleteConversation(item.id)"
              >
                <el-icon><Delete /></el-icon>
              </button>
            </el-tooltip>
          </span>
        </div>
      </div>

      <div class="conversation-footer">
        <el-icon><Connection /></el-icon>
        <span>回答会保留引用依据与反馈记录</span>
      </div>
    </aside>

    <section class="message-panel">
      <header class="message-header">
        <button
          class="mobile-conversation-button"
          type="button"
          aria-label="打开排查记录"
          :aria-expanded="conversationDrawerOpen"
          @click="conversationDrawerOpen = true"
        >
          <el-icon><List /></el-icon>
        </button>
        <div class="conversation-heading">
          <span class="conversation-heading-mark" aria-hidden="true">
            <el-icon><ChatDotRound /></el-icon>
          </span>
          <div>
            <h2>
              {{ chatStore.selectedConversation?.title || '现场问答' }}
            </h2>
            <p>{{ activeContextText }}</p>
          </div>
        </div>

        <el-button
          class="header-new-button"
          plain
          @click="openCreateDialog"
        >
          <el-icon><Plus /></el-icon>
          新建问答
        </el-button>
      </header>

      <div v-if="activeKnowledgeBase" class="equipment-strip">
        <div class="equipment-primary">
          <span>当前设备</span>
          <strong>{{ activeKnowledgeBase.equipment_model }}</strong>
        </div>
        <div>
          <span>设备类型</span>
          <strong>{{ activeKnowledgeBase.equipment_name }}</strong>
        </div>
        <div>
          <span>固件版本</span>
          <strong>{{ activeKnowledgeBase.firmware_version }}</strong>
        </div>
        <div>
          <span>手册修订</span>
          <strong>{{ activeKnowledgeBase.manual_revision }}</strong>
        </div>
        <span class="equipment-state">
          <i></i>
          资料上下文已锁定
        </span>
      </div>

      <div
        ref="messageContainer"
        v-loading="chatStore.messageLoading"
        class="message-list"
        aria-live="polite"
      >
        <section
          v-if="chatStore.selectedId === null"
          class="empty-workspace"
        >
          <span class="empty-mark" aria-hidden="true">
            <el-icon><DocumentChecked /></el-icon>
          </span>
          <h2>开始一次有依据的故障排查</h2>
          <p>选择设备资料库后提问，FixMate 会按设备版本检索手册、故障码表和维修 SOP。</p>
          <el-button type="primary" @click="openCreateDialog">
            新建问答
          </el-button>
        </section>

        <section
          v-else-if="chatStore.messages.length === 0"
          class="empty-workspace welcome-workspace"
        >
          <span class="empty-mark" aria-hidden="true">
            <el-icon><Search /></el-icon>
          </span>
          <h2>{{ activeKnowledgeBase?.equipment_model || '设备' }} 已准备好</h2>
          <p>描述报警码、异常现象或维护目标，回答会优先匹配当前有效资料。</p>
          <div class="start-questions">
            <button
              v-for="prompt in starterPrompts"
              :key="prompt"
              type="button"
              @click="usePrompt(prompt)"
            >
              {{ prompt }}
            </button>
          </div>
        </section>

        <template v-else>
          <article
            v-for="message in chatStore.messages"
            :key="message.id"
            class="message-row"
            :class="message.role"
          >
            <span class="message-avatar" aria-hidden="true">
              {{ message.role === 'user' ? userInitial : 'F' }}
            </span>

            <div class="message-main">
              <div class="message-meta">
                <strong>
                  {{ message.role === 'user' ? '现场工程师' : 'FixMate 诊断助手' }}
                </strong>
                <span>{{ formatMessageTime(message.created_at) }}</span>
              </div>

              <div
                class="message-content"
                :class="{ 'is-streaming': !message.content && chatStore.sending }"
              >
                <template v-if="message.content">
                  {{ message.content }}
                </template>
                <span v-else class="thinking-indicator" aria-label="正在生成回答">
                  <i></i><i></i><i></i>
                </span>
              </div>

              <div
                v-if="message.sources.length > 0"
                class="message-sources"
              >
                <div class="sources-heading">
                  <strong>回答依据</strong>
                  <span>{{ message.sources.length }} 份资料</span>
                </div>
                <button
                  v-for="(source, index) in message.sources"
                  :key="`${message.id}-${index}`"
                  type="button"
                  class="source-item"
                  @click="openSourceDialog(source)"
                >
                  <span class="source-index">{{ index + 1 }}</span>
                  <span>
                    <strong>{{ source.source }}</strong>
                    <small>查看原文与召回片段</small>
                  </span>
                  <el-icon><ArrowRight /></el-icon>
                </button>
              </div>

              <footer
                v-if="message.role === 'assistant' && message.id > 0"
                class="message-feedback"
              >
                <span class="feedback-question">这个回答有帮助吗？</span>
                <button
                  type="button"
                  class="feedback-button"
                  :class="{ selected: message.feedback?.rating === 'helpful' }"
                  :disabled="helpfulMessageId === message.id"
                  @click="handleHelpfulFeedback(message)"
                >
                  <el-icon><CircleCheck /></el-icon>
                  {{ helpfulMessageId === message.id ? '提交中' : '有帮助' }}
                </button>
                <button
                  type="button"
                  class="feedback-button"
                  :class="{ selected: message.feedback?.rating === 'unhelpful' }"
                  @click="openUnhelpfulFeedback(message)"
                >
                  <el-icon><Warning /></el-icon>
                  需改进
                </button>
                <el-tag
                  v-if="message.feedback?.rating === 'unhelpful'"
                  size="small"
                  type="warning"
                  effect="plain"
                >
                  {{ feedbackReasonText(message.feedback.reason) }}
                </el-tag>
              </footer>
            </div>
          </article>
        </template>
      </div>

      <footer class="message-input">
        <div class="composer-shell">
          <el-input
            v-model="messageText"
            type="textarea"
            :rows="2"
            maxlength="4000"
            resize="none"
            placeholder="描述设备现象、报警码或维护目标…"
            :disabled="chatStore.selectedId === null"
            @keydown.enter.exact.prevent="handleSend"
          />
          <div class="composer-footer">
            <span class="composer-context">
              <el-icon><Lock /></el-icon>
              {{ activeContextText }}
            </span>
            <span class="composer-hint">Enter 发送 · Shift + Enter 换行</span>
            <el-button
              type="primary"
              :loading="chatStore.sending"
              :disabled="chatStore.selectedId === null"
              @click="handleSend"
            >
              发送
              <el-icon v-if="!chatStore.sending"><ArrowRight /></el-icon>
            </el-button>
          </div>
        </div>
      </footer>
    </section>

    <sourceDetailDialog
      v-model:visible="sourceDialogVisible"
      :source="activeSource"
    />

    <el-dialog
      v-model="createDialogVisible"
      title="新建故障排查"
      width="520px"
    >
      <p class="dialog-intro">
        选择对应的设备资料库，后续回答会锁定该型号、固件与手册版本。
      </p>
      <el-form label-position="top">
        <el-form-item label="设备资料库">
          <el-select
            v-model="conversationForm.knowledgeBaseId"
            placeholder="请选择设备型号和手册版本"
            style="width: 100%"
          >
            <el-option
              v-for="item in knowledgeBaseStore.knowledgeBases"
              :key="item.id"
              :label="`${item.equipment_model} · ${item.name}（固件 ${item.firmware_version}）`"
              :value="item.id"
            />
          </el-select>
        </el-form-item>

        <el-form-item label="会话标题">
          <el-input
            v-model="conversationForm.title"
            maxlength="100"
            show-word-limit
          />
        </el-form-item>
      </el-form>

      <template #footer>
        <el-button @click="createDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleCreateConversation">
          创建并开始
        </el-button>
      </template>
    </el-dialog>

    <el-dialog
      v-model="editDialogVisible"
      title="修改会话标题"
      width="480px"
    >
      <el-form label-position="top">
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
        <el-button @click="editDialogVisible = false">取消</el-button>
        <el-button
          type="primary"
          @click="handleUpdateConversation"
        >
          保存
        </el-button>
      </template>
    </el-dialog>

    <el-dialog
      v-model="feedbackDialogVisible"
      title="反馈回答质量"
      width="520px"
    >
      <el-form label-position="top">
        <el-form-item label="问题类型" required>
          <el-select
            v-model="feedbackForm.reason"
            placeholder="请选择问题类型"
            style="width: 100%"
          >
            <el-option
              v-for="option in feedbackReasons"
              :key="option.value"
              :label="option.label"
              :value="option.value"
            />
          </el-select>
        </el-form-item>

        <el-form-item label="补充说明">
          <el-input
            v-model="feedbackForm.comment"
            type="textarea"
            :rows="4"
            maxlength="1000"
            show-word-limit
            placeholder="例如：缺少安全警告、引用了旧版手册、型号不匹配"
          />
        </el-form-item>
      </el-form>

      <template #footer>
        <el-button @click="feedbackDialogVisible = false">取消</el-button>
        <el-button
          type="primary"
          :loading="feedbackSubmitting"
          @click="submitUnhelpfulFeedback"
        >
          提交反馈
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>
<script setup lang="ts">
import SourceDetailDialog from './SourceDetailDialog.vue'
import type {
  FeedbackReason,
  Message,
  MessageFeedbackCreate,
  SourceReference
} from '../../type/types'
import { computed, nextTick, onMounted, reactive, ref, watch } from 'vue'
import {
  ElMessage,
  ElMessageBox
} from 'element-plus'
import {
  ArrowRight,
  ChatDotRound,
  CircleCheck,
  Close,
  Connection,
  Delete,
  DocumentChecked,
  EditPen,
  Lock,
  List,
  Plus,
  Search,
  Warning
} from '@element-plus/icons-vue'

import { useChatStore } from '../../stores/chat'
import { useKnowledgeBaseStore } from '../../stores/KnowledgeBases'

const chatStore = useChatStore()
const knowledgeBaseStore = useKnowledgeBaseStore()

const messageText = ref('')
const createDialogVisible = ref(false)
const editDialogVisible = ref(false)
const editingId = ref<number | null>(null)
const editingTitle = ref('')
const sourceDialogVisible = ref(false)
const activeSource = ref<SourceReference | null>(null)
const messageContainer = ref<HTMLElement | null>(null)
const helpfulMessageId = ref<number | null>(null)
const feedbackDialogVisible = ref(false)
const feedbackMessageId = ref<number | null>(null)
const feedbackSubmitting = ref(false)
const conversationDrawerOpen = ref(false)
let autoScrollEnabled = false
const userInitial = computed(() => {
  const savedUser = localStorage.getItem('user')
  if (!savedUser) return '工'

  try {
    return (JSON.parse(savedUser).username || '工').slice(0, 1).toUpperCase()
  } catch {
    return '工'
  }
})

const feedbackReasons: Array<{
  label: string
  value: FeedbackReason
}> = [
  { label: '回答内容错误', value: 'incorrect' },
  { label: '引用来源错误', value: 'wrong_citation' },
  { label: '信息不完整', value: 'missing_info' },
  { label: '存在安全风险', value: 'unsafe' },
  { label: '回答难以理解', value: 'unclear' },
  { label: '其他问题', value: 'other' }
]

const feedbackForm = reactive<MessageFeedbackCreate>({
  rating: 'unhelpful',
  reason: 'incorrect',
  comment: null
})

const conversationForm = reactive<{
  knowledgeBaseId: number | null
  title: string
}>({
  knowledgeBaseId: null,
  title: '新对话'
})

const activeKnowledgeBase = computed(() => {
  const knowledgeBaseId =
    chatStore.selectedConversation?.knowledge_base_id

  if (!knowledgeBaseId) return null

  return knowledgeBaseStore.knowledgeBases.find(
    item => item.id === knowledgeBaseId
  ) ?? null
})

const activeContextText = computed(() => {
  const kb = activeKnowledgeBase.value

  if (!kb) return '选择设备资料库后开始问答'

  return `${kb.equipment_model} · ${kb.firmware_version} · ${kb.manual_revision}`
})

const starterPrompts = computed(() => {
  const model = activeKnowledgeBase.value?.equipment_model || '设备'

  return [
    `${model} 出现故障报警时，应该按什么顺序排查？`,
    '帮我整理一份现场安全检查清单',
    '这个故障需要哪些工具和备件？'
  ]
})

function conversationContext(knowledgeBaseId: number): string {
  const kb = knowledgeBaseStore.knowledgeBases.find(
    item => item.id === knowledgeBaseId
  )

  if (!kb) return '设备上下文待确认'

  return `${kb.equipment_model} · ${kb.firmware_version}`
}

function usePrompt(prompt: string) {
  messageText.value = prompt
}

function formatMessageTime(value: string): string {
  const date = new Date(value)

  if (Number.isNaN(date.getTime())) return ''

  return new Intl.DateTimeFormat('zh-CN', {
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit',
    hour12: false
  }).format(date)
}

function openSourceDialog(source: SourceReference) {
  activeSource.value = source
  sourceDialogVisible.value = true
}

function feedbackReasonText(
  reason: FeedbackReason | null
): string {
  return feedbackReasons.find(
    option => option.value === reason
  )?.label ?? '待改进'
}

async function handleHelpfulFeedback(message: Message) {
  helpfulMessageId.value = message.id

  try {
    await chatStore.submitFeedback(message.id, {
      rating: 'helpful',
      reason: null,
      comment: null
    })
    ElMessage.success('感谢反馈')
  } catch (error) {
    showError(error, '反馈提交失败')
  } finally {
    helpfulMessageId.value = null
  }
}

function openUnhelpfulFeedback(message: Message) {
  feedbackMessageId.value = message.id
  feedbackForm.reason =
    message.feedback?.reason ?? 'incorrect'
  feedbackForm.comment =
    message.feedback?.comment ?? null
  feedbackDialogVisible.value = true
}

async function submitUnhelpfulFeedback() {
  if (feedbackMessageId.value === null) return

  if (!feedbackForm.reason) {
    ElMessage.warning('请选择问题类型')
    return
  }

  feedbackSubmitting.value = true

  try {
    await chatStore.submitFeedback(
      feedbackMessageId.value,
      {
        rating: 'unhelpful',
        reason: feedbackForm.reason,
        comment: feedbackForm.comment?.trim() || null
      }
    )

    feedbackDialogVisible.value = false
    ElMessage.success('反馈已记录')
  } catch (error) {
    showError(error, '反馈提交失败')
  } finally {
    feedbackSubmitting.value = false
  }
}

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
    }
  } catch (error) {
    showError(error, '页面数据加载失败')
  }
}

function openCreateDialog() {
  conversationDrawerOpen.value = false
  const firstKnowledgeBase =
    knowledgeBaseStore.knowledgeBases[0]

  if (!firstKnowledgeBase) {
    ElMessage.warning('请先创建设备资料库')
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
    conversationDrawerOpen.value = false
  } catch (error) {
    showError(error, '消息加载失败')
  }
}

async function handleCreateConversation() {
  if (conversationForm.knowledgeBaseId === null) {
    ElMessage.warning('请选择设备资料库')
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
  () => {
    if (autoScrollEnabled) {
      void scrollToBottom()
    }
  }
)

onMounted(async () => {
  await loadPageData()
  await nextTick()
  autoScrollEnabled = true
})
</script>
<style scoped>
.chat-page {
  display: grid;
  grid-template-columns: 254px minmax(0, 1fr);
  gap: 14px;
  height: calc(100svh - 108px);
  min-height: 560px;
}

.conversation-panel,
.message-panel {
  min-width: 0;
  background: var(--fm-surface);
  border: 1px solid var(--fm-line);
  border-radius: 10px;
  overflow: hidden;
  box-shadow: var(--fm-shadow-sm);
}

.conversation-panel,
.message-panel {
  display: flex;
  flex-direction: column;
}

.conversation-header,
.message-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  flex-shrink: 0;
  border-bottom: 1px solid var(--fm-line);
}

.conversation-header {
  min-height: 68px;
  padding: 0 16px;
}

.conversation-header h2 {
  margin: 0;
  color: var(--fm-ink);
  font-size: 14px;
}

.conversation-header p {
  margin: 4px 0 0;
  color: var(--fm-muted);
  font-size: 11px;
}

.conversation-header-actions {
  display: flex;
  align-items: center;
  gap: 6px;
}

.new-conversation-button,
.icon-button,
.close-conversation-button,
.mobile-conversation-button {
  display: grid;
  place-items: center;
  padding: 0;
  border: 0;
  border-radius: 6px;
  cursor: pointer;
}

.new-conversation-button {
  width: 34px;
  height: 34px;
  color: #fff;
  background: var(--fm-orange);
  box-shadow: 0 5px 12px rgba(185, 79, 34, 0.16);
}

.new-conversation-button:hover {
  background: var(--fm-orange-deep);
}

.close-conversation-button,
.mobile-conversation-button {
  width: 34px;
  height: 34px;
  color: var(--fm-ink-soft);
  background: var(--fm-surface);
  border: 1px solid var(--fm-line);
}

.close-conversation-button {
  display: none;
}

.mobile-conversation-button {
  display: none;
  flex: 0 0 34px;
}

.conversation-list {
  flex: 1;
  min-height: 0;
  padding: 10px;
  overflow-y: auto;
}

.conversation-item {
  width: 100%;
  min-height: 62px;
  margin-bottom: 5px;
  padding: 10px 9px;
  display: grid;
  grid-template-columns: 7px minmax(0, 1fr) auto;
  align-items: start;
  gap: 9px;
  overflow: hidden;
  color: var(--fm-ink-soft);
  background: transparent;
  border: 1px solid transparent;
  border-radius: 7px;
  font: inherit;
  text-align: left;
  cursor: pointer;
  transition:
    background-color 160ms var(--fm-ease),
    border-color 160ms var(--fm-ease);
}

.conversation-item:hover {
  background: var(--fm-surface-muted);
}

.conversation-item.active {
  color: var(--fm-ink);
  background: #ecefe8;
  border-color: #dfe4dd;
}

.conversation-marker {
  width: 6px;
  height: 6px;
  margin-top: 6px;
  background: #8ca097;
  border-radius: 50%;
}

.conversation-item.active .conversation-marker {
  background: var(--fm-green);
  box-shadow: 0 0 0 3px rgba(52, 121, 94, 0.1);
}

.conversation-copy {
  min-width: 0;
}

.conversation-title,
.conversation-context {
  display: block;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.conversation-title {
  color: inherit;
  font-size: 12px;
  font-weight: 600;
  line-height: 1.45;
}

.conversation-context {
  margin-top: 4px;
  color: var(--fm-muted);
  font-size: 11px;
}

.conversation-actions {
  display: flex;
  flex-shrink: 0;
  opacity: 0;
  transition: opacity 160ms var(--fm-ease);
}

.conversation-item:hover .conversation-actions,
.conversation-item.active .conversation-actions,
.conversation-actions:focus-within {
  opacity: 1;
}

.icon-button {
  width: 25px;
  height: 25px;
  color: var(--fm-muted);
  background: transparent;
}

.icon-button:hover {
  color: var(--fm-ink);
  background: var(--fm-surface);
}

.icon-button.danger:hover {
  color: var(--fm-red);
  background: var(--fm-red-soft);
}

.conversation-empty {
  min-height: 260px;
  padding: 42px 20px;
  display: flex;
  align-items: center;
  flex-direction: column;
  justify-content: center;
  color: var(--fm-muted);
  text-align: center;
}

.conversation-empty strong {
  color: var(--fm-ink);
  font-size: 13px;
}

.conversation-empty span {
  margin: 7px 0 17px;
  font-size: 11px;
  line-height: 1.65;
}

.conversation-footer {
  min-height: 45px;
  padding: 0 14px;
  display: flex;
  align-items: center;
  gap: 7px;
  color: var(--fm-muted);
  background: var(--fm-surface-muted);
  border-top: 1px solid var(--fm-line);
  font-size: 11px;
}

.conversation-scrim {
  display: none;
}

.message-header {
  min-height: 72px;
  padding: 0 20px;
  gap: 16px;
}

.conversation-heading {
  min-width: 0;
  display: flex;
  align-items: center;
  gap: 11px;
}

.conversation-heading-mark {
  width: 34px;
  height: 34px;
  flex: 0 0 34px;
  display: grid;
  place-items: center;
  color: var(--fm-orange);
  background: var(--fm-orange-soft);
  border-radius: 7px;
}

.conversation-heading > div {
  min-width: 0;
}

.message-header h2 {
  margin: 0;
  overflow: hidden;
  color: var(--fm-ink);
  font-size: 16px;
  line-height: 1.4;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.message-header p {
  margin: 3px 0 0;
  overflow: hidden;
  color: var(--fm-muted);
  font-size: 11px;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.header-new-button {
  margin-left: auto;
  flex: 0 0 auto;
}

.equipment-strip {
  min-height: 66px;
  padding: 0 20px;
  display: grid;
  grid-template-columns: 1.2fr 1fr 1fr 1fr auto;
  align-items: center;
  gap: 0;
  background: var(--fm-navy-900);
  color: #f3f8f6;
}

.equipment-strip > div {
  min-width: 0;
  padding-right: 18px;
}

.equipment-strip span {
  display: block;
  color: #b8cbd0;
  font-size: 11px;
}

.equipment-strip strong {
  display: block;
  margin-top: 4px;
  overflow: hidden;
  color: #f8faf8;
  font-family: Bahnschrift, "Microsoft YaHei UI", sans-serif;
  font-size: 12px;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.equipment-strip .equipment-primary strong {
  font-size: 18px;
}

.equipment-state {
  padding: 6px 8px;
  color: #d6ebe1 !important;
  background: rgba(100, 187, 147, 0.14);
  border-radius: 4px;
  white-space: nowrap;
}

.equipment-state i {
  display: inline-block;
  width: 6px;
  height: 6px;
  margin-right: 5px;
  background: #79c39e;
  border-radius: 50%;
}

.message-list {
  flex: 1;
  min-height: 0;
  padding: 22px;
  overflow-y: auto;
  background: #eef1ec;
}

.message-row {
  display: flex;
  align-items: flex-start;
  gap: 10px;
  margin-bottom: 22px;
}

.message-row.user {
  flex-direction: row-reverse;
}

.message-avatar {
  width: 30px;
  height: 30px;
  flex: 0 0 30px;
  display: grid;
  place-items: center;
  color: var(--fm-navy-900);
  background: #e3e6dd;
  border-radius: 50%;
  font-size: 11px;
  font-weight: 700;
}

.message-row.assistant .message-avatar {
  color: #fff;
  background: var(--fm-orange);
}

.message-main {
  min-width: 0;
  max-width: min(78%, 840px);
}

.message-row.user {
  align-items: flex-end;
}

.message-row.user .message-main {
  display: flex;
  align-items: flex-end;
  flex-direction: column;
  max-width: min(68%, 680px);
}

.message-meta {
  min-height: 22px;
  display: flex;
  align-items: center;
  gap: 9px;
  color: var(--fm-muted);
  font-size: 11px;
}

.message-meta strong {
  color: var(--fm-ink-soft);
  font-size: 11px;
  font-weight: 650;
}

.message-row.user .message-meta {
  flex-direction: row-reverse;
}

.message-content {
  padding: 13px 15px;
  color: var(--fm-ink);
  background: var(--fm-surface);
  border: 1px solid var(--fm-line);
  border-radius: 3px 10px 10px 10px;
  box-shadow: var(--fm-shadow-sm);
  line-height: 1.75;
  white-space: pre-wrap;
  overflow-wrap: anywhere;
}

.message-row.user .message-content {
  color: #fff;
  background: var(--fm-navy-800);
  border-color: var(--fm-navy-800);
  border-radius: 10px 3px 10px 10px;
}

.message-content.is-streaming {
  min-width: 90px;
}

.thinking-indicator {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  min-height: 20px;
}

.thinking-indicator i {
  width: 5px;
  height: 5px;
  background: #7b8d89;
  border-radius: 50%;
  animation: thinking 900ms infinite ease-in-out;
}

.thinking-indicator i:nth-child(2) {
  animation-delay: 120ms;
}

.thinking-indicator i:nth-child(3) {
  animation-delay: 240ms;
}

@keyframes thinking {
  50% {
    opacity: 0.35;
    transform: translateY(-3px);
  }
}

.message-sources {
  margin-top: 10px;
  padding: 10px;
  background: var(--fm-surface);
  border: 1px solid var(--fm-line);
  border-radius: 7px;
}

.sources-heading {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 1px 2px 8px;
  color: var(--fm-muted);
  font-size: 11px;
}

.sources-heading strong {
  color: var(--fm-ink-soft);
  font-size: 11px;
}

.sources-heading span {
  margin-left: auto;
}

.message-feedback {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 7px;
  padding: 9px 2px 0;
  font-size: 11px;
}

.feedback-question {
  margin-right: 3px;
  color: var(--fm-muted);
}

.feedback-button {
  min-height: 28px;
  padding: 0 8px;
  display: inline-flex;
  align-items: center;
  gap: 5px;
  color: var(--fm-muted);
  background: var(--fm-surface);
  border: 1px solid var(--fm-line);
  border-radius: 5px;
  font-size: 11px;
  cursor: pointer;
}

.feedback-button:hover {
  color: var(--fm-ink);
  border-color: var(--fm-line-strong);
}

.feedback-button.selected {
  color: var(--fm-green);
  background: var(--fm-green-soft);
  border-color: #b8d6c7;
}

.feedback-button:disabled {
  cursor: wait;
  opacity: 0.7;
}

.message-input {
  flex-shrink: 0;
  padding: 12px 16px 14px;
  background: var(--fm-paper-bright);
  border-top: 1px solid var(--fm-line);
}

.composer-shell {
  padding: 10px 10px 8px 13px;
  background: var(--fm-surface);
  border: 1px solid var(--fm-line-strong);
  border-radius: 8px;
  box-shadow: 0 10px 24px rgba(22, 44, 53, 0.08);
}

.composer-shell :deep(.el-textarea__inner) {
  padding: 0;
  color: var(--fm-ink);
  background: transparent;
  border: 0;
  box-shadow: none;
  font-size: 13px;
  line-height: 1.6;
}

.composer-shell :deep(.el-textarea__inner::placeholder) {
  color: #63757a;
}

.composer-shell :deep(.el-input__count) {
  display: none;
}

.composer-footer {
  min-height: 32px;
  margin-top: 4px;
  display: flex;
  align-items: center;
  gap: 10px;
}

.composer-context {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  color: var(--fm-muted);
  font-size: 11px;
  white-space: nowrap;
}

.composer-context :deep(.el-icon) {
  color: var(--fm-green);
}

.composer-hint {
  margin-left: auto;
  color: var(--fm-muted);
  font-size: 11px;
  white-space: nowrap;
}

.composer-footer :deep(.el-button) {
  min-width: 68px;
  height: 31px;
}

.empty-workspace {
  min-height: 390px;
  padding: 44px 24px;
  display: flex;
  align-items: center;
  flex-direction: column;
  justify-content: center;
  color: var(--fm-ink);
  text-align: center;
}

.empty-mark {
  width: 48px;
  height: 54px;
  margin-bottom: 17px;
  display: grid;
  place-items: center;
  color: var(--fm-orange);
  background: var(--fm-surface);
  border: 1px solid var(--fm-line-strong);
  border-radius: 6px;
}

.empty-mark :deep(.el-icon) {
  font-size: 22px;
}

.empty-workspace h2 {
  margin: 0;
  font-size: 19px;
}

.empty-workspace p {
  max-width: 470px;
  margin: 9px 0 19px;
  color: var(--fm-muted);
  font-size: 12px;
  line-height: 1.75;
}

.start-questions {
  width: min(560px, 100%);
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 8px;
}

.start-questions button {
  min-height: 66px;
  padding: 11px;
  color: var(--fm-ink-soft);
  background: var(--fm-surface);
  border: 1px solid var(--fm-line);
  border-radius: 7px;
  cursor: pointer;
  font-size: 11px;
  line-height: 1.55;
  text-align: left;
}

.start-questions button:hover {
  color: var(--fm-ink);
  border-color: var(--fm-line-strong);
  box-shadow: var(--fm-shadow-sm);
}

.source-item {
  width: 100%;
  min-height: 46px;
  padding: 8px 7px;
  display: grid;
  grid-template-columns: 24px minmax(0, 1fr) auto;
  gap: 8px;
  align-items: center;
  color: var(--fm-ink);
  background: transparent;
  border: 0;
  border-top: 1px solid var(--fm-line);
  text-align: left;
  cursor: pointer;
}

.source-item:hover {
  background: var(--fm-surface-muted);
}

.source-index {
  width: 20px;
  height: 20px;
  display: grid;
  place-items: center;
  color: #476b60;
  background: var(--fm-olive-soft);
  border-radius: 4px;
  font-family: Bahnschrift, sans-serif;
  font-size: 11px;
  font-weight: 700;
}

.source-item strong,
.source-item small {
  display: block;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.source-item strong {
  font-size: 11px;
}

.source-item small {
  margin-top: 3px;
  color: var(--fm-muted);
  font-size: 11px;
}

.source-item :deep(.el-icon) {
  color: var(--fm-muted);
}

.dialog-intro {
  margin: -4px 0 18px;
  color: var(--fm-muted);
  font-size: 12px;
  line-height: 1.65;
}

:deep(.el-dialog) {
  border-radius: 10px;
}

:deep(.el-dialog .el-select) {
  width: 100%;
}

@media (max-width: 900px) {
  .chat-page {
    grid-template-columns: 1fr;
    height: calc(100svh - 96px);
    min-height: 540px;
  }

  .conversation-panel {
    position: fixed;
    z-index: 45;
    left: 0;
    top: 62px;
    bottom: 0;
    width: min(300px, 86vw);
    box-shadow: 18px 0 48px rgba(12, 35, 52, 0.2);
    transform: translateX(-104%);
    transition: transform 200ms var(--fm-ease);
  }

  .conversation-panel.is-open {
    transform: translateX(0);
  }

  .conversation-scrim {
    position: fixed;
    z-index: 44;
    inset: 62px 0 0;
    display: block;
    background: rgba(12, 35, 52, 0.3);
  }

  .close-conversation-button,
  .mobile-conversation-button {
    display: grid;
  }

  .message-panel {
    min-height: 0;
  }

  .message-main {
    max-width: calc(100% - 40px);
  }

  .message-row.user .message-main {
    max-width: 86%;
  }

  .equipment-strip {
    grid-template-columns: 1.2fr 1fr 1fr;
    padding-block: 10px;
    row-gap: 7px;
  }

  .equipment-strip > div:nth-child(4) {
    grid-column: 2;
  }

  .equipment-state {
    grid-column: 1;
  }
}

@media (max-width: 600px) {
  .chat-page {
    height: calc(100svh - 90px);
  }

  .message-header {
    min-height: 66px;
    padding: 0 13px;
  }

  .mobile-conversation-button {
    width: 32px;
    height: 32px;
    flex-basis: 32px;
  }

  .conversation-heading-mark {
    display: none;
  }

  .message-header h2 {
    font-size: 15px;
  }

  .equipment-strip {
    grid-template-columns: 1fr 1fr;
    padding: 10px 13px;
  }

  .equipment-strip > div:nth-child(4) {
    grid-column: auto;
  }

  .equipment-state {
    grid-column: 1 / -1;
    justify-self: start;
  }

  .message-list {
    padding: 14px;
  }

  .message-row {
    gap: 7px;
  }

  .message-avatar {
    width: 27px;
    height: 27px;
    flex-basis: 27px;
  }

  .message-main {
    max-width: calc(100% - 34px);
  }

  .message-row.user .message-main {
    max-width: 90%;
  }

  .message-sources {
    padding: 8px;
  }

  .message-input {
    padding: 9px;
  }

  .composer-shell {
    padding: 9px 8px 7px 11px;
  }

  .composer-context {
    max-width: 55%;
    overflow: hidden;
    text-overflow: ellipsis;
  }

  .composer-hint {
    display: none;
  }

  .composer-footer :deep(.el-button) {
    margin-left: auto;
  }

  .start-questions {
    grid-template-columns: 1fr;
  }

  .start-questions button {
    min-height: 48px;
  }

  :deep(.el-dialog) {
    max-width: calc(100vw - 32px);
  }
}
</style>
