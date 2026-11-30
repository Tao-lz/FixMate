from sqlalchemy import (
    Column,
    DateTime,
    ForeignKey,
    Integer,
    String,
    Text,
)
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from ..database import Base


class KnowledgeBase(Base):
    __tablename__ = "knowledge_bases"

    id = Column(Integer, primary_key=True, index=True)

    # 页面展示名称，例如“X200-A 售后资料库”
    name = Column(String(100), nullable=False, index=True)

    # 设备业务字段
    equipment_name = Column(
        String(100),
        nullable=False,
        default="",
        index=True,
    )
    equipment_model = Column(
        String(100),
        nullable=False,
        default="未标注",
        index=True,
    )
    firmware_version = Column(
        String(50),
        nullable=False,
        default="未标注",
    )
    manual_revision = Column(
        String(50),
        nullable=False,
        default="未标注",
    )

    # draft / active / archived
    lifecycle_status = Column(
        String(20),
        nullable=False,
        default="active",
        index=True,
    )

    # 适用设备范围、禁用场景和资料说明
    description = Column(
        Text,
        nullable=False,
        default="",
    )

    user_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=False,
    )
    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
    )
    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
    )

    user = relationship(
        "User",
        back_populates="knowledge_bases",
    )
    documents = relationship(
        "Document",
        back_populates="knowledge_base",
        cascade="all, delete-orphan",
    )
    conversations = relationship(
        "Conversation",
        back_populates="knowledge_base",
        cascade="all, delete-orphan",
    )

