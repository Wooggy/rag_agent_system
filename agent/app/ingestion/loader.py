from pathlib import Path

from langchain_community.document_loaders import (
    Docx2txtLoader,
    PyPDFLoader,
    TextLoader,
)
from langchain_core.documents import Document


LOADER_MAP: dict[str, type] = {
    ".pdf": PyPDFLoader,
    ".txt": TextLoader,
    ".md": TextLoader,
    ".docx": Docx2txtLoader,
    ".doc": Docx2txtLoader,
}

SUPPORTED_EXTENSIONS = set(LOADER_MAP.keys())


class DocumentLoader:
    """Загрузка и парсинг документов различных форматов."""

    def load(self, file_path: str) -> list[Document]:
        """Загрузить документ и вернуть список LangChain Documents."""
        path = Path(file_path)

        if path.suffix.lower() not in SUPPORTED_EXTENSIONS:
            raise ValueError(
                f"Unsupported file format: {path.suffix}. "
                f"Supported: {', '.join(SUPPORTED_EXTENSIONS)}"
            )

        loader_cls = LOADER_MAP[path.suffix.lower()]
        loader = loader_cls(str(path))
        return loader.load()
