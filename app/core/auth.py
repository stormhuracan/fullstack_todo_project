from fastapi import Depends, HTTPException, Request, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.jwt import decode_access_token
from app.core.security import verify_password
from app.crud.user import get_user_by_id, get_user_by_username
from app.db.session import get_session
from app.models.user import User


async def get_current_user(
    request: Request,
    session: AsyncSession = Depends(get_session),
) -> User | None:
    token = request.cookies.get("access_token")

    if not token:
        return None

    payload = decode_access_token(token)
    if not payload:
        return None

    user_id = payload.get("sub")
    if not user_id:
        return None
    
    # Преобразуем в int, если это строка
    if isinstance(user_id, str):
        try:
            user_id = int(user_id)
        except ValueError:
            return None

    return await get_user_by_id(session, user_id)
