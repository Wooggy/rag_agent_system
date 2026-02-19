from typing import TypedDict


class RAGState(TypedDict):
    """State для LangGraph RAG графа."""

    query: str
    module_id: str | None
    folder_id: str | None
    documents: list[dict]
    relevant: bool
    answer: str
    retries: int
