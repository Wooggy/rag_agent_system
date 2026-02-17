from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    ollama_url: str = "http://ollama:11434"
    ollama_model: str = "qwen3:8b"
    qdrant_url: str = "http://qdrant:6333"

    class Config:
        env_file = ".env"


settings = Settings()
