from fastapi import APIRouter, Depends

from app.deps import get_reranker
from app.schemas.rerank import RerankRequest, RerankResponse, RerankResult
from app.services.reranker import RerankerService

router = APIRouter(prefix="/v1", tags=["rerank"])


@router.post("/rerank", response_model=RerankResponse)
async def rerank(
    request: RerankRequest,
    reranker: RerankerService = Depends(get_reranker),
):
    results = reranker.rerank(request.query, request.documents, request.top_n)

    return RerankResponse(
        results=[
            RerankResult(index=idx, relevance_score=score)
            for idx, score in results
        ],
        model=reranker.model_name,
    )
