from fastapi import FastAPI

from app.api.routes.chat import router as chat_router
from app.api.routes.documents import router as documents_router
from app.api.routes.folders import router as folders_router
from app.api.routes.modules import router as modules_router
from app.api.routes.search import router as search_router
from app.settings import get_settings

settings = get_settings()
app = FastAPI(title=settings.API_TITLE, version=settings.API_VERSION)

app.include_router(modules_router, prefix="/api/v1")
app.include_router(folders_router, prefix="/api/v1")
app.include_router(documents_router, prefix="/api/v1")
app.include_router(chat_router, prefix="/api/v1")
app.include_router(search_router, prefix="/api/v1")


@app.get("/health")
async def health():
    return {
        "status": "ok",
        "agent_url": settings.AGENT_URL,
    }
