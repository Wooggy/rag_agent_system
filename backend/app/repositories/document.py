import uuid

from sqlalchemy import func, select

from app.models.chunk import Chunk
from app.models.document import Document
from app.repositories.base import BaseRepository


class DocumentRepository(BaseRepository[Document]):

    model = Document

    async def get_by_folder(self, folder_id: uuid.UUID) -> list[Document]:
        stmt = (
            select(Document)
            .where(Document.folder_id == folder_id)
            .order_by(Document.created_at.desc())
        )
        return await self.get_all(stmt)

    async def get_by_module_root(self, module_id: uuid.UUID) -> list[Document]:
        """Документы модуля без папки (корневой уровень)."""
        stmt = (
            select(Document)
            .where(Document.module_id == module_id, Document.folder_id.is_(None))
            .order_by(Document.created_at.desc())
        )
        return await self.get_all(stmt)

    async def get_with_stats(self, document_id: uuid.UUID) -> dict | None:
        stmt = (
            select(
                Document,
                func.count(Chunk.id).label("chunks_count"),
            )
            .outerjoin(Chunk, Chunk.document_id == Document.id)
            .where(Document.id == document_id)
            .group_by(Document.id)
        )
        result = await self.session.execute(stmt)
        row = result.one_or_none()
        if not row:
            return None
        return {
            "document": row[0],
            "chunks_count": row[1],
        }
