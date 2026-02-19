import logging

import httpx

from app.db.session import sync_session_factory
from app.models.chunk import Chunk, ChunkType
from app.models.document import Document, DocumentStatus
from app.settings import get_settings
from app.worker.celery_app import celery_app

logger = logging.getLogger(__name__)


@celery_app.task(bind=True, max_retries=2, default_retry_delay=30)
def process_document(self, document_id: str) -> dict:
    """Вызвать Agent /ingest и сохранить чанки в БД.

    Flow:
        UPLOADED → PROCESSING → Agent /ingest → save chunks → COMPLETED
        При ошибке → FAILED + error_message
    """
    settings = get_settings()

    with sync_session_factory() as session:
        document = session.get(Document, document_id)
        if not document:
            logger.error("Document %s not found", document_id)
            return {"status": "error", "detail": "Document not found"}

        # PROCESSING
        document.status = DocumentStatus.PROCESSING
        session.commit()

        try:
            # Вызов Agent /ingest
            response = httpx.post(
                f"{settings.AGENT_URL}/ingest",
                json={
                    "file_path": document.file_path,
                    "document_id": str(document.id),
                    "module_id": str(document.module_id),
                    "folder_id": str(document.folder_id) if document.folder_id else None,
                },
                timeout=300.0,
            )
            response.raise_for_status()
            result = response.json()

            # Сохранить чанки в БД
            for chunk_data in result["chunks"]:
                chunk = Chunk(
                    document_id=document.id,
                    content="",  # контент хранится в Qdrant
                    chunk_type=ChunkType(chunk_data["chunk_type"].upper()),
                    qdrant_id=chunk_data["qdrant_id"],
                )
                if chunk_data.get("parent_chunk_id"):
                    # parent_chunk_id из Agent — это логический ID, не DB ID
                    # Связь parent/child через qdrant payload
                    pass
                session.add(chunk)

            document.status = DocumentStatus.COMPLETED
            session.commit()

            logger.info(
                "Document %s processed: %d chunks",
                document_id, result["total_chunks"],
            )
            return {
                "status": "completed",
                "document_id": document_id,
                "total_chunks": result["total_chunks"],
            }

        except httpx.HTTPStatusError as e:
            session.rollback()
            document.status = DocumentStatus.FAILED
            document.error_message = f"Agent error: {e.response.status_code} — {e.response.text[:500]}"
            session.commit()
            logger.error("Agent error for %s: %s", document_id, e)
            raise self.retry(exc=e)

        except Exception as e:
            session.rollback()
            document.status = DocumentStatus.FAILED
            document.error_message = str(e)[:2000]
            session.commit()
            logger.error("Failed to process %s: %s", document_id, e)
            raise self.retry(exc=e)
