import asyncio

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.filters import CommandStart
from aiogram.types import Message

from app.core.config import settings
from app.crud.user import set_telegram_chat_id
from app.db.session import async_session
from app.models.user import User
from app.services.telegram_link import get_user_id_by_token

bot = bot = Bot(
    token=settings.telegram_bot_token,
    default=DefaultBotProperties(parse_mode="HTML"),
)
dp = Dispatcher()


@dp.message(CommandStart())
async def start_handler(message: Message):
    args = message.text.split()

    if len(args) != 2:
        await message.answer("Отправьте команду в формате:\n/start &lt;токен&gt;")
        return

    token = args[1]
    user_id = await get_user_id_by_token(token)

    if not user_id:
        await message.answer("❌ Неверный или просроченный токен")
        return

    async with async_session() as session:
        await set_telegram_chat_id(session, user_id, message.chat.id)

    await message.answer("✅ Telegram успешно привязан!")


async def main():
    await dp.start_polling(bot)


if __name__ == "__main__":
    print("Бот успешно запущен")
    asyncio.run(main())
