import request from './index'
import type {
  FeedbackIssue,
  Message,
  MessageCreate,
  MessageFeedback,
  MessageFeedbackCreate,
  MessageStreamResponse
} from '../type/types'

export async function getMessages(
  conversationId: number
): Promise<Message[]> {
  const response = await request.get<Message[]>(
    `/conversations/${conversationId}/messages`
  )

  return response.data
}

export async function sendMessage(
  conversationId: number,
  data: MessageCreate
): Promise<Message> {
  const response = await request.post<Message>(
    `/conversations/${conversationId}/messages`,
    data
  )

  return response.data
}

export async function sendMessageStream(
  conversationId: number,
  data: MessageCreate,
  onChunk: (chunk: MessageStreamResponse) => void,
  signal?: AbortSignal
): Promise<void> {
  const baseURL = request.defaults.baseURL

  if (!baseURL) {
    throw new Error('API 地址未配置')
  }

  const headers = new Headers({
    'Content-Type': 'application/json'
  })

  const token = localStorage.getItem('token')

  if (token) {
    headers.set('Authorization', `Bearer ${token}`)
  }

  const response = await fetch(
    `${baseURL}/conversations/${conversationId}/messages/stream`,
    {
      method: 'POST',
      headers,
      body: JSON.stringify(data),
      signal
    }
  )

  if (!response.ok) {
    if (response.status === 401) {
      localStorage.removeItem('token')
      localStorage.removeItem('user')
      window.location.href = '/login'
    }

    const errorText = await response.text()

    throw new Error(
      errorText || `请求失败：${response.status}`
    )
  }

  if (!response.body) {
    throw new Error('浏览器未收到流式响应')
  }

  const reader = response.body.getReader()
  const decoder = new TextDecoder()
  let buffer = ''

  while (true) {
    const { done, value } = await reader.read()

    if (done) break

    buffer += decoder.decode(value, { stream: true })

    const events = buffer.split('\n\n')
    buffer = events.pop() ?? ''

    for (const event of events) {
      const dataLine = event
        .split('\n')
        .find(line => line.startsWith('data:'))

      if (!dataLine) continue

      const payload = dataLine.slice(5).trim()

      if (payload === '[DONE]') return

      onChunk(
        JSON.parse(payload) as MessageStreamResponse
      )
    }
  }
}

export async function saveMessageFeedback(
  messageId: number,
  data: MessageFeedbackCreate
): Promise<MessageFeedback> {
  const response = await request.put<MessageFeedback>(
    `/messages/${messageId}/feedback`,
    data
  )

  return response.data
}

export async function deleteMessageFeedback(
  messageId: number
): Promise<void> {
  await request.delete(`/messages/${messageId}/feedback`)
}

export async function getFeedbackIssues(
  knowledgeBaseId: number,
  limit = 50
): Promise<FeedbackIssue[]> {
  const response = await request.get<FeedbackIssue[]>(
    `/knowledge-bases/${knowledgeBaseId}/feedback-issues`,
    { params: { limit } }
  )

  return response.data
}
