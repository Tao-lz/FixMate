from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from datetime import datetime, timezone

from ..models.conversation import Conversation
from ..models.knowledge_base import KnowledgeBase
from ..schemas.conversation import ConversationCreate, ConversationUpdate

# 获取用户对话列表
def get_conversations(db:Session,user_id:int):
    return db.query(Conversation).filter(Conversation.user_id == user_id).order_by(Conversation.updated_at.desc()).all()

# 获取对话详情
def get_conversation(db: Session, conv_id: int, user_id: int):
    conv = db.query(Conversation).filter(Conversation.id == conv_id).first()
    if not conv:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="对话不存在")
    if conv.user_id != user_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="无权访问")
    return conv

# 创建对话
def create_conversation(db: Session, user_id: int, conv_data: ConversationCreate):
    kb = db.query(KnowledgeBase).filter(KnowledgeBase.id == conv_data.knowledge_base_id).first()
    if not kb:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="知识库不存在")
    if kb.user_id != user_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="无权访问此知识库")
    new_conv = Conversation(
        title=conv_data.title,
        user_id=user_id,
        knowledge_base_id=conv_data.knowledge_base_id,
        updated_at=datetime.now(timezone.utc),
    )
    db.add(new_conv)
    db.commit()
    db.refresh(new_conv)
    return new_conv

# 更新对话
def update_conversation(db: Session, conv_id: int, user_id: int, conv_data: ConversationUpdate):
    conv = get_conversation(db, conv_id, user_id)
    
    if conv_data.title is not None:
        conv.title = conv_data.title
        conv.updated_at = datetime.now(timezone.utc)
    
    db.commit()
    db.refresh(conv)
    return conv

# 删除对话
def delete_conversation(db: Session, conv_id: int, user_id: int):
    conv = get_conversation(db, conv_id, user_id)
    db.delete(conv)
    db.commit()
    return {"message": "对话已删除"}