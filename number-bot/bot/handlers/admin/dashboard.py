"""
📊 Admin Dashboard
ফিচার: সম্পূর্ণ পরিসংখ্যান
"""

from aiogram import Router, F, types
from aiogram.types import CallbackQuery, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder
from datetime import datetime, timedelta
import logging

from bot.database import users_col, settings_col, withdrawals_col, traffic_col, logs_col
from bot.handlers.admin.admin import is_admin

logger = logging.getLogger(__name__)

# ============================================
# 🚀 রাউটার
# ============================================
router = Router()

# ============================================
# 📊 Dashboard
# ============================================
@router.callback_query(F.data == "admin_dashboard")
async def admin_dashboard(call: CallbackQuery):
    """
    📊 অ্যাডমিন ড্যাশবোর্ড
    """
    if not await is_admin(call.from_user.id):
        await call.answer("🚫 Unauthorized!")
        return
    
    now = datetime.utcnow()
    today = now.replace(hour=0, minute=0, second=0, microsecond=0)
    
    # ইউজার পরিসংখ্যান
    total_users = await users_col().count_documents({})
    banned_users = await users_col().count_documents({"banned": True})
    active_users = total_users - banned_users
    today_users = await users_col().count_documents({"join_date": {"$gte": today}})
    
    # ব্যালেন্স
    pipeline = [{"$group": {"_id": None, "total": {"$sum": "$balance"}}}]
    cursor = users_col().aggregate(pipeline)
    balance_data = await cursor.to_list(1)
    total_balance = balance_data[0]['total'] if balance_data else 0.0
    
    # উইথড্র
    pending_wd = await withdrawals_col().count_documents({"status": "pending"})
    approved_wd = await withdrawals_col().count_documents({"status": "approved"})
    rejected_wd = await withdrawals_col().count_documents({"status": "rejected"})
    
    # ট্রাফিক
    today_traffic = await traffic_col().count_documents({"timestamp": {"$gte": today}})
    
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text="🔄 Refresh", callback_data="admin_dashboard"),
        InlineKeyboardButton(text="⬅️ Back", callback_data="admin_panel")
    )
    
    await call.message.edit_text(
        f"📊 **Admin Dashboard**\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"👥 **Users**\n"
        f"   ├─ Total: {total_users}\n"
        f"   ├─ Active: {active_users}\n"
        f"   ├─ Banned: {banned_users}\n"
        f"   └─ Today: {today_users}\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"💰 **Finance**\n"
        f"   ├─ Total Balance: ${total_balance:.2f}\n"
        f"   └─ Pending WD: {pending_wd}\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"📊 **Traffic**\n"
        f"   └─ Today: {today_traffic}\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"🕒 Updated: {now.strftime('%I:%M %p')}",
        reply_markup=builder.as_markup()
)
