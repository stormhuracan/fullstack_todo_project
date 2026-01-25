from datetime import timezone
from zoneinfo import ZoneInfo

from sqlalchemy.ext.asyncio import AsyncSession

from app.crud import todo as todo_crud
from app.crud import user as user_crud
from app.models.todo import Todo
from app.models.user import User
from app.schemas.todo import TodoCreate, TodoIn
from celery_worker.celery_app import celery_app
from celery_worker.tasks.todo_tasks import notify_todo_deadline


def convert_datetimes_to_utc(
    data: dict,
    user_timezone: str,
) -> dict:
    tz = ZoneInfo(user_timezone)

    for field in ("due_at", "notify_at"):
        dt = data.get(field)
        if not dt:
            continue

        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=tz)

        # Сохраняем timezone info
        data[field] = dt.astimezone(timezone.utc)

    return data


async def create_todo(
    session: AsyncSession,
    todo_in: TodoIn,
    user: User,
):
    todo_dict = todo_in.model_dump()
    user_timezone = todo_dict.get("user_timezone", "UTC")

    # конвертация времени в UTC
    todo_dict = convert_datetimes_to_utc(todo_dict, user_timezone)

    try:
        # Создаем задачу
        todo = await todo_crud.create_task(
            session,
            TodoCreate(**todo_dict, owner_id=user.id),
        )

        # Обновляем таймзону пользователя, если изменилась
        if user_timezone and user_timezone != user.timezone:
            user.timezone = user_timezone
            session.add(user)

        if todo.notify_at and user.telegram_chat_id:
            task = notify_todo_deadline.apply_async(
                args=(todo.id, user.id),
                eta=todo.notify_at,
            )
            todo.celery_task_id = task.id

        await session.commit()
        return todo

    except Exception as e:
        print("TRANSACTION ERROR:", e)
        await session.rollback()
        raise


async def update_todo(
    session: AsyncSession,
    todo_id: int,
    todo_in: TodoIn,
    user: User,
) -> Todo:
    todo_dict = todo_in.model_dump()
    user_timezone = todo_dict.get("user_timezone", "UTC")

    # Конвертация времени в UTC
    todo_dict = convert_datetimes_to_utc(todo_dict, user_timezone)
    todo_dict.pop("user_timezone", None)  # Удаляем вспомогательное поле

    try:
        # Получаем задачу (внутри той же сессии)
        todo = await todo_crud.get_todo(session, todo_id)
        if not todo:
            raise ValueError(f"Todo with id {todo_id} not found")

        # Отменяем существующую задачу Celery если нужно
        old_celery_task_id = todo.celery_task_id
        old_notify_at = todo.notify_at
        new_notify_at = todo_dict.get("notify_at")

        # Проверяем, нужно ли отменять/перепланировать
        should_cancel = old_celery_task_id and (
            not new_notify_at or new_notify_at != old_notify_at
        )

        if should_cancel:
            try:
                celery_app.control.revoke(old_celery_task_id, terminate=True)
            except Exception as e:
                print(f"Ошибка отмены задачи Celery: {e}")
            todo.celery_task_id = None

        # Обновляем поля задачи
        for key, value in todo_dict.items():
            if hasattr(todo, key):
                setattr(todo, key, value)

        # Обновляем таймзону пользователя, если изменилась
        if user_timezone and user_timezone != user.timezone:
            user.timezone = user_timezone
            session.add(user)

        # Планируем новое уведомление если нужно
        if todo.notify_at and user.telegram_chat_id:
            task = notify_todo_deadline.apply_async(
                args=(todo.id, user.id),
                eta=todo.notify_at,
            )
            todo.celery_task_id = task.id

        await session.commit()
        return todo

    except Exception as e:
        print("UPDATE TRANSACTION ERROR:", e)
        await session.rollback()  #
        raise


async def delete_todo_with_notifications(
    session: AsyncSession,
    todo_id: int,
    user: User,
) -> bool:
    """Удаляет todo с отменой уведомлений"""
    try:
        # Получаем задачу
        todo = await todo_crud.get_todo(session, todo_id)
        if not todo:
            raise ValueError("Todo not found")

        if todo.owner_id != user.id:
            raise PermissionError("Not authorized to delete this todo")

        # Отменяем задачу Celery если есть
        if todo.celery_task_id:
            try:
                celery_app.control.revoke(todo.celery_task_id, terminate=True)
            except Exception as e:
                print(e)

        # Удаляем задачу
        await todo_crud.delete_todo(session, todo_id)

        # Коммит транзакции
        await session.commit()
        return True

    except Exception as e:
        await session.rollback()
        print(f"Error in delete_todo_with_notifications: {e}")
        raise
