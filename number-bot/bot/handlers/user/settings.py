"""
⚙️ User Settings
ফিচার: প্রোফাইল দেখা, ইউজার সেটিংস
"""

from aiogram import Router, F, types
from aiogram.types import Message, CallbackQuery, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder
from datetime import datetime
import logging

from bot.database import users_col

logger = logging.getLogger(__name__)

# ============================================
# 🚀 রাউটার
# ============================================
router = Router()

# ============================================
# 👤 Profile Command
# ============================================
@router.message(F.text == "👤 Profile")
async def profile_command(message: Message):
    """
    👤 ইউজারের প্রোফাইল
    """
    user = await users_col().find_one({"user_id": message.from_user.id})
    
    if not user:
        await message.answer("❌ User not found! Please /start again.")
        return
    
    join_date = user.get("join_date")
    if join_date:
        join_date = join_date.strftime("%B %d, %Y at %I:%M %p")
    else:
        join_date = "N/A"
    
    status = "✅ Active" if not user.get("banned", False) else "🚫 Banned"
    
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(
            text="🔄 Refresh",
            callback_data="refresh_profile"
        )
    )
    builder.row(
        InlineKeyboardButton(
            text="⬅️ Back",
            callback_data="back_to_menu"
        )
    )
    
    await message.answer(
        f"👤 **Your Profile**\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"🆔 ID: `{user['user_id']}`\n"
        f"👤 Name: {user.get('first_name', 'N/A')}\n"
        f"📧 Username: @{user.get('username', 'N/A')}\n"
        f"💰 Balance: ${user.get('balance', 0):.2f}\n"
        f"🎁 Referrals: {user.get('ref_count', 0)}\n"
        f"📲 Numbers Used: {user.get('total_numbers', 0)}\n"
        f"🔑 OTP Received: {user.get('total_otp', 0)}\n"
        f"🚦 Status: {status}\n"
        f"📅 Joined: {join_date}\n"
        f"━━━━━━━━━━━━━━━━━━━━━",
        reply_markup=builder.as_markup()
    )

# ============================================
# 🔄 Refresh Profile
# ============================================
@router.callback_query(F.data == "refresh_profile")
async def refresh_profile(call: CallbackQuery):
    """
    🔄 প্রোফাইল রিফ্রেশ
    """
    await profile_command(call.message)
