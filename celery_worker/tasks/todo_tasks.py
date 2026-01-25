import asyncio
import os
import sys

# ДОБАВЛЯЕМ ПУТЬ к корню проекта
current_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.dirname(os.path.dirname(current_dir))  # Два уровня вверх
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone

from app.crud.todo import get_todo
from app.crud.user import get_user_by_id
from app.db.session import async_session  # твой async session maker
from celery_worker.celery_app import celery_app
from celery_worker.utils.todos_utils import format_timedelta
from tg_bot.services.telegram import send_telegram_message


async def _notify(todo_id: int, user_id: int):
    """Асинхронная функция для отправки уведомления"""
    try:
        async with async_session() as session:
            todo = await get_todo(session, todo_id)
            user = await get_user_by_id(session, user_id)
            if not todo or not user or not user.telegram_chat_id:
                return False

            now = datetime.now(timezone.utc)
            time_left = format_timedelta(todo.due_at - now)

            return await send_telegram_message(
                user.telegram_chat_id,
                f"👤 <b>{user.username}</b>\n⏰ Напоминание о задаче, осталось {time_left}:\n"
                f"📝 <b>{todo.title}</b>\n"
                f"{'✏️' + todo.description if todo.description else ''}",
            )
    except Exception:
        return False


@celery_app.task(name="todo.notify_deadline")
def notify_todo_deadline(todo_id: int, user_id: int):
    """Celery задача для уведомления о дедлайне"""
    try:
        # ПРАВИЛЬНЫЙ способ получить или создать event loop
        try:
            # Пытаемся получить существующий loop
            loop = asyncio.get_event_loop()
        except RuntimeError:
            # Если loop не существует (в новом потоке), создаем новый
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)

        success = loop.run_until_complete(_notify(todo_id, user_id))
        return {
            "success": bool(success),
            "todo_id": todo_id,
            "user_id": user_id,
            "notification_sent": bool(success),
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e),
            "todo_id": todo_id,
            "user_id": user_id,
        }
