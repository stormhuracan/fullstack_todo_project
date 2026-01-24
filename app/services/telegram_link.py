import secrets

from app.core.redis import redis_client


def generate_tg_token() -> str:
    return secrets.token_urlsafe()


async def get_user_id_by_token(token: str) -> int | None:
    key = f"tg:link:{token}"

    user_id = await redis_client.get(key)
    if not user_id:
        return None

    await redis_client.delete(key)

    return int(user_id)
