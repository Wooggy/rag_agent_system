from functools import lru_cache

from dotenv import load_dotenv
from pydantic_settings import BaseSettings

load_dotenv()


class OllamaSettings(BaseSettings):
    """Настройки Ollama"""

    OLLAMA_URL: str = "http://ollama:11434"
    OLLAMA_MODEL: str = "qwen3:8b"


class QdrantSettings(BaseSettings):
    """Настройки Qdrant"""

    QDRANT_URL: str = "http://qdrant:6333"


class InferenceSettings(BaseSettings):
    """Настройки подключения к Inference сервису"""

    INFERENCE_URL: str = "http://inference:8002"


class RAGSettings(BaseSettings):
    """Настройки RAG pipeline"""

    RAG_SEARCH_LIMIT: int = 5
    MAX_CHUNK_LENGTH: int = 2000
    MIN_RELEVANCE_SCORE: float = 0.3


class ChunkingSettings(BaseSettings):
    """Настройки chunking"""

    PARENT_CHUNK_SIZE: int = 1500
    CHILD_CHUNK_SIZE: int = 300
    CHUNK_OVERLAP: int = 50


class Settings(
    OllamaSettings,
    QdrantSettings,
    InferenceSettings,
    RAGSettings,
    ChunkingSettings,
):
    """Настройки agent сервиса"""

    API_TITLE: str = "RAG Agent"
    API_VERSION: str = "0.1.0"


@lru_cache
def get_settings() -> Settings:
    """Получить кэшированный экземпляр настроек"""
    return Settings()
