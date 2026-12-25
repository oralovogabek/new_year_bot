import asyncio
import logging
from aiogram import Bot, Dispatcher
from config import BOT_TOKEN
from database import init_db
from handlers import start, greetings, countdown, gifts, quiz, secret_santa, wishes, facts, language, admin

async def main():
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
    await init_db()
    bot = Bot(token=BOT_TOKEN)
    dp = Dispatcher()
    for module in (start,greetings,countdown,gifts,quiz,secret_santa,wishes,facts,language,admin):
        dp.include_router(module.router)
    logging.info("NEW YEAR BOT ishga tushdi")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
