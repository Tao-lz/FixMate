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

export type LifecycleStatus =
  | 'draft'
  | 'active'
  | 'archived'

export type DocumentCategory =
  | 'operation_manual'
  | 'troubleshooting'
  | 'fault_code'
  | 'maintenance_sop'
  | 'parts_catalog'
  | 'safety_notice'
  | 'service_bulletin'
  | 'other'

export interface KnowledgeBase {
  id: number
  name: string
  description: string
  equipment_name: string
  equipment_model: string
  firmware_version: string
  manual_revision: string
  lifecycle_status: LifecycleStatus
  user_id: number
  created_at: string
  updated_at: string | null
}

export interface KnowledgeBaseCreate {
  name: string
  description?: string
  equipment_name: string
  equipment_model: string
  firmware_version?: string
  manual_revision?: string
  lifecycle_status?: LifecycleStatus
}

export interface KnowledgeBaseUpdate {
  name?: string
  description?: string
  equipment_name?: string
  equipment_model?: string
  firmware_version?: string
  manual_revision?: string
  lifecycle_status?: LifecycleStatus
}

export interface Document {
  id: number
  filename: string
  file_path: string
  file_type: string
  knowledge_base_id: number
  status: 'processing' | 'vectorized' | 'failed'
  doc_category: DocumentCategory
  version_label: string
  effective_date: string | null
  is_active: boolean
  created_at: string
  updated_at: string | null
}

export interface DocumentUploadMetadata {
  doc_category: DocumentCategory
  version_label: string
  effective_date: string | null
  is_active: boolean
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

export type FeedbackRating = 'helpful' | 'unhelpful'

export type FeedbackReason =
  | 'incorrect'
  | 'wrong_citation'
  | 'missing_info'
  | 'unsafe'
  | 'unclear'
  | 'other'

export interface MessageFeedback {
  id: number
  message_id: number
  user_id: number
  rating: FeedbackRating
  reason: FeedbackReason | null
  comment: string | null
  created_at: string
  updated_at: string | null
}

export interface MessageFeedbackCreate {
  rating: FeedbackRating
  reason: FeedbackReason | null
  comment: string | null
}

export interface Message {
  id: number
  conversation_id: number
  role: 'user' | 'assistant'
  content: string
  sources: SourceReference[]
  feedback: MessageFeedback | null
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

export interface FeedbackIssue {
  feedback_id: number
  message_id: number
  conversation_id: number
  conversation_title: string
  question: string
  answer: string
  reason: FeedbackReason | null
  comment: string | null
  sources: SourceReference[]
  created_at: string
}
