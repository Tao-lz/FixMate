import request from './index'
import type {
  KnowledgeBase,
  KnowledgeBaseCreate,
  KnowledgeBaseUpdate
} from '../type/types'

export async function getKnowledgeBases():Promise<KnowledgeBase[]> {
    const response = await request.get<KnowledgeBase[]>('/knowledge-bases')
    return response.data
}

export async function createKnowledgeBase(data: KnowledgeBaseCreate):Promise<KnowledgeBase> {
    const response = await request.post<KnowledgeBase>('/knowledge-bases', data)
    return response.data
}

export async function updateKnowledgeBase(id: number, data: KnowledgeBaseUpdate):Promise<KnowledgeBase> {
    const response = await request.put<KnowledgeBase>(`/knowledge-bases/${id}`, data)
    return response.data
}

export async function deleteKnowledgeBase(id: number):Promise<void> {
    await request.delete(`/knowledge-bases/${id}`)
}