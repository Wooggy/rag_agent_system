from functools import lru_cache

from dotenv import load_dotenv
from pydantic_settings import BaseSettings

load_dotenv()


class EmbedderSettings(BaseSettings):
    """Настройки Embedder"""

    EMBEDDER_MODEL: str = "ai-forever/FRIDA"
    EMBEDDER_DEVICE: str = "cpu"


class RerankerSettings(BaseSettings):
    """Настройки Reranker"""

    RERANKER_MODEL: str = "DiTy/cross-encoder-russian-msmarco"
    RERANKER_DEVICE: str = "cpu"


class Settings(
    EmbedderSettings,
    RerankerSettings,
):
    """Настройки inference сервиса"""

    API_TITLE: str = "Inference Service"
    API_VERSION: str = "0.1.0"


@lru_cache
def get_settings() -> Settings:
    """Получить кэшированный экземпляр настроек"""
    return Settings()
