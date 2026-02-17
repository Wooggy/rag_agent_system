from fastapi import FastAPI

from app.config import settings

app = FastAPI(title="RAG Agent")


@app.get("/health")
async def health():
    return {
        "status": "ok",
        "ollama_url": settings.ollama_url,
        "qdrant_url": settings.qdrant_url,
    }
