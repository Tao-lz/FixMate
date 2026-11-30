import logging
from datetime import date
from pathlib import Path
from uuid import uuid4

from fastapi import HTTPException, UploadFile, status
from sqlalchemy.orm import Session

from ..models.document import Document
from ..models.knowledge_base import KnowledgeBase
from ..rag.vector_store import vector_store_manager
from ..schemas.document import DocumentCategory
from ..settings import settings
from ..utils.file_parser import get_file_type, parse_file


logger = logging.getLogger(__name__)

MAX_FILE_SIZE = 10 * 1024 * 1024
READ_CHUNK_SIZE = 1024 * 1024


def get_owned_knowledge_base(
    db: Session,
    kb_id: int,
    user_id: int,
) -> KnowledgeBase:
    knowledge_base = (
        db.query(KnowledgeBase)
        .filter(KnowledgeBase.id == kb_id)
        .first()
    )

    if not knowledge_base:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="知识库不存在",
        )

    if knowledge_base.user_id != user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="无权访问此知识库",
        )

    return knowledge_base


def save_upload_file(
    upload_file: UploadFile,
    target_path: Path,
) -> None:
    total_size = 0

    try:
        with target_path.open("wb") as target:
            while chunk := upload_file.file.read(READ_CHUNK_SIZE):
                total_size += len(chunk)

                if total_size > MAX_FILE_SIZE:
                    raise HTTPException(
                        status_code=(
                            status.HTTP_413_REQUEST_ENTITY_TOO_LARGE
                        ),
                        detail="文件大小不能超过 10MB",
                    )

                target.write(chunk)
    except Exception:
        target_path.unlink(missing_ok=True)
        raise


def get_documents(
    db: Session,
    kb_id: int,
    user_id: int,
):
    get_owned_knowledge_base(db, kb_id, user_id)

    return (
        db.query(Document)
        .filter(Document.knowledge_base_id == kb_id)
        .order_by(Document.created_at.desc())
        .all()
    )

def get_document_content(
    db:Session,
    doc_id:int,
    user_id:int,
) -> Document:
    document = (db.query(Document).filter(Document.id == doc_id).first())
    if not document:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="文档不存在",
        )
    get_owned_knowledge_base(db, document.knowledge_base_id, user_id)
    return document





def upload_document(
    db: Session,
    kb_id: int,
    user_id: int,
    file: UploadFile,
    doc_category: DocumentCategory = "other",
    version_label: str = "",
    effective_date: date | None = None,
    is_active: bool = True,
):
    get_owned_knowledge_base(db, kb_id, user_id)

    original_filename = Path(file.filename or "").name
    file_type = get_file_type(original_filename)

    if not original_filename or not file_type:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="仅支持 PDF、DOCX、TXT 和 Markdown 文件",
        )

    upload_dir = Path(settings.UPLOAD_DIR) / str(kb_id)
    upload_dir.mkdir(parents=True, exist_ok=True)

    suffix = Path(original_filename).suffix.lower()
    file_path = upload_dir / f"{uuid4().hex}{suffix}"

    save_upload_file(file, file_path)

    content = parse_file(str(file_path), file_type)

    if not content or not content.strip():
        file_path.unlink(missing_ok=True)
        raise HTTPException(
            status_code=status.
            HTTP_422_UNPROCESSABLE_CONTENT,
            detail="文件中没有可解析的文本内容",
        )

    new_document = Document(
        filename=original_filename,
        file_path=str(file_path),
        file_type=file_type,
        knowledge_base_id=kb_id,
        status="processing",
        doc_category=doc_category,
        version_label=version_label.strip(),
        effective_date=effective_date,
        is_active=is_active,
        content=content,
    )

    try:
        db.add(new_document)
        db.commit()
        db.refresh(new_document)
    except Exception:
        db.rollback()
        file_path.unlink(missing_ok=True)
        raise

    try:
        chunk_count = vector_store_manager.add_documents([
            {
                "id": new_document.id,
                "filename": new_document.filename,
                "knowledge_base_id": kb_id,
                "content": content,
                "doc_category": new_document.doc_category,
                "version_label": new_document.version_label,
                "is_active": new_document.is_active,
            }
        ])

        if chunk_count == 0:
            raise RuntimeError("文档没有生成有效文本分块")

        new_document.status = "vectorized"
        db.commit()
        db.refresh(new_document)
    except Exception as exc:
        logger.exception(
            "文档 %s 向量化失败",
            new_document.id,
        )
        new_document.status = "failed"
        db.commit()

        raise HTTPException(
            status_code=status.
            HTTP_500_INTERNAL_SERVER_ERROR,
            detail="文档向量化失败，请稍后重试",
        ) from exc

    return new_document


def delete_document(
    db: Session,
    doc_id: int,
    user_id: int,
):
    document = (
        db.query(Document)
        .filter(Document.id == doc_id)
        .first()
    )

    if not document:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="文档不存在",
        )

    get_owned_knowledge_base(
        db,
        document.knowledge_base_id,
        user_id,
    )

    try:
        vector_store_manager.delete_document(document.id)
    except Exception as exc:
        logger.exception(
            "文档 %s 的向量删除失败",
            document.id,
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="文档向量删除失败",
        ) from exc

    Path(document.file_path).unlink(missing_ok=True)

    db.delete(document)
    db.commit()

    return {"message": "文档已删除"}
