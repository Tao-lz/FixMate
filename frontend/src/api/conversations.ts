import request from './index'
import type {
  Conversation,
  ConversationCreate,
  ConversationUpdate
} from '../type/types'

export async function getConversations():
Promise<Conversation[]> {
  const response =
    await request.get<Conversation[]>('/conversations')

  return response.data
}

export async function getConversation(
  id: number
): Promise<Conversation> {
  const response =
    await request.get<Conversation>(`/conversations/${id}`)

  return response.data
}

export async function createConversation(
  data: ConversationCreate
): Promise<Conversation> {
  const response =
    await request.post<Conversation>('/conversations', data)

  return response.data
}

export async function updateConversation(
  id: number,
  data: ConversationUpdate
): Promise<Conversation> {
  const response = await request.put<Conversation>(
    `/conversations/${id}`,
    data
  )

  return response.data
}

export async function deleteConversation(
  id: number
): Promise<void> {
  await request.delete(`/conversations/${id}`)
}