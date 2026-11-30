from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


LifecycleStatus = Literal["draft", "active", "archived"]


class KnowledgeBaseCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    description: str = Field(default="", max_length=2000)

    equipment_name: str = Field(default="", max_length=100)
    equipment_model: str = Field(
        default="未标注",
        max_length=100,
    )
    firmware_version: str = Field(
        default="未标注",
        max_length=50,
    )
    manual_revision: str = Field(
        default="未标注",
        max_length=50,
    )
    lifecycle_status: LifecycleStatus = "active"


class KnowledgeBaseUpdate(BaseModel):
    name: str | None = Field(
        default=None,
        min_length=1,
        max_length=100,
    )
    description: str | None = Field(
        default=None,
        max_length=2000,
    )

    equipment_name: str | None = Field(
        default=None,
        max_length=100,
    )
    equipment_model: str | None = Field(
        default=None,
        max_length=100,
    )
    firmware_version: str | None = Field(
        default=None,
        max_length=50,
    )
    manual_revision: str | None = Field(
        default=None,
        max_length=50,
    )
    lifecycle_status: LifecycleStatus | None = None


class KnowledgeBaseResponse(BaseModel):
    id: int
    name: str
    description: str

    equipment_name: str
    equipment_model: str
    firmware_version: str
    manual_revision: str
    lifecycle_status: LifecycleStatus

    user_id: int
    created_at: datetime
    updated_at: datetime | None

    model_config = ConfigDict(from_attributes=True)
