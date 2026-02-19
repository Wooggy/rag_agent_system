import httpx

from app.services.qdrant import QdrantService
from app.settings import Settings, get_settings


class HybridRetriever:
    """Retriever с поиском по Qdrant + reranking через inference."""

    def __init__(self, settings: Settings | None = None):
        self._settings = settings or get_settings()
        self._qdrant = QdrantService(settings)

    async def _embed_query(self, query: str) -> list[float]:
        async with httpx.AsyncClient(timeout=120.0) as client:
            response = await client.post(
                f"{self._settings.INFERENCE_URL}/v1/embeddings",
                json={"input": [query]},
            )
            response.raise_for_status()
            return response.json()["data"][0]["embedding"]

    async def _rerank(
        self, query: str, documents: list[str], top_n: int,
    ) -> list[dict]:
        async with httpx.AsyncClient(timeout=120.0) as client:
            response = await client.post(
                f"{self._settings.INFERENCE_URL}/v1/rerank",
                json={"query": query, "documents": documents, "top_n": top_n},
            )
            response.raise_for_status()
            return response.json()["results"]

    async def retrieve(
        self,
        query: str,
        module_id: str | None = None,
        folder_id: str | None = None,
        limit: int | None = None,
    ) -> list[dict]:
        """Поиск: embed query → Qdrant search → rerank → вернуть top results.

        Ищем по child chunks, возвращаем parent content.
        """
        limit = limit or self._settings.RAG_SEARCH_LIMIT

        # 1. Embed query
        query_vector = await self._embed_query(query)

        # 2. Qdrant search (достаём больше для reranking)
        qdrant_results = await self._qdrant.search(
            query_vector=query_vector,
            limit=limit * 3,
            module_id=module_id,
            folder_id=folder_id,
        )

        if not qdrant_results:
            return []

        # 3. Rerank
        documents = [r["content"] for r in qdrant_results]
        reranked = await self._rerank(query, documents, top_n=limit)

        # 4. Собираем результаты с rerank score
        results = []
        for item in reranked:
            idx = item["index"]
            result = qdrant_results[idx].copy()
            result["relevance_score"] = item["relevance_score"]
            results.append(result)

        return results
