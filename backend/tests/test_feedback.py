from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app import models
from app.models.conversation import Conversation
from app.models.knowledge_base import KnowledgeBase
from app.models.message import Message
from app.models.user import User
from app.schemas.message import MessageFeedbackCreate
from app.services.message_service import upsert_message_feedback


def test_feedback_is_upserted_per_message():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    models.Base.metadata.create_all(bind=engine)
    db = sessionmaker(bind=engine)()

    try:
        user = User(
            username="feedback-user",
            email="feedback@example.com",
            password_hash="not-used",
        )
        db.add(user)
        db.flush()
        kb = KnowledgeBase(
            name="资料库",
            description="",
            equipment_name="设备",
            equipment_model="X200-A",
            firmware_version="v2.3",
            manual_revision="Rev.C",
            lifecycle_status="active",
            user_id=user.id,
        )
        db.add(kb)
        db.flush()
        conversation = Conversation(
            title="故障",
            user_id=user.id,
            knowledge_base_id=kb.id,
        )
        db.add(conversation)
        db.flush()
        message = Message(
            conversation_id=conversation.id,
            role="assistant",
            content="请更换传感器。",
            sources=[],
        )
        db.add(message)
        db.commit()
        db.refresh(message)

        first = upsert_message_feedback(
            db,
            message.id,
            user.id,
            MessageFeedbackCreate(
                rating="unhelpful",
                reason="unsafe",
                comment="缺少断电步骤",
            ),
        )
        second = upsert_message_feedback(
            db,
            message.id,
            user.id,
            MessageFeedbackCreate(
                rating="helpful",
                reason=None,
                comment=None,
            ),
        )

        assert first.id == second.id
        assert second.rating == "helpful"
        assert second.reason is None
        assert db.query(
            models.MessageFeedback
        ).count() == 1
    finally:
        db.close()
        engine.dispose()
