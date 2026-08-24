# 文档的向量化与检索
import os
from pathlib import Path
from typing import Any

from ..settings import settings

if settings.HF_HUB_DISABLE_XET:
    os.environ.setdefault("HF_HUB_DISABLE_XET", "1")

from langchain_chroma import Chroma
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter
from huggingface_hub import snapshot_download


class VectorStoreManager:
    def __init__(self):
        self.vector_store_dir = (
            Path(settings.UPLOAD_DIR) / "vector_store" # 向量数据库持久化目录，位于上传根目录下`vector_store`文件夹。
        )
        self.vector_store_dir.mkdir(parents=True, exist_ok=True) # 目录不存在就创建，存在不报错
        self.vector_store: Chroma | None = None # 该属性要么是chroma数据库实例，要么是None，“=None”初始赋值为None，实现懒加载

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
    
    # 添加文档到向量数据库
    def add_documents(
        self,
        documents: list[dict[str, Any]],
    ) -> int:
        splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=100,
            length_function=len,
        )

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
                "document_id": document["id"],
                "knowledge_base_id": document["knowledge_base_id"],
            }

            # create_documents:输出带元数据的 Document 对象，适合直接喂给向量库
            chunks = splitter.create_documents(
                texts=[content],
                metadatas=[metadata],
            )

            for index, chunk in enumerate(chunks): # enumerate():遍历可迭代对象，同时拿到「下标索引」和「元素」
                texts.append(chunk.page_content)
                metadatas.append(chunk.metadata)
                ids.append(
                    f"document-{document['id']}-chunk-{index}"
                )

        if not texts:
            return 0

        vector_store = self.get_vector_store()
        vector_store.add_texts(
            texts=texts,
            metadatas=metadatas,
            ids=ids,
        )

        return len(texts)

    # 向量相似度检索
    def similarity_search(
        self,
        query: str, # 用户提问文本，用于向量化检索
        knowledge_base_id: int,
        k: int = 3, # 期望返回多少条相关 chunk
    ) -> list[dict[str, Any]]:
        vector_store = self.get_vector_store()

        results = vector_store.similarity_search(
            query=query,
            k=k,
            filter={"knowledge_base_id": knowledge_base_id},
        )

        return [
            {
                "content": document.page_content,
                "source": document.metadata.get("source", ""),
                "document_id": document.metadata.get("document_id"),
            }
            for document in results
        ]

    def delete_document(self, document_id: int) -> int:
        vector_store = self.get_vector_store()
        result = vector_store.get(
            where={"document_id": document_id}
        )
        ids = result.get("ids", [])

        if ids:
            vector_store.delete(ids=ids)

        return len(ids)


vector_store_manager = VectorStoreManager()
