"""
📋 Logs Viewer
ফিচার: অ্যাডমিন অ্যাকশন লগ দেখানো
"""

from aiogram import Router, F, types
from aiogram.types import CallbackQuery, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder
from datetime import datetime, timedelta
import logging

from bot.database import logs_col
from bot.handlers.admin.admin import is_admin

logger = logging.getLogger(__name__)

# ============================================
# 🚀 রাউটার
# ============================================
router = Router()

# ============================================
# 📋 Logs Viewer
# ============================================
@router.callback_query(F.data == "admin_logs")
async def admin_logs(call: CallbackQuery):
    """
    📋 লগ ভিউয়ার
    """
    if not await is_admin(call.from_user.id):
        await call.answer("🚫 Unauthorized!")
        return
    
    # গত ২৪ ঘন্টার লগ
    since = datetime.utcnow() - timedelta(hours=24)
    logs = await logs_col().find({"timestamp": {"$gte": since}}).sort("timestamp", -1).limit(20).to_list(None)
    
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(
            text="🔄 Refresh",
            callback_data="admin_logs"
        )
    )
    builder.row(
        InlineKeyboardButton(
            text="🗑 Clear Logs",
            callback_data="admin_logs_clear"
        )
    )
    builder.row(
        InlineKeyboardButton(
            text="⬅️ Back",
            callback_data="admin_panel"
        )
    )
    
    text = f"📋 **System Logs**\n━━━━━━━━━━━━━━━━━━━━━\n"
    text += f"📅 Last 24 Hours\n━━━━━━━━━━━━━━━━━━━━━\n"
    
    if logs:
        for log in logs[:10]:
            action = log.get("action", "unknown")
            admin = log.get("admin_id", "N/A")
            details = log.get("details", "")
            time = log.get("timestamp", datetime.utcnow()).strftime("%I:%M %p")
            
            text += f"🔹 {action} — {time}\n"
            text += f"   👤 {admin}\n"
            text += f"   📝 {details}\n\n"
    else:
        text += "📭 No logs found.\n"
    
    await call.message.edit_text(text, reply_markup=builder.as_markup())
