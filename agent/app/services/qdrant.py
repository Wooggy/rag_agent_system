import uuid

from qdrant_client import AsyncQdrantClient
from qdrant_client.models import (
    Distance,
    PointStruct,
    VectorParams,
    Filter,
    FieldCondition,
    MatchValue,
)

from app.settings import Settings, get_settings


class QdrantService:
    """Клиент для работы с Qdrant — upsert, delete, search."""

    COLLECTION_NAME = "rag_chunks"
    VECTOR_SIZE = 1536  # ai-forever/FRIDA dimension

    def __init__(self, settings: Settings | None = None):
        self._settings = settings or get_settings()
        self._client = AsyncQdrantClient(url=self._settings.QDRANT_URL)

    async def ensure_collection(self) -> None:
        """Создать коллекцию если не существует."""
        collections = await self._client.get_collections()
        names = [c.name for c in collections.collections]

        if self.COLLECTION_NAME not in names:
            await self._client.create_collection(
                collection_name=self.COLLECTION_NAME,
                vectors_config=VectorParams(
                    size=self.VECTOR_SIZE,
                    distance=Distance.COSINE,
                ),
            )

    async def upsert(
        self,
        vectors: list[list[float]],
        payloads: list[dict],
    ) -> list[str]:
        """Вставить/обновить точки. Возвращает список qdrant_id."""
        await self.ensure_collection()

        points = []
        qdrant_ids = []
        for vector, payload in zip(vectors, payloads):
            point_id = str(uuid.uuid4())
            qdrant_ids.append(point_id)
            points.append(PointStruct(
                id=point_id,
                vector=vector,
                payload=payload,
            ))

        await self._client.upsert(
            collection_name=self.COLLECTION_NAME,
            points=points,
        )
        return qdrant_ids

    async def search(
        self,
        query_vector: list[float],
        limit: int = 10,
        module_id: str | None = None,
        folder_id: str | None = None,
    ) -> list[dict]:
        """Поиск ближайших векторов с фильтрацией."""
        conditions = []
        if module_id:
            conditions.append(
                FieldCondition(key="module_id", match=MatchValue(value=module_id))
            )
        if folder_id:
            conditions.append(
                FieldCondition(key="folder_id", match=MatchValue(value=folder_id))
            )

        query_filter = Filter(must=conditions) if conditions else None

        results = await self._client.query_points(
            collection_name=self.COLLECTION_NAME,
            query=query_vector,
            limit=limit,
            query_filter=query_filter,
            with_payload=True,
        )

        return [
            {
                "qdrant_id": str(point.id),
                "score": point.score,
                **point.payload,
            }
            for point in results.points
        ]

    async def delete_by_document(self, document_id: str) -> None:
        """Удалить все точки документа."""
        await self._client.delete(
            collection_name=self.COLLECTION_NAME,
            points_selector=Filter(
                must=[
                    FieldCondition(
                        key="document_id",
                        match=MatchValue(value=document_id),
                    )
                ]
            ),
        )
