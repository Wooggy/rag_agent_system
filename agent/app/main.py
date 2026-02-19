from fastapi import FastAPI

from app.api.routes import router
from app.settings import get_settings

settings = get_settings()
app = FastAPI(title=settings.API_TITLE, version=settings.API_VERSION)

app.include_router(router)


@app.get("/health")
async def health():
    return {
        "status": "ok",
        "ollama_url": settings.OLLAMA_URL,
        "qdrant_url": settings.QDRANT_URL,
    }
