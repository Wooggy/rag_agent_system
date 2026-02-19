from langchain_core.language_models import BaseChatModel
from langchain_ollama import ChatOllama

from app.llm.base import BaseLLMClient
from app.settings import Settings, get_settings


class OllamaClient(BaseLLMClient):
    """LLM клиент Ollama"""

    def __init__(self, settings: Settings | None = None):
        self._settings = settings or get_settings()
        self._llm = ChatOllama(
            base_url=self._settings.OLLAMA_URL,
            model=self._settings.OLLAMA_MODEL,
        )

    @property
    def llm(self) -> BaseChatModel:
        return self._llm
