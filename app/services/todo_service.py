from datetime import timezone
from zoneinfo import ZoneInfo

from sqlalchemy.ext.asyncio import AsyncSession

from app.crud import todo as todo_crud
from app.crud import user as user_crud
from app.models.user import User
from app.schemas.todo import TodoCreate, TodoIn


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

        data[field] = dt.astimezone(timezone.utc).replace(tzinfo=None)

    return data


async def create_todo(
    session: AsyncSession,
    todo_in: TodoIn,
    user: User,
):
    todo_dict = todo_in.model_dump()
    user_timezone = todo_dict.get("user_timezone", "UTC")

    # ⏱ конвертация времени → UTC
    todo_dict = convert_datetimes_to_utc(todo_dict, user_timezone)

    try:
        # УБРАТЬ async with session.begin(): - сессия уже в транзакции

        # Создаем задачу
        todo = await todo_crud.create_task(
            session,
            TodoCreate(**todo_dict, owner_id=user.id),
        )

        # Обновляем таймзону пользователя, если изменилась
        if user_timezone and user_timezone != user.timezone:
            user.timezone = user_timezone
            session.add(user)
            await session.flush()  # ✅ Сохраняем изменения пользователя

        return todo

    except Exception as e:
        print("TRANSACTION ERROR:", e)
        await session.rollback()  # ✅ Явный rollback при ошибке
        raise
