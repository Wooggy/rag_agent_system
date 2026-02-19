import uuid

from sqlalchemy import func, select

from app.models.document import Document
from app.models.folder import Folder
from app.repositories.base import BaseRepository


class FolderRepository(BaseRepository[Folder]):

    model = Folder

    async def get_tree_by_module(self, module_id: uuid.UUID) -> list[dict]:
        """Получить все папки модуля с количеством документов."""
        stmt = (
            select(
                Folder,
                func.count(Document.id).label("documents_count"),
            )
            .outerjoin(Document, Document.folder_id == Folder.id)
            .where(Folder.module_id == module_id)
            .group_by(Folder.id)
            .order_by(Folder.name)
        )
        result = await self.session.execute(stmt)
        return [
            {
                "folder": row[0],
                "documents_count": row[1],
            }
            for row in result.all()
        ]

    async def get_by_module(self, module_id: uuid.UUID) -> list[Folder]:
        stmt = (
            select(Folder)
            .where(Folder.module_id == module_id)
            .order_by(Folder.name)
        )
        return await self.get_all(stmt)
