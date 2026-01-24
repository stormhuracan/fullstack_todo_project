from fastapi import APIRouter, Depends, Form, HTTPException, Request
from fastapi.responses import RedirectResponse
from sqlalchemy.ext.asyncio import AsyncSession
from starlette.status import HTTP_303_SEE_OTHER

from app.core.security import verify_password
from app.core.templates import login_templates, register_templates, auth_templates
from app.crud.user import create_user, get_user_by_username
from app.db.session import get_session
from app.core.jwt import create_access_token


auth_router = APIRouter()


@auth_router.get("/register")
async def register_page(request: Request):
    return register_templates.TemplateResponse("auth/register/register.html", {"request": request})


@auth_router.post("/register")
async def register_user(
    username: str = Form(...),
    password: str = Form(...),
    session: AsyncSession = Depends(get_session),
):
    existing_user = await get_user_by_username(session, username)
    if existing_user:
        raise HTTPException(status_code=400, detail="Username already exists")

    await create_user(session, username, password)

    return RedirectResponse("/login", status_code=302)


@auth_router.post("/token")
async def login(
    username: str = Form(...),
    password: str = Form(...),
    session: AsyncSession = Depends(get_session),
):
    user = await get_user_by_username(session, username)
    if not user or not verify_password(password, user.hashed_password):  # type: ignore
        raise HTTPException(status_code=400, detail="Incorrect username or password")
    # возвращаем просто username как токен (для простоты)
    return {"access_token": user.username, "token_type": "bearer"}



@auth_router.get("/login")
async def login_page(request: Request):
    return login_templates.TemplateResponse("auth/login/login.html", {"request": request})



@auth_router.post("/login")
async def login_user(
    request: Request,
    username: str = Form(...),
    password: str = Form(...),
    session: AsyncSession = Depends(get_session),
):
    user = await get_user_by_username(session, username)
    if not user or not verify_password(password, user.hashed_password): # type: ignore
        # Вместо raise возвращаем страницу с сообщением об ошибке
        return login_templates.TemplateResponse(
            "auth/login/login.html",
            {
                "request": request,
                "error": "Неверный логин или пароль",
                "username": username  # чтобы поле осталось заполненным
            },
        )

    token = create_access_token(data={"sub": str(user.id)})

    response = RedirectResponse(url="/todos", status_code=HTTP_303_SEE_OTHER)

    response.set_cookie(
        key="access_token",
        value=token,
        httponly=True,
        secure=False,   # False для локальной разработки (HTTP), True для продакшена (HTTPS)
        path="/",
        samesite="lax",
    )

    return response



@auth_router.get("/logout")
async def logout(request: Request):
    response = RedirectResponse(url="/login", status_code=HTTP_303_SEE_OTHER)
    response.delete_cookie("access_token")
    return response


@auth_router.get("/auth")
async def auth_page(request: Request):
    return auth_templates.TemplateResponse("auth/auth.html", {"request": request})
