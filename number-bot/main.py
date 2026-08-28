import asyncio
import logging
import sys
import os

# পাইথন পাথ অ্যাড করা (যাতে bot/ ফোল্ডার খুঁজে পায়)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from bot.config import BOT_TOKEN
from bot.database import db
from bot.middlewares import ForceJoinMiddleware, MaintenanceMiddleware

# ============================================
# 📊 Logger Setup
# ============================================
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# ============================================
# 🚀 Bot Start
# ============================================
async def main():
    """বট চালানো"""
    
    logger.info("🚀 Starting Number Bot...")
    
    # ডাটাবেস কানেক্ট
    await db.connect()
    
    # বট স্টার্ট
    from aiogram import Bot, Dispatcher
    from aiogram.client.default import DefaultBotProperties
    from aiogram.enums import ParseMode
    
    bot = Bot(
        token=BOT_TOKEN,
        default=DefaultBotProperties(parse_mode=ParseMode.MARKDOWN)
    )
    dp = Dispatcher()
    
    # ============================================
    # 🛡️ Middleware রেজিস্টার
    # ============================================
    dp.message.middleware(ForceJoinMiddleware())
    dp.callback_query.middleware(ForceJoinMiddleware())
    dp.message.middleware(MaintenanceMiddleware())
    dp.callback_query.middleware(MaintenanceMiddleware())
    
    # ============================================
    # 📌 সব হ্যান্ডলার রেজিস্টার
    # ============================================
    from bot.handlers.admin.complete_integration import register_all_handlers
    register_all_handlers(dp)
    
    logger.info("✅ Bot is ready and waiting for updates!")
    
    try:
        await dp.start_polling(bot)
    finally:
        await db.disconnect()
        await bot.session.close()
        logger.info("🛑 Bot stopped!")

# ============================================
# 🏃‍♂️ Run
# ============================================
if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("🛑 Bot stopped by user!")
    except Exception as e:
        logger.error(f"❌ Fatal error: {e}")
