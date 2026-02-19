import uuid

import httpx
from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.deps import get_session
from app.models.document import Document
from app.schemas.search import SearchRequest, SearchResponse, SearchResult
from app.settings import get_settings

router = APIRouter(prefix="/search", tags=["search"])


@router.post("/", response_model=SearchResponse)
async def search(
    request: SearchRequest,
    session: AsyncSession = Depends(get_session),
):
    """Прямой поиск по базе знаний без LLM.

    Вызывает Agent /search, обогащает результаты именами документов из БД.
    """
    settings = get_settings()

    async with httpx.AsyncClient(timeout=120.0) as client:
        response = await client.post(
            f"{settings.AGENT_URL}/search",
            json={
                "query": request.query,
                "module_id": str(request.module_id) if request.module_id else None,
                "folder_id": str(request.folder_id) if request.folder_id else None,
                "limit": request.limit,
            },
        )
        response.raise_for_status()
        agent_data = response.json()

    # Получить имена документов из БД
    doc_ids = {uuid.UUID(r["document_id"]) for r in agent_data["results"]}
    if doc_ids:
        stmt = select(Document.id, Document.filename).where(Document.id.in_(doc_ids))
        rows = await session.execute(stmt)
        doc_names = {row.id: row.filename for row in rows}
    else:
        doc_names = {}

    results = [
        SearchResult(
            chunk_id=uuid.UUID(r["chunk_id"]),
            document_id=uuid.UUID(r["document_id"]),
            document_name=doc_names.get(uuid.UUID(r["document_id"]), "unknown"),
            content=r["content"],
            relevance_score=r["relevance_score"],
        )
        for r in agent_data["results"]
    ]

    return SearchResponse(results=results, query=agent_data["query"])
