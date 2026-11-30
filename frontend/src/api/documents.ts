import request from './index'
import type {
  Document,
  DocumentUploadMetadata
} from '../type/types'

export async function getDocuments(
  knowledgeBaseId: number
): Promise<Document[]> {
  const response = await request.get<Document[]>(
    `/knowledge-bases/${knowledgeBaseId}/documents`
  )
  return response.data
}

export async function uploadDocument(
  knowledgeBaseId: number,
  file: File,
  metadata: DocumentUploadMetadata
): Promise<Document> {
  const formData = new FormData()
  formData.append('file', file)
  formData.append('doc_category', metadata.doc_category)
  formData.append('version_label', metadata.version_label)
  formData.append(
    'is_active',
    String(metadata.is_active)
  )

  if (metadata.effective_date) {
    formData.append('effective_date', metadata.effective_date)
  }

  const response = await request.post<Document>(
    `/knowledge-bases/${knowledgeBaseId}/documents/upload`,
    formData,
    { timeout: 120_000 }
  )

  return response.data
}

export async function deleteDocument(
  documentId: number
): Promise<void> {
  await request.delete(`/documents/${documentId}`)
}

export interface DocumentContent {
  id:number
  filename:string
  content:string
}

export async function getDocumentContent(
  docId: number
): Promise<DocumentContent> {
  const response = await request.get<DocumentContent>(`/documents/${docId}/content`)
  return response.data
}
