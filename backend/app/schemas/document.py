import uuid
from datetime import datetime

from pydantic import BaseModel

from app.models.document import DocumentStatus


class DocumentCreate(BaseModel):
    module_id: uuid.UUID
    folder_id: uuid.UUID | None = None


class DocumentRead(BaseModel):
    id: uuid.UUID
    module_id: uuid.UUID
    folder_id: uuid.UUID | None
    filename: str
    status: DocumentStatus
    is_active: bool
    error_message: str | None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class DocumentWithStats(DocumentRead):
    chunks_count: int = 0
