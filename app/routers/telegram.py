from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.auth import get_current_user
from app.core.config import settings
from app.core.redis import redis_client
from app.crud.user import delete_telegram_chat_id, get_user_telegram_status
from app.db.session import get_session
from app.models.user import User
from app.services.telegram_link import generate_tg_token

tg_router = APIRouter()


@tg_router.post("/telegram/link")
async def create_telegram_link(current_user: User = Depends(get_current_user)):
    code = generate_tg_token()

    # Сохранение временного токена в редис
    await redis_client.set(f"tg:link:{code}", current_user.id, ex=300)
    return {
        "code": code,
        "bot_url": f"https://t.me/{settings.telegram_bot_username}?start={code}",
    }


@tg_router.post("/telegram/unlink")
async def unlink_telegram(
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    # Реализация логики отвязки Telegram аккаунта
    result = await delete_telegram_chat_id(session, current_user.id)
    return {"status": "deleted" if result else "false"}


@tg_router.get("/telegram/status")
async def get_telegram_status(
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    # Реализация логики получения статуса привязки Telegram аккаунта
    telegram_status = await get_user_telegram_status(session, current_user.id)

    return {"connected": True if telegram_status else False, "bot_url": ""}
