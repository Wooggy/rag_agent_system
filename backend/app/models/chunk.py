import enum
import uuid

from sqlalchemy import Enum, ForeignKey, Integer, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, pk_uuid, created_at


class ChunkType(str, enum.Enum):
    PARENT = "parent"
    CHILD = "child"


class Chunk(Base):
    """Чанк — фрагмент документа для векторного поиска."""

    __tablename__ = "chunks"

    id: Mapped[pk_uuid]
    document_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("documents.id", ondelete="CASCADE"),
        index=True,
    )
    parent_chunk_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("chunks.id", ondelete="CASCADE"),
        nullable=True,
        index=True,
    )
    content: Mapped[str] = mapped_column(Text)
    chunk_type: Mapped[ChunkType] = mapped_column(Enum(ChunkType))
    chunk_order: Mapped[int] = mapped_column(Integer)
    qdrant_id: Mapped[str | None] = mapped_column(
        nullable=True,
        unique=True,
        index=True,
    )
    created_at: Mapped[created_at]

    document: Mapped["Document"] = relationship(back_populates="chunks")
    parent: Mapped["Chunk | None"] = relationship(
        back_populates="children",
        remote_side="Chunk.id",
    )
    children: Mapped[list["Chunk"]] = relationship(back_populates="parent")
