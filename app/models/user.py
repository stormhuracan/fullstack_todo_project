from typing import TYPE_CHECKING, Optional

if TYPE_CHECKING:
    from app.models.todo import Todo  # путь подставь свой


from sqlalchemy import BigInteger, Column, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base_class import Base


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    username: Mapped[str] = mapped_column(unique=True, index=True, nullable=False)
    hashed_password: Mapped[str] = mapped_column(nullable=False)
    telegram_chat_id: Mapped[Optional[int]] = mapped_column(
        BigInteger, nullable=True
    )  # вот это поле
    telegram_token: Mapped[str] = mapped_column(nullable=True)  # одноразовый токен
    timezone: Mapped[str] = mapped_column(
        String, default="UTC"
    )  # например "Europe/Moscow"
    todos: Mapped[list["Todo"]] = relationship(
        "Todo", back_populates="owner", cascade="all, delete-orphan"
    )
