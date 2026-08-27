"""
📊 Traffic System
ফিচার: ইউজার ট্রাফিক রিপোর্ট দেখা
"""

from aiogram import Router, F, types
from aiogram.types import Message, CallbackQuery, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder
from datetime import datetime, timedelta
import logging

from bot.database import traffic_col

# ============================================
# 📊 Logger
# ============================================
logger = logging.getLogger(__name__)

# ============================================
# 🚀 রাউটার
# ============================================
router = Router()

# ============================================
# 📊 Traffic Command
# ============================================
@router.message(F.text == "📊 Traffic")
async def traffic_command(message: Message):
    """
    📊 ইউজার ট্রাফিক রিপোর্ট
    """
    user_id = message.from_user.id
    now = datetime.utcnow()
    
    # টাইম থ্রেশহোল্ড
    time_10m = now - timedelta(minutes=10)
    time_30m = now - timedelta(minutes=30)
    time_1h = now - timedelta(hours=1)
    time_today = now.replace(hour=0, minute=0, second=0, microsecond=0)
    
    # কাউন্ট
    count_10m = await traffic_col().count_documents({
        "user_id": user_id,
        "timestamp": {"$gte": time_10m}
    })
    count_30m = await traffic_col().count_documents({
        "user_id": user_id,
        "timestamp": {"$gte": time_30m}
    })
    count_1h = await traffic_col().count_documents({
        "user_id": user_id,
        "timestamp": {"$gte": time_1h}
    })
    count_today = await traffic_col().count_documents({
        "user_id": user_id,
        "timestamp": {"$gte": time_today}
    })
    
    # ট্রাফিক লেভেল
    if count_10m > 10:
        level = "🔥 HIGH"
        emoji = "⚠️"
    elif count_10m > 5:
        level = "🟡 MEDIUM"
        emoji = "⚡"
    else:
        level = "🟢 LOW"
        emoji = "✅"
    
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(
            text="🔄 Refresh",
            callback_data="refresh_traffic"
        )
    )
    builder.row(
        InlineKeyboardButton(
            text="⬅️ Back",
            callback_data="back_to_menu"
        )
    )
    
    await message.answer(
        f"📊 **Your Traffic Report**\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"🚀 Activity Level: `{level}` {emoji}\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"⏱ Last 10 Minutes: `{count_10m}` req\n"
        f"⏱ Last 30 Minutes: `{count_30m}` req\n"
        f"⏱ Last 1 Hour: `{count_1h}` req\n"
        f"📅 Today: `{count_today}` req\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"🕒 Updated: `{now.strftime('%I:%M %p')}`\n"
        f"━━━━━━━━━━━━━━━━━━━━━",
        reply_markup=builder.as_markup()
    )

# ============================================
# 🔄 Refresh Traffic
# ============================================
@router.callback_query(F.data == "refresh_traffic")
async def refresh_traffic(call: CallbackQuery):
    """
    🔄 ট্রাফিক রিফ্রেশ
    """
    await traffic_command(call.message)
