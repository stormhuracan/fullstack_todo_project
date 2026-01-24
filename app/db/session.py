from typing import AsyncGenerator

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.core.config import settings

engine = create_async_engine(settings.database_url, echo=True, future=True)


async_session = async_sessionmaker(
    engine,  # используем наш async engine
    expire_on_commit=False,
)


async def init_db():
    from app.models.todo import Todo

    async with engine.begin() as conn:
        await conn.run_sync(Todo.metadata.create_all)


async def get_session() -> AsyncGenerator[AsyncSession, None]:
    async with async_session() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()
