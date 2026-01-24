from datetime import datetime
from typing import Optional

from pydantic import BaseModel


class TodoIn(BaseModel):
    title: str
    description: Optional[str] = None
    due_at: Optional[datetime] = None
    notify_at: Optional[datetime] = None
    user_timezone: str  # Часовой пояс пользователя, например "Europe/Moscow"


class TodoCreate(BaseModel):
    title: str
    description: Optional[str] = None
    due_at: Optional[datetime] = None
    notify_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    owner_id: int


class TodoUpdate(BaseModel):
    title: str | None = None
    description: Optional[str] = None
    due_at: Optional[datetime] = None
    completed: Optional[bool] = None


class TodoOut(BaseModel):
    id: int
    title: str
    description: str
    completed: bool
    owner_id: int

    model_config = {"from_attributes": True}
