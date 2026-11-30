# 文档的向量化与检索
import hashlib
import os
from pathlib import Path
import threading
from typing import Any

from langchain_core.documents import Document
from rank_bm25 import BM25Okapi

from ..settings import settings
from .text_tokenizer import tokenize_for_bm25

if settings.HF_HUB_DISABLE_XET:
    os.environ.setdefault("HF_HUB_DISABLE_XET", "1")

from langchain_chroma import Chroma
from langchain_huggingface import HuggingFaceEmbeddings
from huggingface_hub import snapshot_download

from .chunking import split_document_content


class VectorStoreManager:
    def __init__(self):
        self.vector_store_dir = (
            Path(settings.UPLOAD_DIR) / "vector_store" # 向量数据库持久化目录，位于上传根目录下`vector_store`文件夹。
        )
        self.vector_store_dir.mkdir(parents=True, exist_ok=True) # 目录不存在就创建，存在不报错
        self.vector_store: Chroma | None = None # 该属性要么是chroma数据库实例，要么是None，“=None”初始赋值为None，实现懒加载
        self._bm25_cache: dict[
            int,
            tuple[list[Document], BM25Okapi | None],
        ] = {}
        self._cache_lock = threading.RLock()

    def get_vector_store(self) -> Chroma:
        if self.vector_store is None:
            model_path = snapshot_download(
                repo_id="BAAI/bge-small-zh-v1.5",
                endpoint=settings.HF_ENDPOINT, # 可配置 huggingface 镜像地址，解决国内访问慢
                etag_timeout=20,
                max_workers=4,
            )

            embeddings = HuggingFaceEmbeddings(
                model_name=model_path,
                model_kwargs={
                    "device": "cpu",
                    "local_files_only": True,# 只读取本地文件，禁止联网拉取模型
                },
                encode_kwargs={
                    "normalize_embeddings": True
                },
            )

            self.vector_store = Chroma(
                collection_name="technical_documents", # 集合名字，Chroma 一个库可以多个 collection，这里只用一个集合存所有文档
                persist_directory=str(
                    self.vector_store_dir
                ),
                embedding_function=embeddings, # 传入 embedding 对象，Chroma 会自动调用它把文本转为向量
            )

        return self.vector_store

    def get_embedding_tokenizer(self):
        vector_store = self.get_vector_store()
        embedding_function = (
            vector_store._embedding_function
        )
        if embedding_function is None:
            raise RuntimeError("嵌入模型未初始化")

        return embedding_function._client.tokenizer
    
    # 添加文档到向量数据库
    def add_documents(
        self,
        documents: list[dict[str, Any]],
    ) -> int:
        vector_store = self.get_vector_store()
        tokenizer = self.get_embedding_tokenizer()

        texts: list[str] = [] # 存储所有文档切割后的文本片段（chunk.page_content），后续批量给 Chroma 做向量化输入
        metadatas: list[dict[str, Any]] = [] # 和 texts 一一对应，每条片段绑定元数据：文件名、文档 ID、知识库 ID，用于检索过滤、定位来源、删除文档
        ids: list[str] = [] # 为每个文本分片生成全局唯一字符串 ID，Chroma 依靠该 ID 完成删除、精准定位分片

        # 过滤掉没有正文内容的无效文档，避免后续对空文本做切片、向量化，防止产生无效向量、报错
        for document in documents:
            content = document.get("content")
            if not content:
                continue

            metadata = {
                "source": document["filename"],
                "document_title": document["filename"],
                "document_id": document["id"],
                "knowledge_base_id": document["knowledge_base_id"],
                "doc_category": document.get(
                    "doc_category",
                    "other",
                ),
                "version_label": document.get(
                    "version_label",
                    "",
                ),
                "is_active": bool(
                    document.get("is_active", True)
                ),
            }

            # create_documents:输出带元数据的 Document 对象，适合直接喂给向量库
            chunks = split_document_content(
                content=content,
                document_title=document["filename"],
                tokenizer=tokenizer,
            )

            for chunk in chunks:
                texts.append(chunk.text)
                metadatas.append({
                    **metadata,
                    "section_path": chunk.section_path,
                    "chunk_index": chunk.chunk_index,
                })
                ids.append(
                    f"document-{document['id']}-"
                    f"chunk-{chunk.chunk_index}"
                )

        if not texts:
            return 0

        vector_store.add_texts(
            texts=texts,
            metadatas=metadatas,
            ids=ids,
        )

        for knowledge_base_id in {
            metadata["knowledge_base_id"]
            for metadata in metadatas
        }:
            self.invalidate_bm25_cache(knowledge_base_id)

        return len(texts)

    def invalidate_bm25_cache(
        self,
        knowledge_base_id: int,
    ) -> None:
        with self._cache_lock:
            self._bm25_cache.pop(
                knowledge_base_id,
                None,
            )

    def _get_bm25_index(
        self,
        knowledge_base_id: int,
    ) -> tuple[list[Document], BM25Okapi | None]:
        with self._cache_lock:
            cached = self._bm25_cache.get(
                knowledge_base_id
            )
            if cached is not None:
                return cached

            vector_store = self.get_vector_store()
            raw = vector_store.get(
                where={
                    "knowledge_base_id": knowledge_base_id
                },
                include=["documents", "metadatas"],
            )

            documents: list[Document] = []
            tokenized_corpus: list[list[str]] = []

            for text, metadata in zip(
                raw.get("documents") or [],
                raw.get("metadatas") or [],
            ):
                if not text:
                    continue

                tokens = tokenize_for_bm25(text)
                if not tokens:
                    continue

                documents.append(
                    Document(
                        page_content=text,
                        metadata=metadata or {},
                    )
                )
                tokenized_corpus.append(tokens)

            bm25 = (
                BM25Okapi(tokenized_corpus)
                if tokenized_corpus
                else None
            )
            result = (documents, bm25)
            self._bm25_cache[knowledge_base_id] = result
            return result

    @staticmethod
    def _document_key(document: Document) -> str:
        fingerprint = hashlib.sha1(
            document.page_content.encode("utf-8")
        ).hexdigest()
        return (
            f"{document.metadata.get('document_id', '')}:"
            f"{fingerprint}"
        )

    def _bm25_search(
        self,
        query: str,
        knowledge_base_id: int,
        candidate_k: int,
    ) -> list[tuple[Document, float]]:
        documents, bm25 = self._get_bm25_index(
            knowledge_base_id
        )
        if bm25 is None:
            return []

        query_tokens = tokenize_for_bm25(query)
        if not query_tokens:
            return []

        scores = bm25.get_scores(query_tokens)
        ranked = sorted(
            (
                (index, float(score))
                for index, score in enumerate(scores)
                if score > 0
            ),
            key=lambda item: (-item[1], item[0]),
        )[:candidate_k]

        return [
            (documents[index], score)
            for index, score in ranked
        ]

    def _hybrid_search(
        self,
        query: str,
        knowledge_base_id: int,
        k: int,
    ) -> list[tuple[Document, float]]:
        vector_store = self.get_vector_store()
        candidate_k = max(
            settings.RETRIEVAL_CANDIDATE_K,
            k,
        )

        dense_results = (
            vector_store.similarity_search_with_score(
                query=query,
                k=candidate_k,
                filter={
                    "knowledge_base_id": knowledge_base_id
                },
            )
        )
        bm25_results = self._bm25_search(
            query=query,
            knowledge_base_id=knowledge_base_id,
            candidate_k=candidate_k,
        )

        rrf_scores: dict[str, float] = {}
        documents: dict[str, Document] = {}

        for rank, (document, _) in enumerate(
            dense_results,
            start=1,
        ):
            key = self._document_key(document)
            documents.setdefault(key, document)
            rrf_scores[key] = rrf_scores.get(key, 0.0) + (
                1.0 / (settings.RRF_K + rank)
            )

        for rank, (document, _) in enumerate(
            bm25_results,
            start=1,
        ):
            key = self._document_key(document)
            documents.setdefault(key, document)
            rrf_scores[key] = rrf_scores.get(key, 0.0) + (
                1.0 / (settings.RRF_K + rank)
            )

        ranked_keys = sorted(
            rrf_scores,
            key=lambda key: (-rrf_scores[key], key),
        )[:k]

        return [
            (documents[key], rrf_scores[key])
            for key in ranked_keys
        ]

    # 支持 Dense 与 Hybrid RRF 两种检索策略
    def similarity_search(
        self,
        query: str, # 用户提问文本，用于向量化检索
        knowledge_base_id: int,
        k: int = 3, # 期望返回多少条相关 chunk
    ) -> list[dict[str, Any]]:
        vector_store = self.get_vector_store()

        if settings.RETRIEVAL_STRATEGY == "hybrid":
            results = self._hybrid_search(
                query=query,
                knowledge_base_id=knowledge_base_id,
                k=k,
            )
        else:
            results = (
                vector_store.similarity_search_with_score(
                    query=query,
                    k=k,
                    filter={
                        "knowledge_base_id": knowledge_base_id
                    },
                )
            )

        return [
            {
                "content": document.page_content,
                "source": document.metadata.get("source", ""),
                "document_id": document.metadata.get("document_id"),
                "retrieval_score": float(score),
                "retrieval_strategy": settings.RETRIEVAL_STRATEGY,
            }
            for document, score in results
        ]

    def delete_document(self, document_id: int) -> int:
        vector_store = self.get_vector_store()
        result = vector_store.get(
            where={"document_id": document_id}
        )
        ids = result.get("ids", [])

        if ids:
            vector_store.delete(ids=ids)
            with self._cache_lock:
                self._bm25_cache.clear()

        return len(ids)

    def delete_knowledge_base(
        self,
        knowledge_base_id: int,
    ) -> int:
        vector_store = self.get_vector_store()
        result = vector_store.get(
            where={
                "knowledge_base_id": knowledge_base_id
            },
            include=[],
        )
        ids = result.get("ids") or []

        for start in range(0, len(ids), 500):
            vector_store.delete(
                ids=ids[start : start + 500]
            )

        self.invalidate_bm25_cache(knowledge_base_id)
        return len(ids)


vector_store_manager = VectorStoreManager()
