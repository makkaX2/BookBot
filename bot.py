import asyncio
import logging

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.fsm.storage.memory import MemoryStorage

from config import BOT_TOKEN
from database import Database
from handlers import admin, booking, my_bookings, settings, start
from scheduler import create_scheduler

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-8s  %(name)s — %(message)s",
)


async def main() -> None:
    bot = Bot(
        token=BOT_TOKEN,
        default=DefaultBotProperties(parse_mode="HTML"),
    )
    dp = Dispatcher(storage=MemoryStorage())

    db = Database()
    await db.init()

    dp.include_router(start.router)
    dp.include_router(booking.router)
    dp.include_router(my_bookings.router)
    dp.include_router(settings.router)
    dp.include_router(admin.router)

    scheduler = create_scheduler(bot, db)
    scheduler.start()

    logging.info("BookBot started")
    try:
        await dp.start_polling(bot, db=db)
    finally:
        scheduler.shutdown()


if __name__ == "__main__":
    asyncio.run(main())
