# ═══════════════════════════════════════════════════════════════
# Astrix-CRM — подключение к БД и Redis
# backend/app/core/database.py
#
# Async SQLAlchemy engine, session factory, Redis-клиент
# ═══════════════════════════════════════════════════════════════

from collections.abc import AsyncGenerator

from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.core.config import settings

# ─────────────────────────────────────────────────────────────
# PostgreSQL (async SQLAlchemy)
# ─────────────────────────────────────────────────────────────

# Создаём async engine
engine = create_async_engine(
    settings.DATABASE_URL,
    echo=settings.APP_DEBUG,
    pool_pre_ping=True,  # Проверка соединения перед использованием
    pool_size=20,  # Максимум соединений в пуле
    max_overflow=10,  # Доп. соединения сверх pool_size
)

# Factory для создания async-сессий
async_session_factory = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
)


# Dependency для FastAPI — получение сессии БД
async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """
    FastAPI dependency: предоставляет async-сессию БД.
    
    Использование в роутах:
        @router.get("/users")
        async def get_users(db: AsyncSession = Depends(get_db)):
            ...
    """
    async with async_session_factory() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()


# ─────────────────────────────────────────────────────────────
# Redis (async)
# ─────────────────────────────────────────────────────────────

# Создаём async Redis-клиент
redis_client = Redis.from_url(
    settings.REDIS_URL,
    encoding="utf-8",
    decode_responses=True,
)


# Dependency для FastAPI — получение Redis-клиента
async def get_redis() -> AsyncGenerator[Redis, None]:
    """
    FastAPI dependency: предоставляет async Redis-клиент.
    
    Использование в роутах:
        @router.get("/cache")
        async def get_cache(redis: Redis = Depends(get_redis)):
            value = await redis.get("key")
            ...
    """
    try:
        yield redis_client
    finally:
        # Не закрываем клиент — он переиспользуется
        pass


# ─────────────────────────────────────────────────────────────
# Утилиты
# ─────────────────────────────────────────────────────────────

async def init_db() -> None:
    """
    Инициализация БД (создание таблиц).
    
    Используется только для разработки. В продакшене — Alembic.
    """
    from app.models.base import Base  # Импортируем здесь, чтобы избежать циклических импортов

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


async def close_db() -> None:
    """Закрытие соединений с БД и Redis."""
    await engine.dispose()
    await redis_client.close()
