import asyncio
import logging
from bot.config import BOT_TOKEN
from bot.database import db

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
    # 📌 হ্যান্ডলার রেজিস্টার (পরে যোগ হবে)
    # ============================================
    # from bot.handlers.user import start, menu
    # from bot.handlers.admin import dashboard
    
    # dp.include_router(start.router)
    # dp.include_router(menu.router)
    # dp.include_router(dashboard.router)
    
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
