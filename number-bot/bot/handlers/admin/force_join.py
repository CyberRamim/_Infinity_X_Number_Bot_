"""
📢 Force Join Settings
ফিচার: চ্যানেল অ্যাড/রিমুভ/টগল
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
class ForceJoinStates(StatesGroup):
    adding_channel = State()

# ============================================
# 🚀 রাউটার
# ============================================
router = Router()

# ============================================
# 📢 Force Join Menu
# ============================================
@router.callback_query(F.data == "admin_force_join")
async def force_join_menu(call: CallbackQuery):
    """
    📢 ফোর্স জয়েন মেনু
    """
    if not await is_admin(call.from_user.id):
        await call.answer("🚫 Unauthorized!")
        return
    
    settings = await settings_col().find_one({"id": "bot_settings"})
    force_join = settings.get("force_join", False)
    channels = settings.get("channels", [])
    
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(
            text=f"🔘 Force Join: {'ON' if force_join else 'OFF'}",
            callback_data="admin_fj_toggle"
        )
    )
    builder.row(
        InlineKeyboardButton(
            text="➕ Add Channel",
            callback_data="admin_fj_add"
        )
    )
    
    for ch in channels:
        builder.row(
            InlineKeyboardButton(
                text=f"🗑 {ch.get('name', 'Channel')}",
                callback_data=f"admin_fj_remove_{ch['id']}"
            )
        )
    
    builder.row(
        InlineKeyboardButton(
            text="⬅️ Back",
            callback_data="admin_panel"
        )
    )
    
    text = f"📢 **Force Join Settings**\n━━━━━━━━━━━━━━━━━━━━━\n"
    text += f"Status: {'✅ ON' if force_join else '❌ OFF'}\n"
    text += f"Channels: {len(channels)}\n━━━━━━━━━━━━━━━━━━━━━\n"
    
    if channels:
        text += "📌 Required Channels:\n"
        for ch in channels:
            text += f"🔹 {ch.get('name', 'Channel')}: {ch.get('link', 'N/A')}\n"
    else:
        text += "📭 No channels added.\n"
    
    await call.message.edit_text(text, reply_markup=builder.as_markup())

# ============================================
# 🔘 Toggle Force Join
# ============================================
@router.callback_query(F.data == "admin_fj_toggle")
async def force_join_toggle(call: CallbackQuery):
    """
    🔘 ফোর্স জয়েন টগল
    """
    if not await is_admin(call.from_user.id):
        await call.answer("🚫 Unauthorized!")
        return
    
    settings = await settings_col().find_one({"id": "bot_settings"})
    new_status = not settings.get("force_join", False)
    
    await settings_col().update_one(
        {"id": "bot_settings"},
        {"$set": {"force_join": new_status}}
    )
    
    await logs_col().insert_one({
        "action": "force_join_toggled",
        "admin_id": call.from_user.id,
        "details": f"Force Join {'enabled' if new_status else 'disabled'}",
        "timestamp": datetime.utcnow()
    })
    
    await call.answer(f"✅ Force Join {'ON' if new_status else 'OFF'}!")
    await force_join_menu(call)

# ============================================
# ➕ Add Channel
# ============================================
@router.callback_query(F.data == "admin_fj_add")
async def add_channel_prompt(call: CallbackQuery, state: FSMContext):
    """
    ➕ চ্যানেল যোগ
    """
    if not await is_admin(call.from_user.id):
        await call.answer("🚫 Unauthorized!")
        return
    
    await state.set_state(ForceJoinStates.adding_channel)
    
    await call.message.answer(
        f"➕ **Add Channel**\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"📝 Send channel details in this format:\n"
        f"`Name | ID | Link`\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"💡 Example: `My Channel | -100123456789 | https://t.me/mychannel`\n"
        f"✏️ Send:"
    )

@router.message(ForceJoinStates.adding_channel)
async def add_channel_save(message: Message, state: FSMContext):
    """
    ➕ চ্যানেল সেভ
    """
    if not await is_admin(message.from_user.id):
        return
    
    try:
        parts = message.text.split("|")
        if len(parts) < 3:
            await message.answer("❌ Invalid format! Use: `Name | ID | Link`")
            return
        
        name = parts[0].strip()
        channel_id = parts[1].strip()
        link = parts[2].strip()
        
        await settings_col().update_one(
            {"id": "bot_settings"},
            {"$push": {"channels": {"name": name, "id": channel_id, "link": link}}}
        )
        
        await logs_col().insert_one({
            "action": "channel_added",
            "admin_id": message.from_user.id,
            "details": f"Added channel: {name}",
            "timestamp": datetime.utcnow()
        })
        
        await message.answer(f"✅ Channel `{name}` added successfully!")
        await state.clear()
        
    except Exception as e:
        await message.answer(f"❌ Error: {str(e)}")

# ============================================
# 🗑 Remove Channel
# ============================================
@router.callback_query(F.data.startswith("admin_fj_remove_"))
async def remove_channel(call: CallbackQuery):
    """
    🗑 চ্যানেল রিমুভ
    """
    if not await is_admin(call.from_user.id):
        await call.answer("🚫 Unauthorized!")
        return
    
    channel_id = call.data.replace("admin_fj_remove_", "")
    
    await settings_col().update_one(
        {"id": "bot_settings"},
        {"$pull": {"channels": {"id": channel_id}}}
    )
    
    await logs_col().insert_one({
        "action": "channel_removed",
        "admin_id": call.from_user.id,
        "details": f"Removed channel: {channel_id}",
        "timestamp": datetime.utcnow()
    })
    
    await call.answer("✅ Channel removed!")
    await force_join_menu(call)
