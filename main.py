import logging
import asyncio
from aiogram import Bot, Dispatcher, executor, types
from aiogram.contrib.fsm_storage.memory import MemoryStorage
from aiohttp import web

# Import Config & Database
from config import BOT_TOKEN
from database import db

# Import All Handlers & Middlewares
from handlers.middleware import ThrottlingMiddleware
from handlers.user_menu import register_user_handlers
from handlers.number_flow import register_number_flow_handlers
from handlers.tools import register_tools_handlers
from handlers.admin_panel import register_admin_handlers

# ==============================================================================
# LOGGING CONFIGURATION
# ==============================================================================
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO
)
logger = logging.getLogger("InfinityXBot")

# ==============================================================================
# BOT & DISPATCHER INITIALIZATION
# ==============================================================================
storage = MemoryStorage()
bot = Bot(token=BOT_TOKEN, parse_mode=types.ParseMode.HTML)
dp = Dispatcher(bot, storage=storage)

# ==============================================================================
# RENDER 24/7 KEEP-ALIVE WEB SERVER (HEALTH CHECK ENDPOINT)
# ==============================================================================
async def handle_ping(request):
    """
    HTTP Health check endpoint to keep Render web service alive 24/7 via UptimeRobot.
    """
    return web.Response(text="🚀 Infinity X OTP Bot is running smoothly 24/7!", status=200)

async def start_web_server():
    """
    Starts aiohttp web server on port bound by Render environment.
    """
    app = web.Application()
    app.router.add_get("/", handle_ping)
    app.router.add_get("/health", handle_ping)
    
    runner = web.AppRunner(app)
    await runner.setup()
    
    # Render assigns port dynamically via environment variable, defaults to 8080
    import os
    port = int(os.environ.get("PORT", 8080))
    site = web.TCPSite(runner, "0.0.0.0", port)
    await site.start()
    logger.info(f"🌐 24/7 Keep-Alive Web Server successfully started on port {port} 🚀")

# ==============================================================================
# LIFECYCLE STARTUP & SHUTDOWN HOOKS
# ==============================================================================
async def on_startup(dispatcher: Dispatcher):
    """
    Executed when the Telegram bot starts up.
    """
    logger.info("==================================================")
    logger.info("🚀 INITIALIZING INFINITY X OTP BOT MODULES...")
    logger.info("==================================================")
    
    # 1. Register Anti-Spam & Maintenance Middleware
    dp.middleware.setup(ThrottlingMiddleware(limit=2.0))
    logger.info("🛡️ Anti-Spam Throttling Middleware loaded successfully.")

    # 2. Register All Component Handlers
    register_user_handlers(dispatcher)
    register_number_flow_handlers(dispatcher)
    register_tools_handlers(dispatcher)
    register_admin_handlers(dispatcher)
    logger.info("🎛️ All User, Number Flow, Tools, and Admin Handlers registered.")

    # 3. Initialize Database Indexes & Default Global Settings
    await db.get_settings()
    logger.info("☁️ MongoDB Atlas Cloud Database connected & synced.")

    # 4. Start Render Keep-Alive Background Web Server
    asyncio.create_task(start_web_server())
    
    # 5. Notify Owner on Telegram (Optional)
    from config import OWNER_ID
    try:
        await bot.send_message(
            OWNER_ID, 
            "<b>🚀 BOT STARTED SUCCESSFULLY! ⚡</b>\n\n<i>All systems are online, multi-ranges are active, and the 24/7 polling engine is running. Boss, you're good to go!</i> 🙏",
            parse_mode="HTML"
        )
    except Exception as e:
        logger.warning(f"Could not send startup notification to owner: {e}")

    logger.info("==================================================")
    logger.info("✨ BOT IS FULLY LIVE & READY FOR USERS! 🎯")
    logger.info("==================================================")

async def on_shutdown(dispatcher: Dispatcher):
    """
    Executed cleanly when bot shuts down.
    """
    logger.warning("⚠️ Shutting down Infinity X Bot...")
    await bot.close()
    await storage.close()
    logger.info("🛑 Bot stopped cleanly. Goodbye!")

# ==============================================================================
# MAIN EXECUTION ENTRY POINT
# ==============================================================================
if __name__ == "__main__":
    try:
        executor.start_polling(
            dp, 
            skip_updates=True, 
            on_startup=on_startup, 
            on_shutdown=on_shutdown
        )
    except (KeyboardInterrupt, SystemExit):
        logger.info("Bot stopped manually via keyboard interrupt.")
