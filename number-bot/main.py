import asyncio
import logging
import sys
import os
import signal
from datetime import datetime
from aiohttp import web

# Python Path Setup
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from bot.config import BOT_TOKEN, BOT_USERNAME, OWNER_ID
from bot.database import db

# Logger
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

start_time = datetime.utcnow()

# ---------- Health Check ----------
async def health_check(request):
    return web.Response(text=f"✅ {BOT_USERNAME} is Alive!", status=200)

async def status_check(request):
    uptime = int((datetime.utcnow() - start_time).total_seconds())
    h, m = divmod(uptime, 3600)
    m, s = divmod(m, 60)
    return web.json_response({
        "status": "running",
        "bot": f"@{BOT_USERNAME}",
        "owner": OWNER_ID,
        "db": "connected" if db.connected else "disconnected",
        "uptime": f"{h}h {m}m {s}s"
    })

async def root_handler(request):
    return web.Response(text=f"🚀 {BOT_USERNAME} is running!", status=200)

# ---------- Bot Start ----------
async def start_bot():
    logger.info("=" * 50)
    logger.info(f"🚀 Starting {BOT_USERNAME}...")
    await db.connect()
    
    from aiogram import Bot, Dispatcher
    from aiogram.client.default import DefaultBotProperties
    from aiogram.enums import ParseMode
    
    bot = Bot(token=BOT_TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.MARKDOWN))
    dp = Dispatcher()
    
    # Middleware (চালু রাখলাম)
    from bot.middlewares import ForceJoinMiddleware, MaintenanceMiddleware
    dp.message.middleware(ForceJoinMiddleware())
    dp.callback_query.middleware(ForceJoinMiddleware())
    dp.message.middleware(MaintenanceMiddleware())
    dp.callback_query.middleware(MaintenanceMiddleware())
    
    # Handlers Register
    from bot.handlers.admin.complete_integration import register_all_handlers
    register_all_handlers(dp)
    
    logger.info("✅ Bot is ready!")
    await dp.start_polling(bot, skip_updates=True, allowed_updates=["message", "callback_query"])

# ---------- Main ----------
async def main():
    app = web.Application()
    app.router.add_get('/', root_handler)
    app.router.add_get('/health', health_check)
    app.router.add_get('/status', status_check)
    
    runner = web.AppRunner(app)
    await runner.setup()
    
    port = int(os.environ.get("PORT", 10000))
    site = web.TCPSite(runner, "0.0.0.0", port)
    await site.start()
    logger.info(f"🌐 Web server running on port {port}")
    
    await start_bot()

# ---------- Shutdown ----------
def handle_shutdown(signum, frame):
    logger.info("🛑 Shutting down...")
    sys.exit(0)

if __name__ == "__main__":
    signal.signal(signal.SIGINT, handle_shutdown)
    signal.signal(signal.SIGTERM, handle_shutdown)
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("🛑 Stopped by user")
    except Exception as e:
        logger.error(f"❌ Fatal: {e}")
        sys.exit(1)
