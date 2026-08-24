from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship

from ..database import Base


class Document(Base):
    __tablename__ = "documents"

    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String(200))
    file_path = Column(String(500))
    file_type = Column(String(20))
    knowledge_base_id = Column(Integer, ForeignKey("knowledge_bases.id"))
    status = Column(String(20), default="uploading")
    content = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(
    DateTime(timezone=True),server_default=func.now(),onupdate=func.now(),)

    knowledge_base = relationship("KnowledgeBase", back_populates="documents")
