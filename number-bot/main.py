import asyncio
import logging
import os
import sys
from aiohttp import web
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command

# ============================================
# Python Path Setup
# ============================================
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from bot.config import BOT_TOKEN
from bot.database import db

# ============================================
# Logger
# ============================================
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# ============================================
# Bot + Dispatcher
# ============================================
bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

# ============================================
# Health Check (Render-এর জন্য)
# ============================================
async def health_check(request):
    return web.Response(text="✅ Bot is running!", status=200)

# ============================================
# /start কমান্ড (ইউজার রেজিস্ট্রেশন + মেইন মেনু)
# ============================================
@dp.message(Command("start"))
async def start_cmd(message: types.Message):
    from bot.handlers.user.start import start_command
    await start_command(message)

# ============================================
# /ping কমান্ড (হেলথ চেক)
# ============================================
@dp.message(Command("ping"))
async def ping_cmd(message: types.Message):
    await message.answer("🏓 Pong!")

# ============================================
# অন্যান্য সব হ্যান্ডলার (USA Name, 2FA, Number, Admin...)
# ============================================
async def register_all_handlers():
    from bot.handlers.admin.complete_integration import register_all_handlers as admin_register
    admin_register(dp)

# ============================================
# 🚀 Main Function (Web Server + Bot Polling)
# ============================================
async def main():
    # ডাটাবেস কানেক্ট
    await db.connect()
    logger.info("✅ Database connected!")

    # সব হ্যান্ডলার রেজিস্টার
    await register_all_handlers()
    logger.info("✅ All handlers registered!")

    # ওয়েব সার্ভার (Render-এর জন্য)
    app = web.Application()
    app.router.add_get("/", health_check)
    app.router.add_get("/health", health_check)

    runner = web.AppRunner(app)
    await runner.setup()

    port = int(os.environ.get("PORT", 10000))
    site = web.TCPSite(runner, "0.0.0.0", port)
    await site.start()

    logger.info(f"🌐 Web server running on port {port}")
    logger.info("🚀 Bot is starting...")

    # বট পোলিং শুরু
    try:
        await dp.start_polling(bot)
    except Exception as e:
        logger.error(f"❌ Bot error: {e}")
    finally:
        await db.disconnect()

if __name__ == "__main__":
    asyncio.run(main())
