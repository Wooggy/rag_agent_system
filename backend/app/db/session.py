from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from app.settings import get_settings

settings = get_settings()

async_engine = create_async_engine(
    url=settings.database_url,
    echo=False,
    pool_pre_ping=True,
)

async_session_factory = async_sessionmaker(
    bind=async_engine,
    autocommit=False,
    autoflush=False,
    expire_on_commit=False,
)
