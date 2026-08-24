// 提前约定数据结构，写代码时编辑器会自动提示字段、拼错字段会直接报错，防止后端返回数据你乱取值
export interface User {
  id: number
  username: string
  email?: string
  created_at?: string
}

export interface UserCreate {
  username: string
  email: string
  password: string
}

export interface UserLogin {
  username: string
  password: string
}

export interface LoginResponse {
  access_token: string
  token_type?: string
  user: User
}

export interface KnowledgeBase {
  id: number
  name: string
  description: string
  user_id: number
  created_at: string
  updated_at: string | null
}

export interface KnowledgeBaseCreate {
  name: string
  description?: string
}

export interface KnowledgeBaseUpdate {
  name?: string
  description?: string
}

export interface Document {
  id: number
  filename: string
  file_path: string
  file_type: string
  knowledge_base_id: number
  status: 'processing' | 'vectorized' | 'failed'
  created_at: string
  updated_at: string | null
}

export interface Conversation {
  id: number
  title: string
  user_id: number
  knowledge_base_id: number
  created_at: string
  updated_at: string | null
}

export interface ConversationCreate {
  knowledge_base_id: number
  title?: string
}

export interface ConversationUpdate {
  title: string
}

export interface SourceReference {
  content: string
  source: string
  document_id: number | null
}

export interface Message {
  id: number
  conversation_id: number
  role: 'user' | 'assistant'
  content: string
  sources: SourceReference[]
  created_at: string
}

export interface MessageCreate {
  content: string
}

export interface MessageStreamResponse {
  content: string
  sources: SourceReference[]
  finish: boolean
}