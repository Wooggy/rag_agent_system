import uuid
from datetime import datetime

from pydantic import BaseModel

from app.models.chat import MessageRole


class ChatMessageCreate(BaseModel):
    module_id: uuid.UUID | None = None
    session_id: str
    role: MessageRole
    content: str
    sources: list | None = None


class ChatMessageRead(BaseModel):
    id: uuid.UUID
    module_id: uuid.UUID | None
    session_id: str
    role: MessageRole
    content: str
    sources: list | None
    created_at: datetime

    model_config = {"from_attributes": True}
