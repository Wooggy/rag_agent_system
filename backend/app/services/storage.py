import shutil
import uuid
from pathlib import Path

from app.settings import Settings, get_settings


class StorageService:
    """Сервис файлового хранилища."""

    def __init__(self, settings: Settings | None = None):
        self._settings = settings or get_settings()
        self._base_path = Path(self._settings.STORAGE_PATH)

    def _document_dir(self, document_id: uuid.UUID) -> Path:
        return self._base_path / "documents" / str(document_id)

    async def save_document(self, document_id: uuid.UUID, filename: str, content: bytes) -> str:
        """Сохранить файл документа. Возвращает путь."""
        doc_dir = self._document_dir(document_id)
        doc_dir.mkdir(parents=True, exist_ok=True)

        suffix = Path(filename).suffix
        file_path = doc_dir / f"original{suffix}"
        file_path.write_bytes(content)
        return str(file_path)

    async def save_markdown(self, document_id: uuid.UUID, markdown: str) -> str:
        """Сохранить извлечённый markdown."""
        doc_dir = self._document_dir(document_id)
        doc_dir.mkdir(parents=True, exist_ok=True)

        file_path = doc_dir / "content.md"
        file_path.write_text(markdown, encoding="utf-8")
        return str(file_path)

    async def get_markdown(self, document_id: uuid.UUID) -> str | None:
        """Прочитать markdown документа."""
        file_path = self._document_dir(document_id) / "content.md"
        if not file_path.exists():
            return None
        return file_path.read_text(encoding="utf-8")

    async def get_document_path(self, document_id: uuid.UUID) -> Path | None:
        """Получить путь к оригинальному файлу."""
        doc_dir = self._document_dir(document_id)
        if not doc_dir.exists():
            return None
        for f in doc_dir.iterdir():
            if f.stem == "original":
                return f
        return None

    async def delete_document(self, document_id: uuid.UUID) -> None:
        """Удалить все файлы документа."""
        doc_dir = self._document_dir(document_id)
        if doc_dir.exists():
            shutil.rmtree(doc_dir)
