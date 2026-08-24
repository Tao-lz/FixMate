from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from datetime import datetime, timezone
from ..models.knowledge_base import KnowledgeBase
from ..schemas.knowledge_base import KnowledgeBaseCreate, KnowledgeBaseUpdate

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
    new_kb = KnowledgeBase(
        name=kb.name,
        description=kb.description,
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
    # 把pydantic模型转换为字典
    update_data = kb_data.model_dump(exclude_unset=True)# 只保留前端实际传了的字段，没传的字段全部剔除
    # 更新数据库中的字段
    for key,value in update_data.items():
        setattr(kb,key,value) # 动态给 ORM 对象 kb 的对应字段赋值,等价于 kb.key = value
        kb.updated_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(kb)
    return kb

# 删除知识库
def delete_knowledge_base(db:Session,kb_id:int,user_id:int):
    kb = get_knowledge_base(db,kb_id,user_id)
    db.delete(kb)
    db.commit()
    return {"message": "知识库删除成功"}
