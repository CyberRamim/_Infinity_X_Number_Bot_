import asyncio
import logging
import sys
import os
from aiohttp import web
import signal

# ============================================
# 🔧 Python Path Setup
# ============================================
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
# 🌐 Global Variables
# ============================================
bot_instance = None
dp_instance = None

# ============================================
# 🩺 Health Check Handler (Render এর জন্য)
# ============================================
async def health_check(request):
    """Render-কে জানায় বট লাইভ আছে"""
    return web.Response(text="✅ Bot is Alive!", status=200)

# ============================================
# 📊 Status Check
# ============================================
async def status_check(request):
    """বটের ডিটেইলস দেখানোর জন্য"""
    return web.json_response({
        "status": "running",
        "bot": "@Infinity_X_Number_Bot",
        "database": "connected" if db.connected else "disconnected",
        "uptime": "active"
    })

# ============================================
# 🤖 Bot Start Function
# ============================================
async def start_bot():
    """বট চালানো"""
    global bot_instance, dp_instance
    
    logger.info("🚀 Starting Infinity X Number Bot...")
    
    # ============================================
    # 📦 ডাটাবেস কানেক্ট
    # ============================================
    try:
        await db.connect()
        logger.info("✅ Database connected successfully!")
    except Exception as e:
        logger.error(f"❌ Database connection failed: {e}")
        return

    # ============================================
    # 🤖 Aiogram Setup
    # ============================================
    from aiogram import Bot, Dispatcher
    from aiogram.client.default import DefaultBotProperties
    from aiogram.enums import ParseMode

    bot_instance = Bot(
        token=BOT_TOKEN,
        default=DefaultBotProperties(parse_mode=ParseMode.MARKDOWN)
    )
    dp_instance = Dispatcher()

    # ============================================
    # 🛡️ Middleware Register
    # ============================================
    dp_instance.message.middleware(ForceJoinMiddleware())
    dp_instance.callback_query.middleware(ForceJoinMiddleware())
    dp_instance.message.middleware(MaintenanceMiddleware())
    dp_instance.callback_query.middleware(MaintenanceMiddleware())

    # ============================================
    # 📌 সব Handler Register
    # ============================================
    try:
        from bot.handlers.admin.complete_integration import register_all_handlers
        register_all_handlers(dp_instance)
        logger.info("✅ All handlers registered successfully!")
    except Exception as e:
        logger.error(f"❌ Handler registration failed: {e}")
        return

    logger.info("✅ Bot is ready and waiting for updates!")
    
    # ============================================
    # ⏳ Polling Start
    # ============================================
    try:
        await dp_instance.start_polling(bot_instance)
    finally:
        await db.disconnect()
        await bot_instance.session.close()
        logger.info("🛑 Bot stopped!")

# ============================================
# 🏃‍♂️ Main Function
# ============================================
async def main():
    """মেইন ফাংশন - বট + ওয়েব সার্ভার চালু"""
    
    # ============================================
    # 🖥️ Web Server (Health Check এর জন্য)
    # ============================================
    app = web.Application()
    app.router.add_get('/', health_check)
    app.router.add_get('/health', health_check)
    app.router.add_get('/status', status_check)
    
    runner = web.AppRunner(app)
    await runner.setup()
    
    # Render-এর জন্য পোর্ট ১০০০০ অথবা ৮০০০
    port = int(os.environ.get("PORT", 8000))
    site = web.TCPSite(runner, '0.0.0.0', port)
    await site.start()
    logger.info(f"🌐 Health check server running on port {port}")
    
    # ============================================
    # 🤖 বট চালু (একই লুপে)
    # ============================================
    try:
        await start_bot()
    except Exception as e:
        logger.error(f"❌ Bot error: {e}")
        raise

# ============================================
# 🛑 Graceful Shutdown
# ============================================
def handle_shutdown(signum, frame):
    """সিগন্যাল হ্যান্ডলার - বট বন্ধ করার জন্য"""
    logger.info(f"🛑 Received signal {signum}, shutting down...")
    sys.exit(0)

# ============================================
# 🏃‍♂️ Run
# ============================================
if __name__ == "__main__":
    # সিগন্যাল হ্যান্ডলার রেজিস্টার
    signal.signal(signal.SIGINT, handle_shutdown)
    signal.signal(signal.SIGTERM, handle_shutdown)
    
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("🛑 Bot stopped by user!")
    except Exception as e:
        logger.error(f"❌ Fatal error: {e}")
        sys.exit(1)
