from typing import AsyncGenerator
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from app.core.config import settings

engine = create_async_engine(settings.database_url, echo=True, future=True)


async def init_db():
    from app.models.todo import Todo
    async with engine.begin() as conn:
        await conn.run_sync(Todo.metadata.create_all)


async def get_session() -> AsyncGenerator[AsyncSession, None]:
    async with AsyncSession(engine) as session:
        yield session
