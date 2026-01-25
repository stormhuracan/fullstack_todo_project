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

    # Сортируем на сервере:
    # 1. Невыполненные сверху
    # 2. Выполненные внизу
    # 3. Внутри каждой группы - новые сверху
    # todos_sorted = sorted(
    #     todos,
    #     key=lambda x: (
    #         x.completed,  # False (0) идет перед True (1)
    #         -x.created_at.timestamp() if x.created_at else 0,  # новые сверху
    #     ),
    #     reverse=False,
    # )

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
        "created_at": todo_obj.created_at,
        "notify_at": todo_obj.notify_at if todo_obj.notify_at else None,
        "due_at": todo_obj.due_at if todo_obj.due_at else None,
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


@todos_router.put("/update/{todo_id}")
async def update_todo(
    todo_id: int,
    todo_data: TodoIn,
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
            status_code=403, detail="Not authorized to modify this todo"
        )

    # Используем todo_service для обновления с поддержкой уведомлений
    updated_todo = await todo_service.update_todo(
        session=session,
        todo_id=todo_id,
        todo_in=todo_data,
        user=current_user,
    )

    # Планируем уведомление если нужно
    if updated_todo.notify_at and current_user.telegram_chat_id:
        notify_todo_deadline.apply_async(
            args=(updated_todo.id, current_user.id),
            eta=updated_todo.notify_at,
        )

    return {
        "id": updated_todo.id,
        "title": updated_todo.title,
        "description": updated_todo.description,
        "completed": updated_todo.completed,
        "created_at": updated_todo.created_at,
        "notify_at": updated_todo.notify_at if updated_todo.notify_at else None,
        "due_at": updated_todo.due_at if updated_todo.due_at else None,
    }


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
