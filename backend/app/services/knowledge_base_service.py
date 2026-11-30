from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from datetime import datetime, timezone
import logging
from pathlib import Path

from ..models.knowledge_base import KnowledgeBase
from ..models.document import Document
from ..rag.vector_store import vector_store_manager
from ..schemas.knowledge_base import KnowledgeBaseCreate, KnowledgeBaseUpdate


logger = logging.getLogger(__name__)


def clean_text(value: str, fallback: str = "") -> str:
    return value.strip() or fallback


# 获取用户所有知识库
def get_knowledge_bases(db:Session,user_id:int):
    return db.query(KnowledgeBase).filter(KnowledgeBase.user_id == user_id).all()

# 获取知识库详情
def get_knowledge_base(db:Session,kb_id:int,user_id:int):
    kb = db.query(KnowledgeBase).filter(KnowledgeBase.id == kb_id).first()
    if not kb:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail="知识库不存在")
    if kb.user_id != user_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,detail="没有权限访问该知识库")
    return kb

# 创建知识库
def create_knowledge_base(db:Session,user_id:int,kb:KnowledgeBaseCreate):
    name = clean_text(kb.name)
    new_kb = KnowledgeBase(
        name=name,
        description=kb.description,
        equipment_name=clean_text(
            kb.equipment_name,
            name,
        ),
        equipment_model=clean_text(
            kb.equipment_model,
            "未标注",
        ),
        firmware_version=clean_text(
            kb.firmware_version,
            "未标注",
        ),
        manual_revision=clean_text(
            kb.manual_revision,
            "未标注",
        ),
        lifecycle_status=kb.lifecycle_status,
        user_id=user_id,
        updated_at=datetime.now(timezone.utc),
    )
    db.add(new_kb)
    db.commit()
    db.refresh(new_kb)
    return new_kb

# 更新知识库
def update_knowledge_base(db:Session,kb_id:int,user_id:int,kb_data:KnowledgeBaseUpdate):
    kb = get_knowledge_base(db,kb_id,user_id)
    update_data = kb_data.model_dump(exclude_unset=True)

    for key,value in update_data.items():
        if value is None:
            continue
        if isinstance(value, str):
            value = value.strip()
        setattr(kb,key,value)

    kb.updated_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(kb)
    return kb

# 删除知识库
def delete_knowledge_base(db:Session,kb_id:int,user_id:int):
    kb = get_knowledge_base(db,kb_id,user_id)
    documents = (
        db.query(Document)
        .filter(Document.knowledge_base_id == kb_id)
        .all()
    )

    try:
        vector_store_manager.delete_knowledge_base(kb_id)
    except Exception as exc:
        logger.exception(
            "知识库 %s 的向量删除失败",
            kb_id,
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="知识库向量删除失败",
        ) from exc

    db.delete(kb)
    db.commit()

    for document in documents:
        if not document.file_path:
            continue
        try:
            Path(document.file_path).unlink(missing_ok=True)
        except OSError:
            logger.warning(
                "文件删除失败: %s",
                document.file_path,
                exc_info=True,
            )

    return {
        "message": "知识库删除成功",
        "deleted_documents": len(documents),
    }
