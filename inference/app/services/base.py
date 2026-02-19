from abc import ABC, abstractmethod
from typing import Any

from app.settings import Settings, get_settings


class BaseModelService(ABC):
    """Базовый класс для inference-сервисов с lazy-загрузкой моделей."""

    def __init__(self, settings: Settings | None = None):
        self._settings = settings or get_settings()
        self._model: Any = None

    @property
    @abstractmethod
    def model_name(self) -> str:
        """Имя модели."""
        ...

    @property
    @abstractmethod
    def device(self) -> str:
        """Устройство для инференса."""
        ...

    @abstractmethod
    def _create_model(self) -> Any:
        """Создание экземпляра модели. Вызывается один раз при первом обращении."""
        ...

    @property
    def model(self) -> Any:
        """Lazy-загрузка модели."""
        if self._model is None:
            self._model = self._create_model()
        return self._model
