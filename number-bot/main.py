import asyncio
import logging
import os
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from aiohttp import web

# ============================================
# Logger
# ============================================
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# ============================================
# Config
# ============================================
from bot.config import BOT_TOKEN

# ============================================
# Bot + Dispatcher
# ============================================
bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

# ============================================
# Health Check Handler (Render-এর জন্য)
# ============================================
async def health_check(request):
    return web.Response(text="✅ Bot is running!", status=200)

# ============================================
# /start কমান্ড
# ============================================
@dp.message(Command("start"))
async def start_cmd(message: types.Message):
    await message.answer(
        f"✅ Hello {message.from_user.first_name}!\n"
        f"Your bot is working!\n"
        f"🆔 ID: {message.from_user.id}"
    )

# ============================================
# /ping কমান্ড
# ============================================
@dp.message(Command("ping"))
async def ping_cmd(message: types.Message):
    await message.answer("🏓 Pong!")

# ============================================
# অন্য সব মেসেজ
# ============================================
@dp.message()
async def echo(message: types.Message):
    await message.answer(f"You said: {message.text}")

# ============================================
# 🚀 Main Function (Web Server + Bot Polling)
# ============================================
async def main():
    # ওয়েব সার্ভার চালু (Render-এর জন্য)
    app = web.Application()
    app.router.add_get("/", health_check)
    app.router.add_get("/health", health_check)

    runner = web.AppRunner(app)
    await runner.setup()

    # Render-এর দেওয়া পোর্ট ব্যবহার করো
    port = int(os.environ.get("PORT", 10000))
    site = web.TCPSite(runner, "0.0.0.0", port)
    await site.start()

    logger.info(f"🌐 Web server running on port {port}")

    # বট পোলিং শুরু
    logger.info("🚀 Bot is starting...")
    try:
        await dp.start_polling(bot)
    except Exception as e:
        logger.error(f"❌ Bot error: {e}")

if __name__ == "__main__":
    asyncio.run(main())
