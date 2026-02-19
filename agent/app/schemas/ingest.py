from pydantic import BaseModel


class IngestRequest(BaseModel):
    file_path: str
    document_id: str
    module_id: str
    folder_id: str | None = None


class ChunkResult(BaseModel):
    chunk_id: str
    qdrant_id: str
    chunk_type: str
    parent_chunk_id: str | None = None


class IngestResponse(BaseModel):
    document_id: str
    total_chunks: int
    parent_chunks: int
    child_chunks: int
    chunks: list[ChunkResult]
