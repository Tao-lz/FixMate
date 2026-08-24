import json
from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from ..database import get_db
from ..models.user import User
from ..schemas.message import MessageCreate, MessageResponse
from ..services.auth_service import get_current_user
from ..services.message_service import get_messages, send_message, send_message_stream

router = APIRouter()

# 获取对话消息
@router.get("/conversations/{conv_id}/messages", response_model=list[MessageResponse])
def list_messages(
    conv_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return get_messages(db, conv_id, current_user.id)

# 发送消息
@router.post("/conversations/{conv_id}/messages", response_model=MessageResponse)
def send_message_route(
    conv_id: int,
    msg_data: MessageCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return send_message(db, conv_id, current_user.id, msg_data)

# 发送消息流
@router.post("/conversations/{conv_id}/messages/stream")
def send_message_stream_route(
    conv_id: int,
    msg_data: MessageCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    def generate():
        for chunk in send_message_stream(db, conv_id, current_user.id, msg_data):
            yield f"data: {json.dumps(chunk, ensure_ascii=False)}\n\n"
        yield "data: [DONE]\n\n"
    
    return StreamingResponse(generate(), media_type="text/event-stream")