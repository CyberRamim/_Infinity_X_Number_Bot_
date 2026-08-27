"""
🎁 Referral System
ফিচার: রেফার লিংক, কাউন্ট, রিওয়ার্ড
"""

from aiogram import Router, F, types
from aiogram.types import Message, CallbackQuery, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder
from datetime import datetime
import logging

from bot.database import users_col, settings_col, referrals_col

# ============================================
# 📊 Logger
# ============================================
logger = logging.getLogger(__name__)

# ============================================
# 🚀 রাউটার
# ============================================
router = Router()

# ============================================
# 🎁 Referral Command
# ============================================
@router.message(F.text == "🎁 Refer")
async def referral_command(message: Message):
    """
    🎁 রেফারেল সিস্টেম দেখানো
    """
    user = await users_col().find_one({"user_id": message.from_user.id})
    
    if not user:
        await message.answer("❌ User not found! Please /start again.")
        return
    
    settings = await settings_col().find_one({"id": "bot_settings"})
    reward = settings.get("referral_reward", 0.50)
    
    # বটের ইউজারনেম
    from bot.config import BOT_USERNAME
    bot_username = BOT_USERNAME or "Infinity_X_Number_Bot"
    
    ref_link = f"https://t.me/{bot_username}?start=ref_{message.from_user.id}"
    
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(
            text="📋 Copy Link",
            callback_data=f"copy_ref_{ref_link}"
        )
    )
    builder.row(
        InlineKeyboardButton(
            text="👥 Top Referrers",
            callback_data="top_referrers"
        )
    )
    builder.row(
        InlineKeyboardButton(
            text="⬅️ Back",
            callback_data="back_to_menu"
        )
    )
    
    await message.answer(
        f"🎁 **Referral System**\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"👥 Your Referrals: **{user.get('ref_count', 0)}**\n"
        f"💰 Per Refer Reward: **${reward:.2f}**\n"
        f"💵 Total Earned: **${user.get('ref_earnings', 0):.2f}**\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"📎 Your Referral Link:\n"
        f"`{ref_link}`\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"💡 Share this link with friends!\n"
        f"🎉 You get ${reward:.2f} per referral!",
        reply_markup=builder.as_markup()
    )

# ============================================
# 📋 Copy Referral Link
# ============================================
@router.callback_query(F.data.startswith("copy_ref_"))
async def copy_referral(call: CallbackQuery):
    """
    📋 রেফার লিংক কপি
    """
    link = call.data.replace("copy_ref_", "")
    await call.answer(f"✅ Referral link copied!", show_alert=True)

# ============================================
# 👥 Top Referrers
# ============================================
@router.callback_query(F.data == "top_referrers")
async def top_referrers(call: CallbackQuery):
    """
    👥 টপ রেফারার লিস্ট
    """
    top_users = await users_col().find(
        {"ref_count": {"$gt": 0}}
    ).sort("ref_count", -1).limit(10).to_list(None)
    
    if not top_users:
        await call.answer("📭 No referrals yet!", show_alert=True)
        return
    
    text = f"🏆 **Top Referrers**\n━━━━━━━━━━━━━━━━━━━━━\n"
    
    for idx, user in enumerate(top_users, 1):
        name = user.get("first_name", "User")
        count = user.get("ref_count", 0)
        text += f"{idx}. {name} — {count} referrals\n"
    
    text += f"━━━━━━━━━━━━━━━━━━━━━"
    
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(
            text="⬅️ Back",
            callback_data="referral"
        )
    )
    
    await call.message.edit_text(text, reply_markup=builder.as_markup())
