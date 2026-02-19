from abc import ABC, abstractmethod

from langchain_core.language_models import BaseChatModel
from langchain_core.messages import HumanMessage, SystemMessage, BaseMessage


class BaseLLMClient(ABC):
    """Базовый класс для LLM клиентов."""

    @property
    @abstractmethod
    def llm(self) -> BaseChatModel:
        """LangChain LLM для использования в графах и цепочках."""
        ...

    def _build_messages(self, prompt: str, system: str | None = None) -> list[BaseMessage]:
        messages: list[BaseMessage] = []
        if system:
            messages.append(SystemMessage(content=system))
        messages.append(HumanMessage(content=prompt))
        return messages

    async def generate(self, prompt: str, system: str | None = None) -> str:
        """Генерация ответа (non-streaming)."""
        messages = self._build_messages(prompt, system)
        response = await self.llm.ainvoke(messages)
        return str(response.content)

    async def generate_stream(self, prompt: str, system: str | None = None):
        """Генерация ответа (streaming). Yields chunks."""
        messages = self._build_messages(prompt, system)
        async for chunk in self.llm.astream(messages):
            if chunk.content:
                yield str(chunk.content)
