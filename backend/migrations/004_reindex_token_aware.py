import argparse
from pathlib import Path
import sys


ROOT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT_DIR))

from app.database import SessionLocal  # noqa: E402
from app.models.document import Document  # noqa: E402
from app.rag.chunking import (  # noqa: E402
    count_tokens,
    split_document_content,
)
from app.rag.vector_store import vector_store_manager  # noqa: E402


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="使用 token-aware 分块重建全部文档向量",
    )
    parser.add_argument(
        "--apply",
        action="store_true",
        help="实际删除旧向量并重新索引",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    tokenizer = vector_store_manager.get_embedding_tokenizer()

    with SessionLocal() as db:
        documents = (
            db.query(Document)
            .filter(Document.knowledge_base_id.is_not(None))
            .order_by(Document.id)
            .all()
        )

    rows = []
    total_chunks = 0
    max_chunk_tokens = 0

    for document in documents:
        content = (document.content or "").strip()
        if not content:
            continue

        chunks = split_document_content(
            content=content,
            document_title=document.filename,
            tokenizer=tokenizer,
        )
        token_counts = [
            count_tokens(tokenizer, chunk.text)
            for chunk in chunks
        ]
        total_chunks += len(chunks)
        if token_counts:
            max_chunk_tokens = max(
                max_chunk_tokens,
                max(token_counts),
            )

        rows.append(
            (
                document.id,
                document.knowledge_base_id,
                document.filename,
                len(chunks),
                max(token_counts) if token_counts else 0,
            )
        )

    print(f"待重建文档: {len(rows)}")
    print(f"新分块总数: {total_chunks}")
    print(f"最大分块 tokens: {max_chunk_tokens}")
    for row in rows:
        print(
            f"doc={row[0]} kb={row[1]} chunks={row[3]} "
            f"max_tokens={row[4]} file={row[2]}"
        )

    if not args.apply:
        print("当前为预检查，未修改向量库。增加 --apply 后执行重建。")
        return

    vector_store = vector_store_manager.get_vector_store()
    existing = vector_store.get(include=[])
    existing_ids = existing.get("ids") or []

    for start in range(0, len(existing_ids), 500):
        vector_store.delete(
            ids=existing_ids[start : start + 500]
        )

    payload = [
        {
            "id": document.id,
            "filename": document.filename,
            "knowledge_base_id": document.knowledge_base_id,
            "content": document.content,
            "doc_category": document.doc_category,
            "version_label": document.version_label,
            "is_active": document.is_active,
        }
        for document in documents
        if (document.content or "").strip()
    ]

    chunk_count = vector_store_manager.add_documents(payload)

    with SessionLocal() as db:
        db.query(Document).filter(
            Document.knowledge_base_id.is_not(None),
            Document.content.is_not(None),
        ).update(
            {Document.status: "vectorized"},
            synchronize_session=False,
        )
        db.commit()

    print(f"已删除旧向量: {len(existing_ids)}")
    print(f"已写入新向量: {chunk_count}")
    print("重建完成")


if __name__ == "__main__":
    main()
