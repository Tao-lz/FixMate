from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from ..database import get_db
from ..models.user import User
from ..schemas.conversation import ConversationCreate, ConversationUpdate, ConversationResponse
from ..services.auth_service import get_current_user
from ..services.conversation_service import (
    get_conversations,
    get_conversation,
    create_conversation,
    update_conversation,
    delete_conversation
)

router = APIRouter()

# 获取所有对话
@router.get("",response_model=list[ConversationResponse])
def list_conversations(
    db:Session = Depends(get_db),
    current_user:User = Depends(get_current_user)
):
    return get_conversations(db,current_user.id)

# 获取指定对话
@router.get("/{conv_id}", response_model=ConversationResponse)
def get_conversation_route(
    conv_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return get_conversation(db, conv_id, current_user.id)

# 创建新对话
@router.post("", response_model=ConversationResponse)
def create_conversation_route(
    conv_data: ConversationCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return create_conversation(db, current_user.id, conv_data)

# 更新对话
@router.put("/{conv_id}", response_model=ConversationResponse)
def update_conversation_route(
    conv_id: int,
    conv_data: ConversationUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return update_conversation(db, conv_id, current_user.id, conv_data)

# 删除对话
@router.delete("/{conv_id}")
def delete_conversation_route(
    conv_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return delete_conversation(db, conv_id, current_user.id)