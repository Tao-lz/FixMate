import request from './index'
import type { Document } from '../type/types'

export async function getDocuments(
  knowledgeBaseId: number
): Promise<Document[]> {
  const response = await request.get<Document[]>(
    `/knowledge-bases/${knowledgeBaseId}/documents`
  )
  return response.data
}


export async function deleteDocument(
  documentId: number
): Promise<void> {
  await request.delete(`/documents/${documentId}`)
}