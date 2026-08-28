"""
🚀 Infinity X Number Bot - Main Entry Point
ফিচার: বট চালু, হেলথ চেক, মিডলওয়্যার, হ্যান্ডলার রেজিস্টার
"""

import asyncio
import logging
import sys
import os
from aiohttp import web
import signal
import traceback
from datetime import datetime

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
start_time = datetime.utcnow()

# ============================================
# 🩺 Health Check Handler
# ============================================
async def health_check(request):
    """Render-কে জানায় বট লাইভ আছে"""
    return web.Response(
        text="✅ Infinity X Number Bot is Alive!",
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
        "bot": "@Infinity_X_Number_Bot",
        "database": "connected" if db.connected else "disconnected",
        "uptime": f"{hours}h {minutes}m",
        "started_at": start_time.isoformat(),
        "version": "2.0.0"
    })

# ============================================
# 🩺 Root Handler
# ============================================
async def root_handler(request):
    return web.Response(
        text="🚀 Infinity X Number Bot is running!\nVisit /health for status.",
        status=200
    )

# ============================================
# 🤖 Bot Start Function
# ============================================
async def start_bot():
    """বট চালানো"""
    global bot_instance, dp_instance
    
    logger.info("=" * 50)
    logger.info("🚀 Starting Infinity X Number Bot...")
    logger.info("=" * 50)
    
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
    # 🛡️ Middleware Register
    # ============================================
    try:
        dp_instance.message.middleware(ForceJoinMiddleware())
        dp_instance.callback_query.middleware(ForceJoinMiddleware())
        dp_instance.message.middleware(MaintenanceMiddleware())
        dp_instance.callback_query.middleware(MaintenanceMiddleware())
        logger.info("✅ Middleware registered successfully!")
    except Exception as e:
        logger.error(f"❌ Middleware registration failed: {e}")
        logger.error(traceback.format_exc())
        return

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

    logger.info("=" * 50)
    logger.info("✅ Bot is ready and waiting for updates!")
    logger.info(f"🤖 Bot: @Infinity_X_Number_Bot")
    logger.info(f"🆔 ID: {BOT_TOKEN[:10]}...")
    logger.info("=" * 50)
    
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
    
    # Render-এর জন্য পোর্ট
    port = int(os.environ.get("PORT", 8000))
    site = web.TCPSite(runner, '0.0.0.0', port)
    await site.start()
    logger.info(f"🌐 Health check server running on port {port}")
    logger.info(f"🔗 Health URL: https://infinity-x-number-bot.onrender.com/health")
    
    # ============================================
    # 🤖 বট চালু (একই লুপে)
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
        logger.error(traceback.format_exc())
        sys.exit(1)
