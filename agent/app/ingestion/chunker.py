from dataclasses import dataclass

from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter

from app.settings import Settings, get_settings

# Markdown-aware separators (от крупных к мелким)
MARKDOWN_SEPARATORS = [
    "\n---\n",   # page breaks
    "\n## ",     # h2
    "\n### ",    # h3
    "\n#### ",   # h4
    "\n\n",      # paragraphs
    "\n",        # lines
    ". ",        # sentences
    " ",         # words
]


@dataclass
class ChunkPair:
    """Пара parent-child чанков."""
    parent_content: str
    parent_order: int
    children: list[str]


class SmartChunker:
    """Smart chunking с parent-child стратегией.

    Parent chunks: большие фрагменты (~1500 символов) — возвращаются как контекст.
    Child chunks: маленькие фрагменты (~300 символов) — используются для поиска.
    При retrieval: ищем по child, возвращаем parent.
    """

    def __init__(self, settings: Settings | None = None):
        self._settings = settings or get_settings()
        self._parent_splitter = RecursiveCharacterTextSplitter(
            chunk_size=self._settings.PARENT_CHUNK_SIZE,
            chunk_overlap=self._settings.CHUNK_OVERLAP,
            separators=MARKDOWN_SEPARATORS,
        )
        self._child_splitter = RecursiveCharacterTextSplitter(
            chunk_size=self._settings.CHILD_CHUNK_SIZE,
            chunk_overlap=self._settings.CHUNK_OVERLAP,
            separators=MARKDOWN_SEPARATORS,
        )

    def chunk(self, documents: list[Document]) -> list[ChunkPair]:
        """Разбить документы на parent-child чанки."""
        # Объединяем все страницы/секции в один текст
        full_text = "\n\n".join(doc.page_content for doc in documents if doc.page_content.strip())

        if not full_text.strip():
            return []

        # Разбиваем на parent chunks
        parent_docs = self._parent_splitter.create_documents([full_text])

        pairs: list[ChunkPair] = []
        for i, parent_doc in enumerate(parent_docs):
            # Разбиваем каждый parent на child chunks
            child_docs = self._child_splitter.create_documents([parent_doc.page_content])
            children = [child.page_content for child in child_docs]

            pairs.append(ChunkPair(
                parent_content=parent_doc.page_content,
                parent_order=i,
                children=children,
            ))

        return pairs
