import { defineStore } from 'pinia'
import { computed, ref } from 'vue'

import {
  createKnowledgeBase as createKnowledgeBaseApi,
  deleteKnowledgeBase as deleteKnowledgeBaseApi,
  getKnowledgeBases,
  updateKnowledgeBase as updateKnowledgeBaseApi
} from '../api/knowledgeBases'
import {
  deleteDocument as deleteDocumentApi,
  getDocuments,
  uploadDocument as uploadDocumentApi
} from '../api/documents'
import { getFeedbackIssues } from '../api/messages'
import type {
  Document,
  DocumentUploadMetadata,
  FeedbackIssue,
  KnowledgeBase,
  KnowledgeBaseCreate,
  KnowledgeBaseUpdate
} from '../type/types'

export const useKnowledgeBaseStore = defineStore(
  'knowledgeBases',
  () => {
    const knowledgeBases = ref<KnowledgeBase[]>([])
    const selectedId = ref<number | null>(null)
    const documents = ref<Document[]>([])
    const feedbackIssues = ref<FeedbackIssue[]>([])
    const loading = ref(false)
    const documentLoading = ref(false)
    const feedbackLoading = ref(false)

    const selectedKnowledgeBase = computed(() => {
      return knowledgeBases.value.find(
        item => item.id === selectedId.value
      ) ?? null
    })

    async function fetchKnowledgeBases() {
      loading.value = true

      try {
        knowledgeBases.value = await getKnowledgeBases()
      } finally {
        loading.value = false
      }
    }

    async function selectKnowledgeBase(id: number) {
      selectedId.value = id
      await Promise.all([
        fetchDocuments(id),
        fetchFeedbackIssues(id)
      ])
    }

    async function createKnowledgeBase(
      data: KnowledgeBaseCreate
    ) {
      const created = await createKnowledgeBaseApi(data)
      knowledgeBases.value.unshift(created)
      return created
    }

    async function updateKnowledgeBase(
      id: number,
      data: KnowledgeBaseUpdate
    ) {
      const updated = await updateKnowledgeBaseApi(id, data)
      const index = knowledgeBases.value.findIndex(
        item => item.id === id
      )

      if (index !== -1) {
        knowledgeBases.value[index] = updated
      }

      return updated
    }

    async function deleteKnowledgeBase(id: number) {
      await deleteKnowledgeBaseApi(id)

      knowledgeBases.value = knowledgeBases.value.filter(
        item => item.id !== id
      )

      if (selectedId.value === id) {
        selectedId.value = null
        documents.value = []
      }
    }

    async function fetchDocuments(knowledgeBaseId: number) {
      documentLoading.value = true

      try {
        documents.value = await getDocuments(knowledgeBaseId)
      } finally {
        documentLoading.value = false
      }
    }

    async function fetchFeedbackIssues(
      knowledgeBaseId: number
    ) {
      feedbackLoading.value = true

      try {
        feedbackIssues.value = await getFeedbackIssues(
          knowledgeBaseId
        )
      } finally {
        feedbackLoading.value = false
      }
    }

    async function uploadDocument(
      file: File,
      metadata: DocumentUploadMetadata
    ) {
      if (selectedId.value === null) {
        throw new Error('请先选择知识库')
      }

      documentLoading.value = true

      try {
        const created = await uploadDocumentApi(
          selectedId.value,
          file,
          metadata
        )
        documents.value.unshift(created)
        return created
      } finally {
        documentLoading.value = false
      }
    }

    async function deleteDocument(id: number) {
      await deleteDocumentApi(id)

      documents.value = documents.value.filter(
        item => item.id !== id
      )
    }

    return {
      knowledgeBases,
      selectedId,
      selectedKnowledgeBase,
      documents,
      feedbackIssues,
      loading,
      documentLoading,
      feedbackLoading,
      fetchKnowledgeBases,
      selectKnowledgeBase,
      createKnowledgeBase,
      updateKnowledgeBase,
      deleteKnowledgeBase,
      fetchDocuments,
      fetchFeedbackIssues,
      uploadDocument,
      deleteDocument
    }
  }
)
