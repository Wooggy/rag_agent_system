from pydantic import BaseModel


class QueryRequest(BaseModel):
    query: str
    module_id: str | None = None
    folder_id: str | None = None


class SourceInfo(BaseModel):
    chunk_id: str
    document_id: str
    content: str
    relevance_score: float


class QueryResponse(BaseModel):
    answer: str
    sources: list[SourceInfo]
    query: str
    retries: int
