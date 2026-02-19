import uuid
from datetime import datetime

from pydantic import BaseModel

from app.models.chunk import ChunkType


class ChunkRead(BaseModel):
    id: uuid.UUID
    document_id: uuid.UUID
    parent_chunk_id: uuid.UUID | None
    content: str
    chunk_type: ChunkType
    chunk_order: int
    qdrant_id: str | None
    created_at: datetime

    model_config = {"from_attributes": True}
