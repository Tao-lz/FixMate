from collections.abc import Iterator
from datetime import datetime, timezone

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from ..models.conversation import Conversation
from ..models.message import Message
from ..models.message_feedback import MessageFeedback
from ..rag import query_with_rag, query_with_rag_stream
from ..schemas.message import MessageCreate, MessageFeedbackCreate
from .knowledge_base_service import get_knowledge_base


def get_owned_conversation(
    db: Session,
    conv_id: int,
    user_id: int,
) -> Conversation:
    conversation = (
        db.query(Conversation)
        .filter(Conversation.id == conv_id)
        .first()
    )

    if not conversation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="对话不存在",
        )

    if conversation.user_id != user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="无权访问此对话",
        )

    return conversation


def get_messages(
    db: Session,
    conv_id: int,
    user_id: int,
):
    get_owned_conversation(db, conv_id, user_id)

    return (
        db.query(Message)
        .filter(Message.conversation_id == conv_id)
        .order_by(Message.created_at.asc(), Message.id.asc())
        .all()
    )


def get_messages_for_rag(
    db: Session,
    conv_id: int,
    limit: int = 10,
) -> list[dict]:
    messages = (
        db.query(Message)
        .filter(Message.conversation_id == conv_id)
        .order_by(Message.created_at.desc(), Message.id.desc())
        .limit(limit)
        .all()
    )

    messages.reverse()

    return [
        {
            "role": message.role,
            "content": message.content,
        }
        for message in messages
        if message.role in {"user", "assistant"}
    ]


def get_owned_assistant_message(
    db: Session,
    message_id: int,
    user_id: int,
) -> Message:
    message = (
        db.query(Message)
        .filter(Message.id == message_id)
        .first()
    )

    if not message:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="消息不存在",
        )

    conversation = get_owned_conversation(
        db,
        message.conversation_id,
        user_id,
    )

    if message.role != "assistant":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="只能评价助手回答",
        )

    if conversation.user_id != user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="无权评价此回答",
        )

    return message


def upsert_message_feedback(
    db: Session,
    message_id: int,
    user_id: int,
    data: MessageFeedbackCreate,
) -> MessageFeedback:
    message = get_owned_assistant_message(
        db,
        message_id,
        user_id,
    )

    feedback = (
        db.query(MessageFeedback)
        .filter(MessageFeedback.message_id == message.id)
        .first()
    )

    if feedback is None:
        feedback = MessageFeedback(
            message_id=message.id,
            user_id=user_id,
        )
        db.add(feedback)

    feedback.rating = data.rating
    feedback.reason = data.reason
    feedback.comment = data.comment
    feedback.updated_at = datetime.now(timezone.utc)

    db.commit()
    db.refresh(feedback)
    return feedback


def delete_message_feedback(
    db: Session,
    message_id: int,
    user_id: int,
) -> None:
    message = get_owned_assistant_message(
        db,
        message_id,
        user_id,
    )

    feedback = (
        db.query(MessageFeedback)
        .filter(MessageFeedback.message_id == message.id)
        .first()
    )

    if feedback is not None:
        db.delete(feedback)
        db.commit()


def get_feedback_issues(
    db: Session,
    kb_id: int,
    user_id: int,
    limit: int = 50,
) -> list[dict]:
    get_knowledge_base(db, kb_id, user_id)

    rows = (
        db.query(MessageFeedback, Message, Conversation)
        .join(
            Message,
            Message.id == MessageFeedback.message_id,
        )
        .join(
            Conversation,
            Conversation.id == Message.conversation_id,
        )
        .filter(
            Conversation.knowledge_base_id == kb_id,
            Conversation.user_id == user_id,
            MessageFeedback.rating == "unhelpful",
        )
        .order_by(
            MessageFeedback.updated_at.desc(),
            MessageFeedback.id.desc(),
        )
        .limit(limit)
        .all()
    )

    issues: list[dict] = []

    for feedback, message, conversation in rows:
        question = (
            db.query(Message)
            .filter(
                Message.conversation_id == message.conversation_id,
                Message.role == "user",
                Message.id < message.id,
            )
            .order_by(Message.id.desc())
            .first()
        )

        issues.append(
            {
                "feedback_id": feedback.id,
                "message_id": message.id,
                "conversation_id": conversation.id,
                "conversation_title": conversation.title,
                "question": question.content if question else "",
                "answer": message.content,
                "reason": feedback.reason,
                "comment": feedback.comment,
                "sources": message.sources or [],
                "created_at": feedback.created_at,
            }
        )

    return issues


def save_user_message(
    db: Session,
    conversation: Conversation,
    content: str,
) -> None:
    user_message = Message(
        conversation_id=conversation.id,
        role="user",
        content=content,
        sources=[],
    )

    conversation.updated_at = datetime.now(timezone.utc)
    db.add(user_message)
    db.commit()


def save_assistant_message(
    db: Session,
    conversation: Conversation,
    content: str,
    sources: list[dict],
) -> Message:
    assistant_message = Message(
        conversation_id=conversation.id,
        role="assistant",
        content=content,
        sources=sources,
    )

    conversation.updated_at = datetime.now(timezone.utc)
    db.add(assistant_message)
    db.commit()
    db.refresh(assistant_message)

    return assistant_message


def send_message(
    db: Session,
    conv_id: int,
    user_id: int,
    msg_data: MessageCreate,
) -> Message:
    conversation = get_owned_conversation(
        db, conv_id, user_id
    )

    # 必须在保存本次问题之前读取历史，避免问题重复出现。
    history = get_messages_for_rag(db, conv_id)

    save_user_message(
        db,
        conversation,
        msg_data.content,
    )

    result = query_with_rag(
        question=msg_data.content,
        knowledge_base_id=conversation.knowledge_base_id,
        history=history,
    )

    return save_assistant_message(
        db,
        conversation,
        result["content"],
        result["sources"],
    )


def send_message_stream(
    db: Session,
    conv_id: int,
    user_id: int,
    msg_data: MessageCreate,
) -> Iterator[dict]:
    conversation = get_owned_conversation(
        db, conv_id, user_id
    )

    # 同样在保存当前问题前获取历史。
    history = get_messages_for_rag(db, conv_id)

    save_user_message(
        db,
        conversation,
        msg_data.content,
    )

    full_content = ""
    sources: list[dict] = []

    for chunk in query_with_rag_stream(
        question=msg_data.content,
        knowledge_base_id=conversation.knowledge_base_id,
        history=history,
    ):
        full_content += chunk["content"]

        if chunk["sources"]:
            sources = chunk["sources"]

        yield chunk

    save_assistant_message(
        db,
        conversation,
        full_content,
        sources,
    )
