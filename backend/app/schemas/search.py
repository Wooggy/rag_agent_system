import uuid

from pydantic import BaseModel


class SearchRequest(BaseModel):
    query: str
    module_id: uuid.UUID | None = None
    folder_id: uuid.UUID | None = None
    limit: int = 10


class SearchResult(BaseModel):
    chunk_id: uuid.UUID
    document_id: uuid.UUID
    document_name: str
    content: str
    relevance_score: float

    model_config = {"from_attributes": True}


class SearchResponse(BaseModel):
    results: list[SearchResult]
    query: str
