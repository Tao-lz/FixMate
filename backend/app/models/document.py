from sqlalchemy import (
    Boolean,
    Column,
    Date,
    DateTime,
    ForeignKey,
    Integer,
    String,
    Text,
)
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from ..database import Base


class Document(Base):
    __tablename__ = "documents"

    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String(200), nullable=False)
    file_path = Column(String(500), nullable=False)
    file_type = Column(String(20), nullable=False)

    knowledge_base_id = Column(
        Integer,
        ForeignKey("knowledge_bases.id"),
        nullable=False,
    )

    # processing / vectorized / failed
    status = Column(
        String(20),
        nullable=False,
        default="processing",
    )

    # 售后资料类型
    doc_category = Column(
        String(30),
        nullable=False,
        default="other",
        index=True,
    )

    # 资料自身版本，例如“Rev.C”“2026-03”
    version_label = Column(
        String(50),
        nullable=False,
        default="",
    )

    # 服务公告或资料生效日期
    effective_date = Column(Date, nullable=True)

    # 是否为当前有效资料
    is_active = Column(
        Boolean,
        nullable=False,
        default=True,
    )

    content = Column(Text)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
    )
    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
    )

    knowledge_base = relationship(
        "KnowledgeBase",
        back_populates="documents",
    )
