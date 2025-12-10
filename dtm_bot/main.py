"""
Asosiy fayl - Botni ishga tushirish
"""

import asyncio
import logging
from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage

from config import BOT_TOKEN
from handlers import router
from database import Database

# Logging sozlamalari
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)


async def main():
    """Botni ishga tushirish"""
    
    # Ma'lumotlar bazasini yaratish
    db = Database()
    logger.info("Ma'lumotlar bazasi tayyor")
    
    # Namuna natijalar qo'shish (test uchun)
    db.add_sample_result(
        dtm_id="DTM123456",
        full_name="Aliyev Ali Vali o'g'li",
        score=180,
        subject="Matematika"
    )
    
    db.add_sample_result(
        dtm_id="8573137855",
        full_name="Karimov Aziz Bekovich",
        score=195,
        subject="Fizika"
    )
    
    db.add_sample_result(
        dtm_id="5816153042",
        full_name="Valieva Dilnoza Ahmad qizi",
        score=187,
        subject="Kimyo"
    )
    
    db.add_sample_result(
        dtm_id="DTM789012",
        full_name="Rahimov Bobur Tohir o'g'li",
        score=192,
        subject="Ingliz tili"
    )
    
    db.add_sample_result(
        dtm_id="DTM555666",
        full_name="Toshmatov Sardor Anvar o'g'li",
        score=175,
        subject="Matematika"
    )
    
    logger.info("Test ma'lumotlari qo'shildi (5 ta ID)")
    
    # Bot va Dispatcher yaratish
    bot = Bot(token=BOT_TOKEN)
    storage = MemoryStorage()
    dp = Dispatcher(storage=storage)
    
    # Routerni ulash
    dp.include_router(router)
    
    logger.info("Bot ishga tushdi!")
    
    try:
        # Polling boshlash
        await dp.start_polling(bot, allowed_updates=dp.resolve_used_update_types())
    finally:
        await bot.session.close()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("Bot to'xtatildi")