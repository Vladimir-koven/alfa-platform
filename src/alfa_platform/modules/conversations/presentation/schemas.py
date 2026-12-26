from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from alfa_platform.modules.conversations.domain.entities import ConversationStatus


class ConversationCreateRequest(BaseModel):
    title: str | None = Field(default=None, max_length=200)


class ConversationRenameRequest(BaseModel):
    title: str = Field(min_length=1, max_length=200)


class ConversationResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    title: str | None
    status: ConversationStatus
    created_at: datetime
    updated_at: datetime
