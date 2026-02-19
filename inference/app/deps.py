from app.services.embedder import EmbedderService
from app.services.reranker import RerankerService

_embedder: EmbedderService | None = None
_reranker: RerankerService | None = None


def init_services() -> None:
    """Инициализация сервисов при старте приложения."""
    global _embedder, _reranker
    _embedder = EmbedderService()
    _reranker = RerankerService()


def get_embedder() -> EmbedderService:
    assert _embedder is not None, "EmbedderService not initialized"
    return _embedder


def get_reranker() -> RerankerService:
    assert _reranker is not None, "RerankerService not initialized"
    return _reranker
