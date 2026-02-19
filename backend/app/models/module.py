from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, pk_uuid, created_at, updated_at


class Module(Base):
    """Модуль — база знаний."""

    __tablename__ = "modules"

    id: Mapped[pk_uuid]
    name: Mapped[str] = mapped_column(String(255), index=True)
    description: Mapped[str | None] = mapped_column(String(1000), nullable=True)
    created_at: Mapped[created_at]
    updated_at: Mapped[updated_at]

    folders: Mapped[list["Folder"]] = relationship(
        back_populates="module",
        cascade="all, delete-orphan",
    )
    documents: Mapped[list["Document"]] = relationship(
        back_populates="module",
        cascade="all, delete-orphan",
    )
