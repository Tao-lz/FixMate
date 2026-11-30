import json

from fastapi import APIRouter, Depends, Query
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from ..database import get_db
from ..models.user import User
from ..schemas.message import (
    FeedbackIssueResponse,
    MessageCreate,
    MessageFeedbackCreate,
    MessageFeedbackResponse,
    MessageResponse,
)
from ..services.auth_service import get_current_user
from ..services.message_service import (
    delete_message_feedback,
    get_feedback_issues,
    get_messages,
    send_message,
    send_message_stream,
    upsert_message_feedback,
)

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


@router.put(
    "/messages/{message_id}/feedback",
    response_model=MessageFeedbackResponse,
)
def upsert_message_feedback_route(
    message_id: int,
    feedback_data: MessageFeedbackCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return upsert_message_feedback(
        db,
        message_id,
        current_user.id,
        feedback_data,
    )


@router.delete("/messages/{message_id}/feedback")
def delete_message_feedback_route(
    message_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    delete_message_feedback(
        db,
        message_id,
        current_user.id,
    )
    return {"message": "反馈已撤销"}


@router.get(
    "/knowledge-bases/{kb_id}/feedback-issues",
    response_model=list[FeedbackIssueResponse],
)
def list_feedback_issues(
    kb_id: int,
    limit: int = Query(default=50, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return get_feedback_issues(
        db,
        kb_id,
        current_user.id,
        limit,
    )
