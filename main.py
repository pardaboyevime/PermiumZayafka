import asyncio
import logging
from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage
from config import BOT_TOKEN
from handlers.user import user_router
from handlers.admin import admin_router
from database.database import create_tables
from middleware.language import LanguageMiddleware
from functions.payment_monitor import get_payment_monitor

logging.basicConfig(level=logging.INFO)

bot = Bot(token=BOT_TOKEN)
storage = MemoryStorage()
dp = Dispatcher(storage=storage)

dp.message.middleware(LanguageMiddleware())
dp.callback_query.middleware(LanguageMiddleware())

dp.include_router(user_router)
dp.include_router(admin_router)

async def main():
    logging.info("Bot ishga tushmoqda...")
    
    create_tables()
    
    payment_monitor = get_payment_monitor(bot)
    
    try:
        await payment_monitor.start_monitoring()
        logging.info("Payment monitor ishga tushdi")
    except Exception as e:
        logging.error(f"Payment monitor ishga tushirishda xatolik: {e}")
    
    try:
        await dp.start_polling(bot)
    finally:
        await payment_monitor.stop_monitoring()

if __name__ == "__main__":
    asyncio.run(main()) 