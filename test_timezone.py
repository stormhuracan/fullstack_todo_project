"""
Тестовый скрипт для проверки работы с timezone в PostgreSQL и SQLAlchemy
"""

import asyncio
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import async_session
from app.models.todo import Todo


async def test_timezone_handling():
    """Проверяем, как PostgreSQL и SQLAlchemy обрабатывают timezone"""

    async with async_session() as session:
        print("\n" + "=" * 70)
        print("ТЕСТ РАБОТЫ С TIMEZONE")
        print("=" * 70)

        # 1. Создаем datetime с timezone UTC+3 (Moscow)
        moscow_tz = ZoneInfo("Europe/Moscow")
        test_time = datetime(2026, 1, 24, 21, 30, 0, tzinfo=moscow_tz)

        print(f"\n1. Исходное время (Moscow UTC+3):")
        print(f"   {test_time}")
        print(f"   ISO: {test_time.isoformat()}")

        # 2. Конвертируем в UTC
        utc_time = test_time.astimezone(timezone.utc)
        print(f"\n2. Конвертировано в UTC:")
        print(f"   {utc_time}")
        print(f"   ISO: {utc_time.isoformat()}")
        print(f"   Ожидаемое время: 18:30 (21:30 - 3 часа = 18:30)")

        # 3. Создаем тестовую задачу
        test_todo = Todo(
            title="Test Timezone Task",
            description="Testing timezone handling",
            due_at=utc_time,  # Сохраняем с timezone info
            owner_id=1,  # Предполагаем, что пользователь с ID 1 существует
        )

        session.add(test_todo)
        await session.flush()

        print(f"\n3. Задача создана с ID: {test_todo.id}")

        # 4. Читаем задачу из БД
        await session.refresh(test_todo)

        print(f"\n4. Прочитано из БД:")
        print(f"   due_at: {test_todo.due_at}")
        print(f"   has tzinfo: {test_todo.due_at.tzinfo is not None}")

        if test_todo.due_at.tzinfo:
            print(f"   tzinfo: {test_todo.due_at.tzinfo}")
            print(f"   ISO: {test_todo.due_at.isoformat()}")

            # Конвертируем в Moscow time для проверки
            moscow_time = test_todo.due_at.astimezone(moscow_tz)
            print(f"\n5. Конвертировано обратно в Moscow time:")
            print(f"   {moscow_time}")
            print(f"   Должно быть: 2026-01-24 21:30:00+03:00")
            print(
                f"   Совпадает: {moscow_time.hour == 21 and moscow_time.minute == 30}"
            )
        else:
            print(f"   ⚠️ ВНИМАНИЕ: datetime без timezone info (naive)")
            print(
                f"   Это означает, что браузер не сможет правильно конвертировать время"
            )

        # 5. Удаляем тестовую задачу
        await session.delete(test_todo)
        await session.commit()

        print(f"\n6. Тестовая задача удалена")
        print("=" * 70)
        print()


async def check_existing_todos():
    """Проверяем существующие задачи"""
    async with async_session() as session:
        from sqlalchemy import select

        result = await session.execute(select(Todo).limit(5))
        todos = result.scalars().all()

        if not todos:
            print("\n⚠️ В БД нет задач для проверки")
            return

        print("\n" + "=" * 70)
        print("ПРОВЕРКА СУЩЕСТВУЮЩИХ ЗАДАЧ")
        print("=" * 70)

        for todo in todos:
            print(f"\nЗадача ID {todo.id}: {todo.title}")
            if todo.due_at:
                print(f"  due_at: {todo.due_at}")
                print(f"  has tzinfo: {todo.due_at.tzinfo is not None}")
                if todo.due_at.tzinfo:
                    print(f"  ISO: {todo.due_at.isoformat()}")
                else:
                    print(f"  ⚠️ NAIVE datetime (без timezone)")

        print("=" * 70)
        print()


if __name__ == "__main__":
    print("\n🔍 Запуск тестов timezone...")

    try:
        asyncio.run(test_timezone_handling())
        asyncio.run(check_existing_todos())
        print("✅ Тесты завершены успешно!")
    except Exception as e:
        print(f"\n❌ Ошибка при выполнении тестов:")
        print(f"   {type(e).__name__}: {e}")
        import traceback

        traceback.print_exc()
