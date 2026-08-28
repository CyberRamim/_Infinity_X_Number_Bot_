import asyncio
import logging
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from bot.config import BOT_TOKEN

# 📊 Logger
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# 🤖 Bot
bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

# 📌 /start
@dp.message(Command("start"))
async def start_cmd(message: types.Message):
    await message.answer(
        f"✅ Hello {message.from_user.first_name}!\n"
        f"Your bot is working!\n"
        f"🆔 ID: {message.from_user.id}"
    )

# 📌 /ping
@dp.message(Command("ping"))
async def ping_cmd(message: types.Message):
    await message.answer("🏓 Pong!")

# 📌 অন্য সব মেসেজ
@dp.message()
async def echo(message: types.Message):
    await message.answer(f"You said: {message.text}")

# 🚀 Main
async def main():
    logger.info("🚀 Bot is starting...")
    try:
        await dp.start_polling(bot)
    except Exception as e:
        logger.error(f"❌ Error: {e}")

if __name__ == "__main__":
    asyncio.run(main())
