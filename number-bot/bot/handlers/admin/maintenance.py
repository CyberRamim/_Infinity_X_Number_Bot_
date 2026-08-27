"""
🛠 Maintenance Mode
ফিচার: চালু/বন্ধ + মেসেজ এডিট
"""

from aiogram import Router, F, types
from aiogram.types import Message, CallbackQuery, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder
from datetime import datetime
import logging

from bot.database import settings_col, logs_col
from bot.handlers.admin.admin import is_admin

logger = logging.getLogger(__name__)

# ============================================
# 🚀 রাউটার
# ============================================
router = Router()

# ============================================
# 🛠 Maintenance Menu
# ============================================
@router.callback_query(F.data == "admin_maintenance")
async def maintenance_menu(call: CallbackQuery):
    """
    🛠 মেইনটেন্যান্স মেনু
    """
    if not await is_admin(call.from_user.id):
        await call.answer("🚫 Unauthorized!")
        return
    
    settings = await settings_col().find_one({"id": "bot_settings"})
    maintenance = settings.get("maintenance", False)
    msg = settings.get("msg_maintenance", "🛠 Bot is under maintenance. Please try again later.")
    
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(
            text=f"🔘 Maintenance: {'ON' if maintenance else 'OFF'}",
            callback_data="admin_maint_toggle"
        )
    )
    builder.row(
        InlineKeyboardButton(
            text="✏️ Edit Message",
            callback_data="admin_maint_edit"
        )
    )
    builder.row(
        InlineKeyboardButton(
            text="⬅️ Back",
            callback_data="admin_panel"
        )
    )
    
    await call.message.edit_text(
        f"🛠 **Maintenance Mode**\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"Status: {'🔴 ON' if maintenance else '🟢 OFF'}\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"📝 Message:\n"
        f"{msg}\n"
        f"━━━━━━━━━━━━━━━━━━━━━",
        reply_markup=builder.as_markup()
    )

# ============================================
# 🔘 Toggle Maintenance
# ============================================
@router.callback_query(F.data == "admin_maint_toggle")
async def maintenance_toggle(call: CallbackQuery):
    """
    🔘 মেইনটেন্যান্স টগল
    """
    if not await is_admin(call.from_user.id):
        await call.answer("🚫 Unauthorized!")
        return
    
    settings = await settings_col().find_one({"id": "bot_settings"})
    new_status = not settings.get("maintenance", False)
    
    await settings_col().update_one(
        {"id": "bot_settings"},
        {"$set": {"maintenance": new_status}}
    )
    
    await logs_col().insert_one({
        "action": "maintenance_toggled",
        "admin_id": call.from_user.id,
        "details": f"Maintenance {'enabled' if new_status else 'disabled'}",
        "timestamp": datetime.utcnow()
    })
    
    await call.answer(f"✅ Maintenance {'ON' if new_status else 'OFF'}!")
    await maintenance_menu(call)
