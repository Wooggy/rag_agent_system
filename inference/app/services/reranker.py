from sentence_transformers import CrossEncoder

from app.services.base import BaseModelService


class RerankerService(BaseModelService):
    """Сервис ранжирования документов по релевантности."""

    @property
    def model_name(self) -> str:
        return self._settings.RERANKER_MODEL

    @property
    def device(self) -> str:
        return self._settings.RERANKER_DEVICE

    def _create_model(self) -> CrossEncoder:
        return CrossEncoder(self.model_name, device=self.device)

    def rerank(
        self, query: str, documents: list[str], top_n: int | None = None,
    ) -> list[tuple[int, float]]:
        """Ранжирование документов. Возвращает [(index, score), ...] отсортированные по score."""
        pairs = [[query, doc] for doc in documents]
        scores = self.model.predict(pairs)

        results = sorted(
            enumerate(float(s) for s in scores),
            key=lambda x: x[1],
            reverse=True,
        )

        if top_n:
            results = results[:top_n]

        return results
