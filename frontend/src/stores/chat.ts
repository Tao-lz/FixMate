import { computed, ref } from 'vue'
import { defineStore } from 'pinia'

import {
  createConversation as createConversationApi,
  deleteConversation as deleteConversationApi,
  getConversations,
  updateConversation as updateConversationApi
} from '../api/conversations'
import {
  getMessages,
  saveMessageFeedback,
  sendMessageStream
} from '../api/messages'
import type {
  Conversation,
  ConversationCreate,
  Message,
  MessageFeedback,
  MessageFeedbackCreate,
  ConversationUpdate,
} from '../type/types'

export const useChatStore = defineStore('chat', () => {
  const conversations = ref<Conversation[]>([])
  const selectedId = ref<number | null>(null)
  const messages = ref<Message[]>([])
  const conversationLoading = ref(false)
  const messageLoading = ref(false)
  const sending = ref(false)

  const selectedConversation = computed(() => {
    return conversations.value.find(
      item => item.id === selectedId.value
    ) ?? null
  })

  async function fetchConversations() {
    conversationLoading.value = true

    try {
      conversations.value = await getConversations()
    } finally {
      conversationLoading.value = false
    }
  }

  async function selectConversation(id: number) {
    selectedId.value = id
    messageLoading.value = true

    try {
      messages.value = await getMessages(id)
    } finally {
      messageLoading.value = false
    }
  }

  async function createConversation(
    data: ConversationCreate
  ) {
    const created = await createConversationApi(data)

    conversations.value.unshift(created)
    await selectConversation(created.id)

    return created
  }

  async function updateConversation(
  id: number,
  data: ConversationUpdate
) {
  const updated = await updateConversationApi(id, data)

  const index = conversations.value.findIndex(
    item => item.id === id
  )

  if (index !== -1) {
    conversations.value[index] = updated
  }

  return updated
}

async function deleteConversation(id: number) {
  await deleteConversationApi(id)

  conversations.value = conversations.value.filter(
    item => item.id !== id
  )

  if (selectedId.value === id) {
    selectedId.value = null
    messages.value = []
  }
}

async function sendStreamMessage(content: string) {
  if (selectedId.value === null) {
    throw new Error('请先选择对话')
  }

  if (sending.value) {
    throw new Error('正在生成回答')
  }

  const normalizedContent = content.trim()

  if (!normalizedContent) {
    throw new Error('消息内容不能为空')
  }

  const conversationId = selectedId.value
  const temporaryUserId = -Date.now()
  const temporaryAssistantId = temporaryUserId - 1
  const createdAt = new Date().toISOString()

  messages.value.push(
    {
      id: temporaryUserId,
      conversation_id: conversationId,
      role: 'user',
      content: normalizedContent,
      sources: [],
      feedback: null,
      created_at: createdAt
    },
    {
      id: temporaryAssistantId,
      conversation_id: conversationId,
      role: 'assistant',
      content: '',
      sources: [],
      feedback: null,
      created_at: createdAt
    }
  )

  sending.value = true

  try {
    await sendMessageStream(
      conversationId,
      { content: normalizedContent },
      chunk => {
        const assistant = messages.value.find(
          item => item.id === temporaryAssistantId
        )

        if (!assistant) return

        assistant.content += chunk.content

        if (chunk.sources.length > 0) {
          assistant.sources = chunk.sources
        }
      }
    )
  } finally {
    sending.value = false

    if (selectedId.value === conversationId) {
      messages.value = await getMessages(conversationId)
    }
  }
}

async function submitFeedback(
  messageId: number,
  data: MessageFeedbackCreate
): Promise<MessageFeedback> {
  const feedback = await saveMessageFeedback(
    messageId,
    data
  )

  const message = messages.value.find(
    item => item.id === messageId
  )

  if (message) {
    message.feedback = feedback
  }

  return feedback
}

  return {
    conversations,
    selectedId,
    selectedConversation,
    messages,
    conversationLoading,
    messageLoading,
    sending,
    fetchConversations,
    selectConversation,
    createConversation,
    updateConversation,
    deleteConversation,
    submitFeedback,
    sendStreamMessage
  }
})
