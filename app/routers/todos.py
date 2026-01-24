import zoneinfo  # или zoneinfo в Python 3.9+
from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends, Form, HTTPException, Request, status
from fastapi.responses import RedirectResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.auth import get_current_user
from app.core.templates import todo_templates
from app.crud import todo as crud
from app.crud import user as user_crud
from app.db.session import get_session
from app.models.user import User
from app.schemas.todo import TodoCreate, TodoIn, TodoUpdate
from app.services import todo_service
from celery_worker.tasks.todo_tasks import notify_todo_deadline

todos_router = APIRouter()


@todos_router.get("/todos")
async def read_todos(
    request: Request,
    current_user: User | None = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    # Для GET запроса (страница) - редирект на логин
    if not current_user:
        return RedirectResponse("/login", status_code=status.HTTP_303_SEE_OTHER)

    todos = await crud.get_user_todos(session, current_user.id)

    return todo_templates.TemplateResponse(
        "todo/index.html",
        {
            "request": request,
            "todos": todos,
            "user": current_user,
        },
    )


@todos_router.post("/add")
async def add_todo(
    todo: TodoIn,
    session: AsyncSession = Depends(get_session),
    current_user: User | None = Depends(get_current_user),
):
    if not current_user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Not authenticated"
        )
    todo_obj = await todo_service.create_todo(
        session=session,
        todo_in=todo,
        user=current_user,
    )

    # 🔔 Celery — уже в UTC
    if todo_obj.notify_at and current_user.telegram_chat_id:
        notify_todo_deadline.apply_async(
            args=(todo_obj.id, current_user.id),
            eta=todo_obj.notify_at,
        )

    return {
        "id": todo_obj.id,
        "title": todo_obj.title,
        "description": todo_obj.description,
        "completed": todo_obj.completed,
    }


@todos_router.post("/toggle/{todo_id}")
async def toggle_todo(
    todo_id: int,
    session: AsyncSession = Depends(get_session),
    current_user: User | None = Depends(get_current_user),
):
    if not current_user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Not authenticated"
        )

    todo = await crud.get_todo(session, todo_id)
    if not todo:
        raise HTTPException(status_code=404, detail="Todo not found")

    # Проверка прав доступа
    if todo.owner_id != current_user.id:
        raise HTTPException(
            status_code=403, detail="Not authorized to modify this todo"
        )

    # Меняем completed на противоположное
    new_completed = not todo.completed

    await crud.update_todo(session, todo_id, {"completed": new_completed})

    return {"status": "ok", "completed": new_completed}


@todos_router.post("/update/{todo_id}")
async def update_todo(
    todo_id: int,
    todo_data: TodoUpdate,
    session: AsyncSession = Depends(get_session),
    current_user: User | None = Depends(get_current_user),
):
    if not current_user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Not authenticated"
        )

    todo = await crud.get_todo(session, todo_id)
    if not todo:
        return {"status": "error", "message": "Todo not found"}

    if todo.owner_id != current_user.id:
        return {"status": "forbidden", "message": "You cannot edit this todo"}

    update_data = todo_data.model_dump(exclude_unset=True)
    await crud.update_todo(session, todo_id, update_data)

    return {"status": "ok"}


@todos_router.post("/delete/{todo_id}")
async def delete_todo(
    todo_id: int,
    session: AsyncSession = Depends(get_session),
    current_user: User | None = Depends(get_current_user),
):
    if not current_user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Not authenticated"
        )

    todo = await crud.get_todo(session, todo_id)
    if not todo:
        raise HTTPException(status_code=404, detail="Todo not found")

    if todo.owner_id != current_user.id:
        raise HTTPException(
            status_code=403, detail="Not authorized to delete this todo"
        )

    await crud.delete_todo(session, todo_id)
    return {"status": "ok"}
