"""
🚀 Main Entry Point - Complete Version
ফিচার: বট চালু, হেলথ চেক, মিডলওয়্যার, হ্যান্ডলার রেজিস্টার, গ্রেসফুল শাটডাউন
"""

import asyncio
import logging
import sys
import os
import signal
import traceback
from datetime import datetime
from aiohttp import web

# ============================================
# 🔧 Python Path Setup
# ============================================
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from bot.config import BOT_TOKEN, BOT_USERNAME, PORT, HOST, DEBUG, OWNER_ID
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
# 🌐 Global Variables
# ============================================
start_time = datetime.utcnow()
bot_instance = None
dp_instance = None

# ============================================
# 🩺 Health Check Handler (Render-এর জন্য)
# ============================================
async def health_check(request):
    """Render-কে জানায় বট লাইভ আছে"""
    return web.Response(
        text=f"✅ {BOT_USERNAME} is Alive!",
        status=200
    )

# ============================================
# 📊 Status Check Handler
# ============================================
async def status_check(request):
    """বটের ডিটেইলস দেখানোর জন্য"""
    uptime = (datetime.utcnow() - start_time).total_seconds()
    hours = int(uptime // 3600)
    minutes = int((uptime % 3600) // 60)
    
    return web.json_response({
        "status": "running",
        "bot": f"@{BOT_USERNAME}",
        "owner_id": OWNER_ID,
        "database": "connected" if db.connected else "disconnected",
        "uptime": f"{hours}h {minutes}m",
        "started_at": start_time.isoformat(),
        "version": "2.0.0",
        "debug": DEBUG
    })

# ============================================
# 🏠 Root Handler
# ============================================
async def root_handler(request):
    return web.Response(
        text=f"🚀 {BOT_USERNAME} is running!\nVisit /health for status.",
        status=200
    )

# ============================================
# 🤖 Bot Start Function
# ============================================
async def start_bot():
    """বট চালানো"""
    global bot_instance, dp_instance
    
    logger.info("=" * 60)
    logger.info(f"🚀 Starting {BOT_USERNAME}...")
    logger.info("=" * 60)
    
    # ============================================
    # 📦 ডাটাবেস কানেক্ট
    # ============================================
    try:
        await db.connect()
        logger.info("✅ Database connected successfully!")
    except Exception as e:
        logger.error(f"❌ Database connection failed: {e}")
        logger.error(traceback.format_exc())
        return

    # ============================================
    # 🤖 Aiogram Setup
    # ============================================
    try:
        from aiogram import Bot, Dispatcher
        from aiogram.client.default import DefaultBotProperties
        from aiogram.enums import ParseMode

        bot_instance = Bot(
            token=BOT_TOKEN,
            default=DefaultBotProperties(parse_mode=ParseMode.MARKDOWN)
        )
        dp_instance = Dispatcher()
        logger.info("✅ Bot and Dispatcher created successfully!")
    except Exception as e:
        logger.error(f"❌ Aiogram setup failed: {e}")
        logger.error(traceback.format_exc())
        return

    # ============================================
    # 🛡️ Middleware Register (ঐচ্ছিক)
    # ============================================
    try:
        # Force Join Middleware
        from bot.middlewares import ForceJoinMiddleware, MaintenanceMiddleware
        dp_instance.message.middleware(ForceJoinMiddleware())
        dp_instance.callback_query.middleware(ForceJoinMiddleware())
        dp_instance.message.middleware(MaintenanceMiddleware())
        dp_instance.callback_query.middleware(MaintenanceMiddleware())
        logger.info("✅ Middleware registered successfully!")
    except Exception as e:
        logger.warning(f"⚠️ Middleware registration failed: {e}")
        logger.warning("⚠️ Continuing without middleware...")

    # ============================================
    # 📌 সব Handler Register
    # ============================================
    try:
        from bot.handlers.admin.complete_integration import register_all_handlers
        register_all_handlers(dp_instance)
        logger.info("✅ All handlers registered successfully!")
    except Exception as e:
        logger.error(f"❌ Handler registration failed: {e}")
        logger.error(traceback.format_exc())
        return

    logger.info("=" * 60)
    logger.info("✅ Bot is ready and waiting for updates!")
    logger.info(f"🤖 Bot: @{BOT_USERNAME}")
    logger.info(f"🆔 ID: {BOT_TOKEN[:10]}...")
    logger.info(f"👑 Owner: {OWNER_ID}")
    logger.info("=" * 60)
    
    # ============================================
    # ⏳ Polling Start
    # ============================================
    try:
        await dp_instance.start_polling(
            bot_instance,
            skip_updates=True,
            allowed_updates=["message", "callback_query", "inline_query"]
        )
    except Exception as e:
        logger.error(f"❌ Polling error: {e}")
        logger.error(traceback.format_exc())
    finally:
        await db.disconnect()
        if bot_instance:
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
    app.router.add_get('/', root_handler)
    app.router.add_get('/health', health_check)
    app.router.add_get('/status', status_check)
    
    runner = web.AppRunner(app)
    await runner.setup()
    
    site = web.TCPSite(runner, HOST, PORT)
    await site.start()
    logger.info(f"🌐 Health check server running on port {PORT}")
    logger.info(f"🔗 Health URL: https://{BOT_USERNAME}.onrender.com/health")
    
    # ============================================
    # 🤖 বট চালু
    # ============================================
    try:
        await start_bot()
    except Exception as e:
        logger.error(f"❌ Bot error: {e}")
        logger.error(traceback.format_exc())
        raise

# ============================================
# 🛑 Graceful Shutdown
# ============================================
def handle_shutdown(signum, frame):
    """সিগন্যাল হ্যান্ডলার - বট বন্ধ করার জন্য"""
    logger.info(f"🛑 Received signal {signum}, shutting down gracefully...")
    sys.exit(0)

def handle_exception(exc_type, exc_value, exc_traceback):
    """অন্যন্য Exception হ্যান্ডলার"""
    logger.error("❌ Unhandled exception:")
    logger.error("".join(traceback.format_exception(exc_type, exc_value, exc_traceback)))

# ============================================
# 🏃‍♂️ Run
# ============================================
if __name__ == "__main__":
    # সিগন্যাল হ্যান্ডলার রেজিস্টার
    signal.signal(signal.SIGINT, handle_shutdown)
    signal.signal(signal.SIGTERM, handle_shutdown)
    
    # Exception হ্যান্ডলার
    sys.excepthook = handle_exception
    
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("🛑 Bot stopped by user!")
    except Exception as e:
        logger.error(f"❌ Fatal error: {e}")
        logger.error(traceback.format_exc())
        sys.exit(1)
