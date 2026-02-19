import uuid

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.deps import get_session
from app.models.module import Module
from app.repositories.module import ModuleRepository
from app.schemas.module import ModuleCreate, ModuleRead, ModuleUpdate, ModuleWithStats

router = APIRouter(prefix="/modules", tags=["modules"])


def get_repo(session: AsyncSession = Depends(get_session)) -> ModuleRepository:
    return ModuleRepository(session)


@router.get("/", response_model=list[ModuleWithStats])
async def list_modules(repo: ModuleRepository = Depends(get_repo)):
    rows = await repo.get_all_with_stats()
    return [
        ModuleWithStats.model_validate(
            row["module"],
            from_attributes=True,
        ).model_copy(update={
            "folders_count": row["folders_count"],
            "documents_count": row["documents_count"],
        })
        for row in rows
    ]


@router.post("/", response_model=ModuleRead, status_code=201)
async def create_module(
    data: ModuleCreate,
    repo: ModuleRepository = Depends(get_repo),
):
    module = Module(**data.model_dump())
    return await repo.add(module)


@router.get("/{module_id}", response_model=ModuleWithStats)
async def get_module(
    module_id: uuid.UUID,
    repo: ModuleRepository = Depends(get_repo),
):
    row = await repo.get_with_stats(module_id)
    if not row:
        raise HTTPException(status_code=404, detail="Module not found")
    return ModuleWithStats.model_validate(
        row["module"],
        from_attributes=True,
    ).model_copy(update={
        "folders_count": row["folders_count"],
        "documents_count": row["documents_count"],
    })


@router.put("/{module_id}", response_model=ModuleRead)
async def update_module(
    module_id: uuid.UUID,
    data: ModuleUpdate,
    repo: ModuleRepository = Depends(get_repo),
):
    module = await repo.get_by_id(module_id)
    if not module:
        raise HTTPException(status_code=404, detail="Module not found")
    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(module, key, value)
    await repo.session.flush()
    await repo.session.refresh(module)
    return module


@router.delete("/{module_id}", status_code=204)
async def delete_module(
    module_id: uuid.UUID,
    repo: ModuleRepository = Depends(get_repo),
):
    module = await repo.get_by_id(module_id)
    if not module:
        raise HTTPException(status_code=404, detail="Module not found")
    await repo.delete(module_id)
