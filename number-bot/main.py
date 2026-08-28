"""
🚀 Main Entry Point - Render Optimized Version
ফিচার: বট চালু, হেলথ চেক, Render-এর জন্য পোর্ট বাইন্ডিং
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

from bot.config import BOT_TOKEN, BOT_USERNAME, OWNER_ID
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

# ============================================
# 🩺 Health Check Handler (Render-এর জন্য)
# ============================================
async def health_check(request):
    return web.Response(text=f"✅ {BOT_USERNAME} is Alive!", status=200)

# ============================================
# 📊 Status Check Handler
# ============================================
async def status_check(request):
    uptime = (datetime.utcnow() - start_time).total_seconds()
    hours = int(uptime // 3600)
    minutes = int((uptime % 3600) // 60)
    return web.json_response({
        "status": "running",
        "bot": f"@{BOT_USERNAME}",
        "owner_id": OWNER_ID,
        "database": "connected" if db.connected else "disconnected",
        "uptime": f"{hours}h {minutes}m",
        "started_at": start_time.isoformat()
    })

async def root_handler(request):
    return web.Response(text=f"🚀 {BOT_USERNAME} is running!\nVisit /health for status.", status=200)

# ============================================
# 🤖 Bot Start Function
# ============================================
async def start_bot():
    logger.info("=" * 60)
    logger.info(f"🚀 Starting {BOT_USERNAME}...")
    logger.info("=" * 60)
    
    # 📦 ডাটাবেস কানেক্ট
    try:
        await db.connect()
        logger.info("✅ Database connected successfully!")
    except Exception as e:
        logger.error(f"❌ Database connection failed: {e}")
        logger.error(traceback.format_exc())
        return

    # 🤖 Aiogram Setup
    try:
        from aiogram import Bot, Dispatcher
        from aiogram.client.default import DefaultBotProperties
        from aiogram.enums import ParseMode

        bot = Bot(
            token=BOT_TOKEN,
            default=DefaultBotProperties(parse_mode=ParseMode.MARKDOWN)
        )
        dp = Dispatcher()
        logger.info("✅ Bot and Dispatcher created successfully!")
    except Exception as e:
        logger.error(f"❌ Aiogram setup failed: {e}")
        logger.error(traceback.format_exc())
        return

    # 🛡️ Middleware Register
    try:
        from bot.middlewares import ForceJoinMiddleware, MaintenanceMiddleware
        dp.message.middleware(ForceJoinMiddleware())
        dp.callback_query.middleware(ForceJoinMiddleware())
        dp.message.middleware(MaintenanceMiddleware())
        dp.callback_query.middleware(MaintenanceMiddleware())
        logger.info("✅ Middleware registered successfully!")
    except Exception as e:
        logger.warning(f"⚠️ Middleware registration failed: {e}")

    # 📌 সব Handler Register
    try:
        from bot.handlers.admin.complete_integration import register_all_handlers
        register_all_handlers(dp)
        logger.info("✅ All handlers registered successfully!")
    except Exception as e:
        logger.error(f"❌ Handler registration failed: {e}")
        logger.error(traceback.format_exc())
        return

    logger.info("=" * 60)
    logger.info("✅ Bot is ready and waiting for updates!")
    logger.info(f"🤖 Bot: @{BOT_USERNAME}")
    logger.info(f"👑 Owner: {OWNER_ID}")
    logger.info("=" * 60)
    
    # ⏳ Polling Start
    try:
        await dp.start_polling(
            bot,
            skip_updates=True,
            allowed_updates=["message", "callback_query", "inline_query"]
        )
    except Exception as e:
        logger.error(f"❌ Polling error: {e}")
        logger.error(traceback.format_exc())
    finally:
        await db.disconnect()
        await bot.session.close()
        logger.info("🛑 Bot stopped!")

# ============================================
# 🏃‍♂️ Main Function
# ============================================
async def main():
    # 🖥️ Web Server (Render-এর জন্য পোর্ট ১০০০০)
    app = web.Application()
    app.router.add_get('/', root_handler)
    app.router.add_get('/health', health_check)
    app.router.add_get('/status', status_check)
    
    runner = web.AppRunner(app)
    await runner.setup()
    
    # Render-এর জন্য পোর্ট (১০০০০)
    port = int(os.environ.get("PORT", 10000))
    site = web.TCPSite(runner, "0.0.0.0", port)
    await site.start()
    logger.info(f"🌐 Health check server running on port {port}")
    
    # 🤖 বট চালু
    await start_bot()

# ============================================
# 🛑 Graceful Shutdown
# ============================================
def handle_shutdown(signum, frame):
    logger.info(f"🛑 Received signal {signum}, shutting down...")
    sys.exit(0)

# ============================================
# 🏃‍♂️ Run
# ============================================
if __name__ == "__main__":
    signal.signal(signal.SIGINT, handle_shutdown)
    signal.signal(signal.SIGTERM, handle_shutdown)
    
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("🛑 Bot stopped by user!")
    except Exception as e:
        logger.error(f"❌ Fatal error: {e}")
        sys.exit(1)
