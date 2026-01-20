from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import RedirectResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.auth import get_current_user
from app.models.user import User

from app.core.templates import todo_templates
from app.crud import todo as crud
from app.db.session import get_session
from app.schemas.todo import TodoCreate, TodoUpdate

todos_router = APIRouter()

@todos_router.get("/todos")
async def read_todos(
    request: Request,
    current_user: User | None = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    if not current_user:
        return RedirectResponse("/auth", status_code=302)

    todos = await crud.get_user_todos(session, current_user.id)

    return todo_templates.TemplateResponse(
        "index.html",
        {
            "request": request,
            "todos": todos,
            "user": current_user,
        },
    )



@todos_router.post("/add")
async def add_todo(
    title: str = Form(...),
    description: str = Form(""),
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user)
):
    todo = await crud.create_task(session,
        TodoCreate(title=title, description=description, owner_id=current_user.id))
    return {
        "id": todo.id,
        "title": todo.title,
        "description": todo.description,
        "completed": todo.completed
    }


@todos_router.post("/toggle/{todo_id}")
async def toggle_todo(todo_id: int, session: AsyncSession = Depends(get_session), current_user: User = Depends(get_current_user)):
    todo = await crud.get_todo(session, todo_id)
    if todo:
        await crud.update_todo(
            session, todo_id, TodoUpdate(completed=not todo.completed) # type: ignore
        )
        return {"status": "ok"}


@todos_router.post("/update/{todo_id}")
async def update_todo(
    todo_id: int,
    title: str = Form(...),
    description: str = Form(""),
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user)
):
    todo = await crud.get_todo(session, todo_id)
    if not todo:
        return {"status": "error", "message": "Todo not found"}
    if todo.owner_id != current_user.id:
        return {"status": "forbidden", "message": "You cannot edit this todo"}

    await crud.update_todo(session, todo_id, TodoUpdate(title=title, description=description))
    return {"status": "ok"}


@todos_router.post("/delete/{todo_id}")
async def delete_todo(todo_id: int, session: AsyncSession = Depends(get_session), current_user: User = Depends(get_current_user)):
    await crud.delete_todo(session, todo_id)
    return {"status": "ok"}
