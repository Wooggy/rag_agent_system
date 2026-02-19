import json

import httpx
from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.deps import get_session
from app.models.chat import ChatMessage, MessageRole
from app.repositories.chat import ChatRepository
from app.schemas.chat import ChatMessageCreate, ChatMessageRead
from app.settings import get_settings

router = APIRouter(prefix="/chat", tags=["chat"])


def get_repo(session: AsyncSession = Depends(get_session)) -> ChatRepository:
    return ChatRepository(session)


@router.post("/")
async def chat(
    request: ChatMessageCreate,
    repo: ChatRepository = Depends(get_repo),
):
    """Отправить сообщение и получить SSE стрим ответа от агента.

    Events:
        sources — JSON массив источников
        token — токен ответа
        done — завершение с метаданными
    """
    settings = get_settings()

    # Сохранить сообщение пользователя
    user_message = ChatMessage(
        module_id=request.module_id,
        session_id=request.session_id,
        role=MessageRole.USER,
        content=request.content,
    )
    await repo.add(user_message)

    async def event_stream():
        full_answer = ""
        sources = None

        async with httpx.AsyncClient(timeout=300.0) as client:
            async with client.stream(
                "POST",
                f"{settings.AGENT_URL}/query/stream",
                json={
                    "query": request.content,
                    "module_id": str(request.module_id) if request.module_id else None,
                },
            ) as response:
                response.raise_for_status()

                async for line in response.aiter_lines():
                    if not line:
                        continue

                    if line.startswith("event: "):
                        event_type = line[7:]
                        continue

                    if line.startswith("data: "):
                        data = line[6:]

                        if event_type == "sources":
                            sources = json.loads(data)
                            yield f"event: sources\ndata: {data}\n\n"

                        elif event_type == "token":
                            parsed = json.loads(data)
                            full_answer += parsed["token"]
                            yield f"event: token\ndata: {data}\n\n"

                        elif event_type == "done":
                            yield f"event: done\ndata: {data}\n\n"

        # Сохранить ответ ассистента
        assistant_message = ChatMessage(
            module_id=request.module_id,
            session_id=request.session_id,
            role=MessageRole.ASSISTANT,
            content=full_answer,
            sources=sources,
        )
        await repo.add(assistant_message)

    return StreamingResponse(
        event_stream(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )


@router.get("/history", response_model=list[ChatMessageRead])
async def get_history(
    session_id: str,
    repo: ChatRepository = Depends(get_repo),
):
    """Получить историю сообщений по session_id."""
    return await repo.get_by_session(session_id)
