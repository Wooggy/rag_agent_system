from sentence_transformers import SentenceTransformer

from app.services.base import BaseModelService


class EmbedderService(BaseModelService):
    """Сервис генерации эмбеддингов."""

    @property
    def model_name(self) -> str:
        return self._settings.EMBEDDER_MODEL

    @property
    def device(self) -> str:
        return self._settings.EMBEDDER_DEVICE

    def _create_model(self) -> SentenceTransformer:
        return SentenceTransformer(self.model_name, device=self.device)

    def embed(self, texts: list[str]) -> list[list[float]]:
        """Генерация эмбеддингов для списка текстов."""
        embeddings = self.model.encode(texts, normalize_embeddings=True)
        return [emb.tolist() for emb in embeddings]
