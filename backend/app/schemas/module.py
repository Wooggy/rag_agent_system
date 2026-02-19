import uuid
from datetime import datetime

from pydantic import BaseModel


class ModuleCreate(BaseModel):
    name: str
    description: str | None = None


class ModuleUpdate(BaseModel):
    name: str | None = None
    description: str | None = None


class ModuleRead(BaseModel):
    id: uuid.UUID
    name: str
    description: str | None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class ModuleWithStats(ModuleRead):
    folders_count: int = 0
    documents_count: int = 0
