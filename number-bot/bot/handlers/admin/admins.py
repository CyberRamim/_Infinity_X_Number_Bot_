"""
👑 Admin Management
ফিচার: অ্যাডমিন অ্যাড/রিমুভ (শুধু ওনার)
"""

from aiogram import Router, F, types
from aiogram.types import Message, CallbackQuery, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from datetime import datetime
import logging

from bot.database import settings_col, logs_col
from bot.config import OWNER_ID
from bot.handlers.admin.admin import is_admin

logger = logging.getLogger(__name__)

# ============================================
# 🧠 FSM States
# ============================================
class AdminMgmtStates(StatesGroup):
    adding_admin = State()

# ============================================
# 🚀 রাউটার
# ============================================
router = Router()

# ============================================
# 👑 Admin Management
# ============================================
@router.callback_query(F.data == "admin_admins")
async def admin_management(call: CallbackQuery):
    """
    👑 অ্যাডমিন ম্যানেজমেন্ট
    """
    # শুধু ওনার
    if call.from_user.id != OWNER_ID:
        await call.answer("🚫 Only Owner can manage admins!", show_alert=True)
        return
    
    settings = await settings_col().find_one({"id": "bot_settings"})
    admins = settings.get("admins", [])
    
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(
            text="➕ Add Admin",
            callback_data="admin_add_admin"
        )
    )
    
    for admin_id in admins:
        builder.row(
            InlineKeyboardButton(
                text=f"🗑 Remove {admin_id}",
                callback_data=f"admin_remove_admin_{admin_id}"
            )
        )
    
    builder.row(
        InlineKeyboardButton(
            text="⬅️ Back",
            callback_data="admin_panel"
        )
    )
    
    text = f"👑 **Admin Management**\n━━━━━━━━━━━━━━━━━━━━━\n"
    text += f"👑 Owner: `{OWNER_ID}`\n"
    text += f"👥 Admins: {len(admins)}\n━━━━━━━━━━━━━━━━━━━━━\n"
    
    if admins:
        text += "📌 Current Admins:\n"
        for adm_id in admins:
            text += f"🔹 `{adm_id}`\n"
    else:
        text += "📭 No sub-admins.\n"
    
    await call.message.edit_text(text, reply_markup=builder.as_markup())

# ============================================
# ➕ Add Admin
# ============================================
@router.callback_query(F.data == "admin_add_admin")
async def add_admin_prompt(call: CallbackQuery, state: FSMContext):
    """
    ➕ অ্যাডমিন যোগ
    """
    if call.from_user.id != OWNER_ID:
        await call.answer("🚫 Only Owner!", show_alert=True)
        return
    
    await state.set_state(AdminMgmtStates.adding_admin)
    
    await call.message.answer(
        f"➕ **Add Admin**\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"📝 Send the Telegram User ID:\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"✏️ Send:"
    )

@router.message(AdminMgmtStates.adding_admin)
async def add_admin_save(message: Message, state: FSMContext):
    """
    ➕ অ্যাডমিন সেভ
    """
    if message.from_user.id != OWNER_ID:
        return
    
    if not message.text.isdigit():
        await message.answer("❌ Invalid ID! Send a numeric ID.")
        return
    
    new_admin = int(message.text)
    
    if new_admin == OWNER_ID:
        await message.answer("❌ Owner is already admin!")
        return
    
    await settings_col().update_one(
        {"id": "bot_settings"},
        {"$addToSet": {"admins": new_admin}}
    )
    
    await logs_col().insert_one({
        "action": "admin_added",
        "admin_id": message.from_user.id,
        "details": f"Added admin: {new_admin}",
        "timestamp": datetime.utcnow()
    })
    
    await message.answer(f"✅ User `{new_admin}` is now an Admin!")
    await state.clear()

# ============================================
# 🗑 Remove Admin
# ============================================
@router.callback_query(F.data.startswith("admin_remove_admin_"))
async def remove_admin(call: CallbackQuery):
    """
    🗑 অ্যাডমিন রিমুভ
    """
    if call.from_user.id != OWNER_ID:
        await call.answer("🚫 Only Owner!", show_alert=True)
        return
    
    target_id = int(call.data.replace("admin_remove_admin_", ""))
    
    if target_id == OWNER_ID:
        await call.answer("❌ Cannot remove Owner!", show_alert=True)
        return
    
    await settings_col().update_one(
        {"id": "bot_settings"},
        {"$pull": {"admins": target_id}}
    )
    
    await logs_col().insert_one({
        "action": "admin_removed",
        "admin_id": call.from_user.id,
        "details": f"Removed admin: {target_id}",
        "timestamp": datetime.utcnow()
    })
    
    await call.answer(f"✅ Admin `{target_id}` removed!")
    await admin_management(call)
