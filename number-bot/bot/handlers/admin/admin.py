"""
👑 Admin Panel - Main
ফিচার: অ্যাডমিন অথোরাইজেশন, মেইন ড্যাশবোর্ড
"""

from aiogram import Router, F, types
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder
from datetime import datetime
import logging

from bot.database import users_col, settings_col, withdrawals_col, traffic_col, logs_col
from bot.config import OWNER_ID

logger = logging.getLogger(__name__)

# ============================================
# 🚀 রাউটার
# ============================================
router = Router()

# ============================================
# 🔑 Admin Check
# ============================================
async def is_admin(user_id: int) -> bool:
    """চেক করা ইউজার অ্যাডমিন কিনা"""
    if user_id == OWNER_ID:
        return True
    
    settings = await settings_col().find_one({"id": "bot_settings"})
    admins = settings.get("admins", [])
    return user_id in admins

# ============================================
# 👑 Admin Panel Command
# ============================================
@router.message(Command("admin"))
async def admin_panel(message: Message):
    """
    👑 অ্যাডমিন প্যানেল মেইন মেনু
    """
    if not await is_admin(message.from_user.id):
        await message.answer("🚫 You are not authorized to access this panel!")
        return
    
    # পরিসংখ্যান
    total_users = await users_col().count_documents({})
    banned_users = await users_col().count_documents({"banned": True})
    pending_withdraws = await withdrawals_col().count_documents({"status": "pending"})
    
    # মোট ব্যালেন্স
    pipeline = [{"$group": {"_id": None, "total": {"$sum": "$balance"}}}]
    cursor = users_col().aggregate(pipeline)
    balance_data = await cursor.to_list(1)
    total_balance = balance_data[0]['total'] if balance_data else 0.0
    
    settings = await settings_col().find_one({"id": "bot_settings"})
    admins = settings.get("admins", [])
    admin_count = len(admins) + 1  # +1 for Owner
    
    # বাটন
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text="📊 Dashboard", callback_data="admin_dashboard"),
        InlineKeyboardButton(text="👥 Users", callback_data="admin_users")
    )
    builder.row(
        InlineKeyboardButton(text="📱 Services", callback_data="admin_services"),
        InlineKeyboardButton(text="🌍 Countries", callback_data="admin_countries")
    )
    builder.row(
        InlineKeyboardButton(text="💸 Withdrawals", callback_data="admin_withdrawals"),
        InlineKeyboardButton(text="📢 Broadcast", callback_data="admin_broadcast")
    )
    builder.row(
        InlineKeyboardButton(text="⚙️ System", callback_data="admin_system"),
        InlineKeyboardButton(text="📝 Messages", callback_data="admin_messages")
    )
    builder.row(
        InlineKeyboardButton(text="👑 Admins", callback_data="admin_admins"),
        InlineKeyboardButton(text="📊 Traffic", callback_data="admin_traffic")
    )
    builder.row(
        InlineKeyboardButton(text="🛠 Maintenance", callback_data="admin_maintenance"),
        InlineKeyboardButton(text="💾 Backup", callback_data="admin_backup")
    )
    
    await message.answer(
        f"👑 **Admin Panel**\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"👥 Users: {total_users} | 🚫 Banned: {banned_users}\n"
        f"💰 Total Balance: ${total_balance:.2f}\n"
        f"💸 Pending WD: {pending_withdraws}\n"
        f"👑 Admins: {admin_count}\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"💡 Select an option:",
        reply_markup=builder.as_markup()
  )
