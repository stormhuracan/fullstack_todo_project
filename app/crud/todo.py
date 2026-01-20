from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.models.todo import Todo
from app.schemas.todo import TodoCreate, TodoUpdate


# Получить все задачи
async def get_all_tasks(session: AsyncSession):
    result = await session.execute(select(Todo))
    return result.scalars().all()


# Получить задачу по id
async def get_todo(session: AsyncSession, todo_id: int):
    return await session.get(Todo, todo_id)



async def get_user_todos(session: AsyncSession, user_id: int):
    result = await session.execute(
        select(Todo).where(Todo.owner_id == user_id)
    )
    return result.scalars().all()


async def get_tasks_by_user(session: AsyncSession, user_id: int):
    result = await session.execute(select(Todo).where(Todo.owner_id == user_id))
    return result.scalars().all()

# Создать задачу
async def create_task(session: AsyncSession, todo_data: TodoCreate):
    todo = Todo(**todo_data.model_dump())
    session.add(todo)
    await session.commit()
    await session.refresh(todo)
    return todo


# Обновить задачу
async def update_todo(session: AsyncSession, todo_id: int, todo_data: TodoUpdate):
    todo = await session.get(Todo, todo_id)
    if not todo:
        return None
    for key, value in todo_data.model_dump(exclude_unset=True).items():
        setattr(todo, key, value)
    session.add(todo)
    await session.commit()
    await session.refresh(todo)
    return todo


# Удалить задачу
async def delete_todo(session: AsyncSession, todo_id: int):
    todo = await session.get(Todo, todo_id)
    if not todo:
        return False
    await session.delete(todo)
    await session.commit()
    return todo_id
