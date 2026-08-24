from typing import Literal

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    field_validator,
)

from datetime import datetime


class SourceReference(BaseModel):
    content: str
    source: str
    document_id: int | None = None


class MessageCreate(BaseModel):
    content: str = Field(
        min_length=1,
        max_length=4000,
    )

    @field_validator("content")
    @classmethod
    def validate_content(cls, value: str) -> str:
        value = value.strip()

        if not value:
            raise ValueError("消息内容不能为空")

        return value


class MessageResponse(BaseModel):
    id: int
    conversation_id: int
    role: Literal["user", "assistant"]
    content: str
    sources: list[SourceReference] = Field(
        default_factory=list
    )
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)

    @field_validator("sources", mode="before")
    @classmethod
    def normalize_sources(cls, value):
        return value or []


class MessageStreamResponse(BaseModel):
    content: str
    sources: list[SourceReference] = Field(
        default_factory=list
    )
    finish: bool = False