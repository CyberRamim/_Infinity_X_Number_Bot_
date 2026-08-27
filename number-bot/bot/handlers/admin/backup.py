"""
💾 Backup & Restore System
ফিচার: ডাটাবেস ব্যাকআপ ও রিস্টোর
"""

from aiogram import Router, F, types
from aiogram.types import CallbackQuery, InlineKeyboardButton, Document
from aiogram.utils.keyboard import InlineKeyboardBuilder
from datetime import datetime
import logging
import json
import io

from bot.database import (
    users_col, settings_col, services_col, countries_col,
    inventory_col, withdrawals_col, traffic_col, logs_col
)
from bot.handlers.admin.admin import is_admin

logger = logging.getLogger(__name__)

# ============================================
# 🚀 রাউটার
# ============================================
router = Router()

# ============================================
# 💾 Backup Menu
# ============================================
@router.callback_query(F.data == "admin_backup")
async def admin_backup(call: CallbackQuery):
    """
    💾 ব্যাকআপ মেনু
    """
    if not await is_admin(call.from_user.id):
        await call.answer("🚫 Unauthorized!")
        return
    
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(
            text="💾 Create Backup",
            callback_data="admin_backup_create"
        )
    )
    builder.row(
        InlineKeyboardButton(
            text="♻️ Restore Backup",
            callback_data="admin_backup_restore"
        )
    )
    builder.row(
        InlineKeyboardButton(
            text="⬅️ Back",
            callback_data="admin_panel"
        )
    )
    
    await call.message.edit_text(
        f"💾 **Backup & Restore**\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"💡 Create a backup of all data.\n"
        f"♻️ Restore from a backup file.\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"⚠️ Restore will overwrite current data!",
        reply_markup=builder.as_markup()
    )

# ============================================
# 💾 Create Backup
# ============================================
@router.callback_query(F.data == "admin_backup_create")
async def admin_backup_create(call: CallbackQuery):
    """
    💾 ব্যাকআপ তৈরি
    """
    if not await is_admin(call.from_user.id):
        await call.answer("🚫 Unauthorized!")
        return
    
    await call.message.edit_text(
        f"⏳ **Creating Backup...**\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"📊 Collecting data from database...\n"
        f"━━━━━━━━━━━━━━━━━━━━━"
    )
    
    # ডাটা কালেক্ট
    data = {
        "backup_date": datetime.utcnow().isoformat(),
        "version": "1.0",
        "collections": {}
    }
    
    collections = {
        "users": await users_col().find().to_list(None),
        "settings": await settings_col().find().to_list(None),
        "services": await services_col().find().to_list(None),
        "countries": await countries_col().find().to_list(None),
        "inventory": await inventory_col().find().to_list(None),
        "withdrawals": await withdrawals_col().find().to_list(None),
        "traffic": await traffic_col().find().to_list(None),
        "logs": await logs_col().find({"timestamp": {"$gte": datetime.utcnow() - timedelta(days=7)}}).to_list(None)
    }
    
    # BSON ObjectId কে স্ট্রিংয়ে কনভার্ট
    for col_name, docs in collections.items():
        for doc in docs:
            if "_id" in doc:
                doc["_id"] = str(doc["_id"])
        data["collections"][col_name] = docs
    
    # JSON ফাইল তৈরি
    json_str = json.dumps(data, default=str, indent=2)
    file_obj = io.BytesIO(json_str.encode('utf-8'))
    
    # ফাইল সেন্ড
    await call.message.answer_document(
        document=types.input_file.BufferedInputFile(
            file_obj.getvalue(),
            filename=f"backup_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}.json"
        ),
        caption=f"💾 **Backup Created!**\n━━━━━━━━━━━━━━━━━━━━━\n📅 Date: {datetime.utcnow().strftime('%B %d, %Y')}\n⏰ Time: {datetime.utcnow().strftime('%I:%M %p')}\n━━━━━━━━━━━━━━━━━━━━━"
    )
    
    await admin_backup(call)
