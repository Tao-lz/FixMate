from datetime import date, datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict


DocumentCategory = Literal[
    "operation_manual",
    "troubleshooting",
    "fault_code",
    "maintenance_sop",
    "parts_catalog",
    "safety_notice",
    "service_bulletin",
    "other",
]


class DocumentResponse(BaseModel):
    id: int
    filename: str
    file_path: str
    file_type: str
    knowledge_base_id: int
    status: str

    doc_category: DocumentCategory
    version_label: str
    effective_date: date | None
    is_active: bool

    created_at: datetime
    updated_at: datetime | None

    model_config = ConfigDict(from_attributes=True)


class DocumentContextResponse(BaseModel):
    id: int
    filename: str
    content: str

    model_config = ConfigDict(from_attributes=True)
