from collections.abc import AsyncGenerator

from sqlalchemy.exc import DBAPIError
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import async_session_factory


async def get_session() -> AsyncGenerator[AsyncSession, None]:
    """Зависимость для получения async-сессии с автоматическим commit/rollback."""
    session = async_session_factory()
    try:
        yield session
        await session.commit()
    except DBAPIError:
        await session.rollback()
        raise
    except Exception:
        await session.rollback()
        raise
    finally:
        await session.close()
