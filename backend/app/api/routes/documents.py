import uuid

from fastapi import APIRouter, Depends, HTTPException, UploadFile
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.deps import get_session
from app.models.document import Document, DocumentStatus
from app.repositories.document import DocumentRepository
from app.schemas.document import DocumentRead, DocumentWithStats
from app.services.storage import StorageService
from app.worker.tasks import process_document

router = APIRouter(prefix="/documents", tags=["documents"])


def get_repo(session: AsyncSession = Depends(get_session)) -> DocumentRepository:
    return DocumentRepository(session)


@router.get("/", response_model=list[DocumentRead])
async def list_documents(
    folder_id: uuid.UUID | None = None,
    module_id: uuid.UUID | None = None,
    repo: DocumentRepository = Depends(get_repo),
):
    if folder_id:
        return await repo.get_by_folder(folder_id)
    if module_id:
        return await repo.get_by_module_root(module_id)
    raise HTTPException(status_code=400, detail="folder_id or module_id required")


@router.post("/upload", response_model=DocumentRead, status_code=201)
async def upload_document(
    file: UploadFile,
    module_id: uuid.UUID,
    folder_id: uuid.UUID | None = None,
    repo: DocumentRepository = Depends(get_repo),
):
    document = Document(
        module_id=module_id,
        folder_id=folder_id,
        filename=file.filename or "unknown",
        file_path="",
        status=DocumentStatus.UPLOADED,
    )
    document = await repo.add(document)

    # Сохранить файл
    storage = StorageService()
    content = await file.read()
    file_path = await storage.save_document(document.id, document.filename, content)

    document.file_path = file_path
    await repo.session.flush()
    await repo.session.refresh(document)

    # Запустить обработку в фоне
    process_document.delay(str(document.id))

    return document


@router.get("/{document_id}", response_model=DocumentWithStats)
async def get_document(
    document_id: uuid.UUID,
    repo: DocumentRepository = Depends(get_repo),
):
    row = await repo.get_with_stats(document_id)
    if not row:
        raise HTTPException(status_code=404, detail="Document not found")
    return DocumentWithStats.model_validate(
        row["document"],
        from_attributes=True,
    ).model_copy(update={"chunks_count": row["chunks_count"]})


@router.patch("/{document_id}/toggle", response_model=DocumentRead)
async def toggle_document(
    document_id: uuid.UUID,
    repo: DocumentRepository = Depends(get_repo),
):
    document = await repo.get_by_id(document_id)
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")
    document.is_active = not document.is_active
    await repo.session.flush()
    await repo.session.refresh(document)
    return document


@router.delete("/{document_id}", status_code=204)
async def delete_document(
    document_id: uuid.UUID,
    repo: DocumentRepository = Depends(get_repo),
):
    document = await repo.get_by_id(document_id)
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")

    # Удалить файлы
    storage = StorageService()
    await storage.delete_document(document.id)

    await repo.delete(document_id)
