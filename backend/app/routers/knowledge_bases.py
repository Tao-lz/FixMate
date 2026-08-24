from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from ..database import get_db
from ..models.user import User
from ..schemas.knowledge_base import KnowledgeBaseCreate, KnowledgeBaseUpdate, KnowledgeBaseResponse
from ..schemas.user import UserResponse
from ..services.auth_service import get_current_user
from ..services.knowledge_base_service import (
    get_knowledge_bases,
    get_knowledge_base,
    create_knowledge_base,
    update_knowledge_base,
    delete_knowledge_base
)
from ..services.auth_service import get_current_user
from ..services import knowledge_base_service

router = APIRouter()

# 获取知识库列表
@router.get("",response_model=list[KnowledgeBaseResponse])
def list_knowledge_bases(db:Session = Depends(get_db),current_user:User = Depends(get_current_user)):
    return knowledge_base_service.get_knowledge_bases(db,current_user.id)

# 获取单个知识库详情
@router.get("/{kb_id}",response_model=KnowledgeBaseResponse)
def get_knowledge_base(kb_id:int,db:Session = Depends(get_db),current_user:User = Depends(get_current_user)):
    return knowledge_base_service.get_knowledge_base(db,kb_id,current_user.id)

# 创建知识库
@router.post("",response_model=KnowledgeBaseResponse)
def create_knowledge_base(kb_data:KnowledgeBaseCreate,db:Session = Depends(get_db),current_user:User = Depends(get_current_user)):
    return knowledge_base_service.create_knowledge_base(db,current_user.id,kb_data)

# 更新知识库
@router.put("/{kb_id}",response_model=KnowledgeBaseResponse)
def update_knowledge_base(kb_id:int,kb_data:KnowledgeBaseUpdate,db:Session = Depends(get_db),current_user:User = Depends(get_current_user)):
    return knowledge_base_service.update_knowledge_base(db,kb_id,current_user.id,kb_data)

# 删除知识库
@router.delete("/{kb_id}")
def delete_knowledge_base(kb_id:int,db:Session = Depends(get_db),current_user:User = Depends(get_current_user)):
    return knowledge_base_service.delete_knowledge_base(db,kb_id,current_user.id)