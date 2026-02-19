from fastapi import APIRouter, Depends

from app.deps import get_embedder
from app.schemas.embeddings import EmbeddingRequest, EmbeddingResponse, EmbeddingData
from app.services.embedder import EmbedderService

router = APIRouter(prefix="/v1", tags=["embeddings"])


@router.post("/embeddings", response_model=EmbeddingResponse)
async def create_embeddings(
    request: EmbeddingRequest,
    embedder: EmbedderService = Depends(get_embedder),
):
    embeddings = embedder.embed(request.input)

    return EmbeddingResponse(
        data=[
            EmbeddingData(index=i, embedding=emb)
            for i, emb in enumerate(embeddings)
        ],
        model=embedder.model_name,
    )
