from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.deps import init_services
from app.settings import get_settings
from app.api.embeddings import router as embeddings_router
from app.api.rerank import router as rerank_router

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_services()
    yield


app = FastAPI(
    title=settings.API_TITLE,
    version=settings.API_VERSION,
    lifespan=lifespan,
)

app.include_router(embeddings_router)
app.include_router(rerank_router)


@app.get("/health")
async def health():
    return {
        "status": "ok",
        "embedder_model": settings.EMBEDDER_MODEL,
        "reranker_model": settings.RERANKER_MODEL,
    }
