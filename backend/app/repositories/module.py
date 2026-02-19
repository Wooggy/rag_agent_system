from sqlalchemy import func, select

from app.models.document import Document
from app.models.folder import Folder
from app.models.module import Module
from app.repositories.base import BaseRepository


class ModuleRepository(BaseRepository[Module]):

    model = Module

    async def get_all_with_stats(self) -> list[dict]:
        stmt = (
            select(
                Module,
                func.count(func.distinct(Folder.id)).label("folders_count"),
                func.count(func.distinct(Document.id)).label("documents_count"),
            )
            .outerjoin(Folder, Folder.module_id == Module.id)
            .outerjoin(Document, Document.module_id == Module.id)
            .group_by(Module.id)
            .order_by(Module.created_at.desc())
        )
        result = await self.session.execute(stmt)
        return [
            {
                "module": row[0],
                "folders_count": row[1],
                "documents_count": row[2],
            }
            for row in result.all()
        ]

    async def get_with_stats(self, module_id) -> dict | None:
        stmt = (
            select(
                Module,
                func.count(func.distinct(Folder.id)).label("folders_count"),
                func.count(func.distinct(Document.id)).label("documents_count"),
            )
            .outerjoin(Folder, Folder.module_id == Module.id)
            .outerjoin(Document, Document.module_id == Module.id)
            .where(Module.id == module_id)
            .group_by(Module.id)
        )
        result = await self.session.execute(stmt)
        row = result.one_or_none()
        if not row:
            return None
        return {
            "module": row[0],
            "folders_count": row[1],
            "documents_count": row[2],
        }
