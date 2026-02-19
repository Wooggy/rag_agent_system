from pydantic import BaseModel


class SearchRequest(BaseModel):
    query: str
    module_id: str | None = None
    folder_id: str | None = None
    limit: int = 10


class SearchResult(BaseModel):
    chunk_id: str
    document_id: str
    content: str
    relevance_score: float


class SearchResponse(BaseModel):
    results: list[SearchResult]
    query: str
