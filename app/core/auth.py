from fastapi import Depends, HTTPException, status, Request
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.session import get_session
from app.models.user import User
from app.crud.user import get_user_by_username
from app.core.security import verify_password


async def get_current_user(
    request: Request,
    session: AsyncSession = Depends(get_session),
) -> User | None:
    user_id = request.cookies.get("user_id")

    if not user_id:
        return None

    return await session.get(User, int(user_id))
