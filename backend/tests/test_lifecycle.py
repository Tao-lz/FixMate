from pathlib import Path

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app import models
from app.models.conversation import Conversation
from app.models.document import Document
from app.models.knowledge_base import KnowledgeBase
from app.models.message import Message
from app.models.user import User
from app.services import knowledge_base_service


@pytest.fixture()
def db():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    models.Base.metadata.create_all(bind=engine)
    session_factory = sessionmaker(bind=engine)
    session = session_factory()
    try:
        yield session
    finally:
        session.close()
        engine.dispose()


def test_delete_knowledge_base_removes_children_vectors_and_file(
    db,
    tmp_path,
    monkeypatch,
):
    user = User(
        username="lifecycle-user",
        email="lifecycle@example.com",
        password_hash="not-used",
    )
    db.add(user)
    db.flush()

    kb = KnowledgeBase(
        name="X200-A 售后资料库",
        description="lifecycle test",
        equipment_name="高压清洗机",
        equipment_model="X200-A",
        firmware_version="v2.3",
        manual_revision="Rev.C",
        lifecycle_status="active",
        user_id=user.id,
    )
    db.add(kb)
    db.flush()

    file_path = Path(tmp_path) / "manual.txt"
    file_path.write_text("test", encoding="utf-8")
    document = Document(
        filename="manual.txt",
        file_path=str(file_path),
        file_type="txt",
        knowledge_base_id=kb.id,
        status="vectorized",
        content="E101 压力传感器异常。",
        doc_category="fault_code",
        version_label="Rev.C",
        is_active=True,
    )
    db.add(document)
    db.flush()

    conversation = Conversation(
        title="E101",
        user_id=user.id,
        knowledge_base_id=kb.id,
    )
    db.add(conversation)
    db.flush()
    db.add(
        Message(
            conversation_id=conversation.id,
            role="user",
            content="E101 怎么处理？",
            sources=[],
        )
    )
    db.commit()

    calls = []

    def fake_delete(knowledge_base_id):
        calls.append(knowledge_base_id)
        return 3

    monkeypatch.setattr(
        knowledge_base_service
        .vector_store_manager,
        "delete_knowledge_base",
        fake_delete,
    )

    result = knowledge_base_service.delete_knowledge_base(
        db,
        kb.id,
        user.id,
    )

    assert calls == [kb.id]
    assert result["deleted_documents"] == 1
    assert db.query(KnowledgeBase).count() == 0
    assert db.query(Document).count() == 0
    assert db.query(Conversation).count() == 0
    assert db.query(Message).count() == 0
    assert not file_path.exists()
