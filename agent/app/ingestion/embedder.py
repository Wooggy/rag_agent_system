import httpx

from app.settings import Settings, get_settings


class EmbedderClient:
    """Клиент для вызова inference-сервиса (embeddings)."""

    def __init__(self, settings: Settings | None = None):
        self._settings = settings or get_settings()

    async def embed(self, texts: list[str]) -> list[list[float]]:
        """Получить эмбеддинги для списка текстов."""
        async with httpx.AsyncClient(timeout=120.0) as client:
            response = await client.post(
                f"{self._settings.INFERENCE_URL}/v1/embeddings",
                json={"input": texts},
            )
            response.raise_for_status()
            data = response.json()["data"]
            return [item["embedding"] for item in data]

    async def embed_single(self, text: str) -> list[float]:
        """Получить эмбеддинг для одного текста."""
        result = await self.embed([text])
        return result[0]
