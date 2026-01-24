from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.core.security import hash_password
from app.models.user import User


async def get_user_by_username(session: AsyncSession, username: str):
    result = await session.execute(select(User).where(User.username == username))
    return result.scalars().first()


async def create_user(session: AsyncSession, username: str, password: str) -> User:
    hashed = hash_password(password)  # <- здесь строка
    new_user = User(username=username, hashed_password=hashed)
    session.add(new_user)
    await session.commit()
    await session.refresh(new_user)
    return new_user


async def get_user_by_id(session: AsyncSession, user_id: int):
    result = await session.execute(select(User).where(User.id == user_id))
    return result.scalars().first()


async def set_telegram_chat_id(session: AsyncSession, user_id: int, chat_id: int):
    user = await session.get(User, user_id)
    if user:
        user.telegram_chat_id = chat_id
        await session.commit()
        await session.refresh(user)
    return user


async def get_user_telegram_status(session: AsyncSession, user_id: int):
    telegram_status = await session.get(User, user_id)

    if telegram_status:
        return telegram_status.telegram_chat_id
    return False


async def delete_telegram_chat_id(session: AsyncSession, user_id: int):
    user = await session.get(User, user_id)
    if user:
        user.telegram_chat_id = None
        await session.commit()
        await session.refresh(user)
    return user


async def update_user_timezone(session: AsyncSession, user_id: int, timezone: str):
    user = await session.get(User, user_id)
    if user and user.timezone != timezone:
        user.timezone = timezone
    return user
