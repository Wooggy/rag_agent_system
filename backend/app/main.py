from fastapi import FastAPI

from app.settings import get_settings

settings = get_settings()
app = FastAPI(title=settings.API_TITLE, version=settings.API_VERSION)


@app.get("/health")
async def health():
    return {
        "status": "ok",
        "agent_url": settings.AGENT_URL,
    }
