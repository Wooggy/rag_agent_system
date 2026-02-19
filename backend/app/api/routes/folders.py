import uuid

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.deps import get_session
from app.models.folder import Folder
from app.repositories.folder import FolderRepository
from app.schemas.folder import FolderCreate, FolderRead, FolderTree, FolderUpdate

router = APIRouter(prefix="/folders", tags=["folders"])


def get_repo(session: AsyncSession = Depends(get_session)) -> FolderRepository:
    return FolderRepository(session)


def _build_tree(folders_with_stats: list[dict]) -> list[FolderTree]:
    """Собрать плоский список папок в дерево."""
    nodes: dict[uuid.UUID, FolderTree] = {}
    for row in folders_with_stats:
        folder = row["folder"]
        node = FolderTree.model_validate(folder, from_attributes=True)
        node.documents_count = row["documents_count"]
        nodes[folder.id] = node

    roots: list[FolderTree] = []
    for node in nodes.values():
        if node.parent_folder_id and node.parent_folder_id in nodes:
            nodes[node.parent_folder_id].children.append(node)
        else:
            roots.append(node)

    return roots


@router.get("/", response_model=list[FolderTree])
async def list_folders(
    module_id: uuid.UUID,
    repo: FolderRepository = Depends(get_repo),
):
    rows = await repo.get_tree_by_module(module_id)
    return _build_tree(rows)


@router.post("/", response_model=FolderRead, status_code=201)
async def create_folder(
    data: FolderCreate,
    repo: FolderRepository = Depends(get_repo),
):
    folder = Folder(**data.model_dump())
    return await repo.add(folder)


@router.get("/{folder_id}", response_model=FolderRead)
async def get_folder(
    folder_id: uuid.UUID,
    repo: FolderRepository = Depends(get_repo),
):
    folder = await repo.get_by_id(folder_id)
    if not folder:
        raise HTTPException(status_code=404, detail="Folder not found")
    return folder


@router.put("/{folder_id}", response_model=FolderRead)
async def update_folder(
    folder_id: uuid.UUID,
    data: FolderUpdate,
    repo: FolderRepository = Depends(get_repo),
):
    folder = await repo.get_by_id(folder_id)
    if not folder:
        raise HTTPException(status_code=404, detail="Folder not found")
    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(folder, key, value)
    await repo.session.flush()
    await repo.session.refresh(folder)
    return folder


@router.patch("/{folder_id}/toggle", response_model=FolderRead)
async def toggle_folder(
    folder_id: uuid.UUID,
    repo: FolderRepository = Depends(get_repo),
):
    folder = await repo.get_by_id(folder_id)
    if not folder:
        raise HTTPException(status_code=404, detail="Folder not found")
    folder.is_active = not folder.is_active
    await repo.session.flush()
    await repo.session.refresh(folder)
    return folder


@router.delete("/{folder_id}", status_code=204)
async def delete_folder(
    folder_id: uuid.UUID,
    repo: FolderRepository = Depends(get_repo),
):
    folder = await repo.get_by_id(folder_id)
    if not folder:
        raise HTTPException(status_code=404, detail="Folder not found")
    await repo.delete(folder_id)
