import uuid
from datetime import datetime

from pydantic import BaseModel


class FolderCreate(BaseModel):
    module_id: uuid.UUID
    parent_folder_id: uuid.UUID | None = None
    name: str


class FolderUpdate(BaseModel):
    name: str | None = None


class FolderRead(BaseModel):
    id: uuid.UUID
    module_id: uuid.UUID
    parent_folder_id: uuid.UUID | None
    name: str
    is_active: bool
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class FolderTree(FolderRead):
    children: list["FolderTree"] = []
    documents_count: int = 0
