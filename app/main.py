import asyncio
import logging
from aiogram import Bot, Dispatcher
from app.config import settings
from app.db.session import init_db
from app.handlers import start, payment

logging.basicConfig(level=logging.INFO)


async def main():
    await init_db()

    bot = Bot(token=settings.BOT_TOKEN)
    dp = Dispatcher()

    # payment router first: catches /buy, /status and callbacks
    dp.include_router(payment.router)
    dp.include_router(start.router)

    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
