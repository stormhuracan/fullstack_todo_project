from celery.utils.text import truncate
import httpx
from app.core.config import settings


async def send_telegram_message(
    chat_id: int,
    text: str,
):
    async with httpx.AsyncClient(timeout=10) as client:
        await client.post(
            f"https://api.telegram.org/bot{settings.telegram_bot_token}/sendMessage",
            json={
                "chat_id": chat_id,
                "text": text,
                "parse_mode": "HTML",
            },
        )
        return True
