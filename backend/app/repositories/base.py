import uuid
from abc import ABC
from typing import Generic, TypeVar

from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.base import Base

T = TypeVar("T", bound=Base)


class BaseRepository(ABC, Generic[T]):
    """Базовый репозиторий с общими CRUD операциями."""

    model: type[T]

    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_by_id(self, entity_id: uuid.UUID) -> T | None:
        return await self.session.get(self.model, entity_id)

    async def get_all(self, statement) -> list[T]:
        result = await self.session.execute(statement)
        return list(result.scalars().all())

    async def get_one_or_none(self, statement) -> T | None:
        result = await self.session.execute(statement)
        return result.scalars().one_or_none()

    async def get_scalar(self, statement):
        result = await self.session.execute(statement)
        return result.scalar()

    async def add(self, entity: T) -> T:
        self.session.add(entity)
        await self.session.flush()
        await self.session.refresh(entity)
        return entity

    async def delete(self, entity_id: uuid.UUID) -> None:
        stmt = delete(self.model).where(self.model.id == entity_id)
        await self.session.execute(stmt)

    async def list_all(self) -> list[T]:
        stmt = select(self.model)
        return await self.get_all(stmt)
