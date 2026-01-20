from contextlib import asynccontextmanager
from app.db.session import init_db

@asynccontextmanager
async def lifespan(app):
    # Выполняется при старте приложения
    await init_db()
    yield
    # Можно добавить код для shutdown, если нужно
