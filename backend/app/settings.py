from functools import lru_cache

from dotenv import load_dotenv
from pydantic_settings import BaseSettings

load_dotenv()


class PostgresSettings(BaseSettings):
    """Настройки PostgreSQL"""

    POSTGRES_USER: str = "rag_user"
    POSTGRES_PASSWORD: str = "rag_password"
    POSTGRES_DB: str = "rag_agent"
    POSTGRES_HOST: str = "postgres"
    POSTGRES_PORT: int = 5432

    @property
    def database_url(self) -> str:
        return f"postgresql+asyncpg://{self.POSTGRES_USER}:{self.POSTGRES_PASSWORD}@{self.POSTGRES_HOST}:{self.POSTGRES_PORT}/{self.POSTGRES_DB}"

    @property
    def database_url_sync(self) -> str:
        return f"postgresql+psycopg2://{self.POSTGRES_USER}:{self.POSTGRES_PASSWORD}@{self.POSTGRES_HOST}:{self.POSTGRES_PORT}/{self.POSTGRES_DB}"


class RedisSettings(BaseSettings):
    """Настройки Redis"""

    REDIS_HOST: str = "redis"
    REDIS_PORT: int = 6379

    @property
    def redis_url(self) -> str:
        return f"redis://{self.REDIS_HOST}:{self.REDIS_PORT}/0"


class StorageSettings(BaseSettings):
    """Настройки файлового хранилища"""

    STORAGE_PATH: str = "/storage"


class AgentSettings(BaseSettings):
    """Настройки подключения к Agent сервису"""

    AGENT_URL: str = "http://agent:8001"


class CORSSettings(BaseSettings):
    """Настройки CORS"""

    CORS_ALLOW_HEADERS: list[str] = ["*"]
    CORS_ALLOW_METHODS: list[str] = ["*"]
    CORS_ALLOW_ORIGINS: list[str] = ["*"]


class Settings(
    PostgresSettings,
    RedisSettings,
    StorageSettings,
    AgentSettings,
    CORSSettings,
):
    """Настройки backend сервиса"""

    API_TITLE: str = "RAG Backend"
    API_VERSION: str = "0.1.0"


@lru_cache
def get_settings() -> Settings:
    """Получить кэшированный экземпляр настроек"""
    return Settings()
