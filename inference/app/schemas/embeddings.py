from pydantic import BaseModel


class EmbeddingRequest(BaseModel):
    input: list[str]


class EmbeddingData(BaseModel):
    index: int
    embedding: list[float]


class EmbeddingResponse(BaseModel):
    data: list[EmbeddingData]
    model: str
