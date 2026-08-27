"""
📝 Message Management
ফিচার: সব সিস্টেম মেসেজ এডিট
"""

from aiogram import Router, F, types
from aiogram.types import Message, CallbackQuery, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from datetime import datetime
import logging

from bot.database import settings_col, logs_col
from bot.handlers.admin.admin import is_admin

logger = logging.getLogger(__name__)

# ============================================
# 🧠 FSM States
# ============================================
class MessageStates(StatesGroup):
    editing_message = State()

# ============================================
# 🚀 রাউটার
# ============================================
router = Router()

# ============================================
# 📝 Message Management
# ============================================
@router.callback_query(F.data == "admin_messages")
async def message_management(call: CallbackQuery):
    """
    📝 মেসেজ ম্যানেজমেন্ট মেনু
    """
    if not await is_admin(call.from_user.id):
        await call.answer("🚫 Unauthorized!")
        return
    
    builder = InlineKeyboardBuilder()
    
    messages = [
        ("welcome", "👋 Welcome"),
        ("force_join", "📢 Force Join"),
        ("maintenance", "🛠 Maintenance"),
        ("no_availability", "❌ No Availability"),
        ("withdraw_submitted", "💸 Withdraw Submitted"),
        ("withdraw_approved", "✅ Withdraw Approved"),
        ("withdraw_rejected", "❌ Withdraw Rejected")
    ]
    
    for key, name in messages:
        builder.row(
            InlineKeyboardButton(
                text=name,
                callback_data=f"admin_msg_edit_{key}"
            )
        )
    
    builder.row(
        InlineKeyboardButton(
            text="⬅️ Back",
            callback_data="admin_panel"
        )
    )
    
    await call.message.edit_text(
        f"📝 **Message Management**\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"💡 Select a message to edit:\n"
        f"━━━━━━━━━━━━━━━━━━━━━",
        reply_markup=builder.as_markup()
    )

# ============================================
# ✏️ Edit Message
# ============================================
@router.callback_query(F.data.startswith("admin_msg_edit_"))
async def edit_message_prompt(call: CallbackQuery, state: FSMContext):
    """
    ✏️ মেসেজ এডিট
    """
    if not await is_admin(call.from_user.id):
        await call.answer("🚫 Unauthorized!")
        return
    
    msg_key = call.data.replace("admin_msg_edit_", "")
    await state.update_data(msg_key=msg_key)
    await state.set_state(MessageStates.editing_message)
    
    settings = await settings_col().find_one({"id": "bot_settings"})
    current_msg = settings.get(f"msg_{msg_key}", "Not set")
    
    await call.message.answer(
        f"✏️ **Edit Message**\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"📌 Current:\n"
        f"{current_msg}\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"📝 Send new message below:"
    )

@router.message(MessageStates.editing_message)
async def save_message(message: Message, state: FSMContext):
    """
    💾 মেসেজ সেভ
    """
    if not await is_admin(message.from_user.id):
        return
    
    data = await state.get_data()
    msg_key = data.get("msg_key")
    
    if not msg_key:
        await message.answer("❌ Error! Please try again.")
        return
    
    new_text = message.text or "📷 Media Message"
    
    await settings_col().update_one(
        {"id": "bot_settings"},
        {"$set": {f"msg_{msg_key}": new_text}}
    )
    
    await logs_col().insert_one({
        "action": "message_updated",
        "admin_id": message.from_user.id,
        "details": f"Updated message: {msg_key}",
        "timestamp": datetime.utcnow()
    })
    
    await message.answer(f"✅ Message `{msg_key}` updated successfully!")
    await state.clear()
