from typing import Literal

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    field_validator,
    model_validator,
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


FeedbackRating = Literal["helpful", "unhelpful"]
FeedbackReason = Literal[
    "incorrect",
    "wrong_citation",
    "missing_info",
    "unsafe",
    "unclear",
    "other",
]


class MessageFeedbackCreate(BaseModel):
    rating: FeedbackRating
    reason: FeedbackReason | None = None
    comment: str | None = Field(
        default=None,
        max_length=1000,
    )

    @field_validator("comment")
    @classmethod
    def normalize_comment(cls, value):
        if value is None:
            return None
        value = value.strip()
        return value or None

    @model_validator(mode="after")
    def validate_reason(self):
        if self.rating == "unhelpful" and self.reason is None:
            raise ValueError("负面反馈必须选择原因")
        if self.rating == "helpful":
            self.reason = None
        return self


class MessageFeedbackResponse(BaseModel):
    id: int
    message_id: int
    user_id: int
    rating: FeedbackRating
    reason: FeedbackReason | None
    comment: str | None
    created_at: datetime
    updated_at: datetime | None

    model_config = ConfigDict(from_attributes=True)


class MessageResponse(BaseModel):
    id: int
    conversation_id: int
    role: Literal["user", "assistant"]
    content: str
    sources: list[SourceReference] = Field(
        default_factory=list
    )
    feedback: MessageFeedbackResponse | None = None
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


class FeedbackIssueResponse(BaseModel):
    feedback_id: int
    message_id: int
    conversation_id: int
    conversation_title: str
    question: str
    answer: str
    reason: FeedbackReason | None
    comment: str | None
    sources: list[SourceReference] = Field(
        default_factory=list
    )
    created_at: datetime
