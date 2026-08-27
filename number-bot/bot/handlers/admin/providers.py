"""
🌐 Provider Management
ফিচার: VoltxSMS + IVSMS টোকেন/URL চেইঞ্জ
"""

from aiogram import Router, F, types
from aiogram.types import Message, CallbackQuery, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from datetime import datetime
import logging

from bot.database import settings_col, logs_col
from bot.config import VOLTX_TOKEN, IVSMS_URL
from bot.handlers.admin.admin import is_admin

logger = logging.getLogger(__name__)

# ============================================
# 🧠 FSM States
# ============================================
class ProviderStates(StatesGroup):
    editing_voltx = State()
    editing_ivsms = State()

# ============================================
# 🚀 রাউটার
# ============================================
router = Router()

# ============================================
# 🌐 Provider Management
# ============================================
@router.callback_query(F.data == "admin_providers")
async def provider_management(call: CallbackQuery):
    """
    🌐 প্রোভাইডার ম্যানেজমেন্ট
    """
    if not await is_admin(call.from_user.id):
        await call.answer("🚫 Unauthorized!")
        return
    
    settings = await settings_col().find_one({"id": "bot_settings"})
    
    voltx_token = settings.get("voltx_token") or VOLTX_TOKEN
    ivsms_url = settings.get("ivsms_url") or IVSMS_URL
    
    voltx_status = "🟢 Online" if voltx_token else "🔴 Offline"
    ivsms_status = "🟢 Online" if ivsms_url else "🔴 Offline"
    
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(
            text=f"🔑 VoltxSMS: {voltx_status}",
            callback_data="admin_provider_voltx"
        )
    )
    builder.row(
        InlineKeyboardButton(
            text=f"🔗 IVSMS: {ivsms_status}",
            callback_data="admin_provider_ivsms"
        )
    )
    builder.row(
        InlineKeyboardButton(
            text="🔄 Test Both",
            callback_data="admin_provider_test"
        )
    )
    builder.row(
        InlineKeyboardButton(
            text="⬅️ Back",
            callback_data="admin_panel"
        )
    )
    
    await call.message.edit_text(
        f"🌐 **Provider Management**\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"📡 VoltxSMS: {voltx_status}\n"
        f"📡 IVSMS: {ivsms_status}\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"💡 Tap a provider to update credentials:\n"
        f"━━━━━━━━━━━━━━━━━━━━━",
        reply_markup=builder.as_markup()
    )

# ============================================
# 🔑 VoltxSMS Settings
# ============================================
@router.callback_query(F.data == "admin_provider_voltx")
async def voltx_settings(call: CallbackQuery, state: FSMContext):
    """
    🔑 VoltxSMS সেটিংস
    """
    if not await is_admin(call.from_user.id):
        await call.answer("🚫 Unauthorized!")
        return
    
    await state.set_state(ProviderStates.editing_voltx)
    
    await call.message.answer(
        f"🔑 **VoltxSMS Settings**\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"📝 Send new VoltxSMS Token:\n"
        f"💡 Token format: `eyJhbGciOiJIUzI1NiIs...`\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"📌 Send token:"
    )

@router.message(ProviderStates.editing_voltx)
async def save_voltx_token(message: Message, state: FSMContext):
    """
    💾 VoltxSMS টোকেন সেভ
    """
    if not await is_admin(message.from_user.id):
        return
    
    token = message.text.strip()
    
    if len(token) < 20:
        await message.answer("❌ Invalid token! Must be at least 20 characters.")
        return
    
    await settings_col().update_one(
        {"id": "bot_settings"},
        {"$set": {"voltx_token": token}}
    )
    
    await logs_col().insert_one({
        "action": "voltx_token_updated",
        "admin_id": message.from_user.id,
        "details": "VoltxSMS token updated",
        "timestamp": datetime.utcnow()
    })
    
    await message.answer("✅ VoltxSMS token updated successfully!")
    await state.clear()

# ============================================
# 🔗 IVSMS Settings
# ============================================
@router.callback_query(F.data == "admin_provider_ivsms")
async def ivsms_settings(call: CallbackQuery, state: FSMContext):
    """
    🔗 IVSMS সেটিংস
    """
    if not await is_admin(call.from_user.id):
        await call.answer("🚫 Unauthorized!")
        return
    
    await state.set_state(ProviderStates.editing_ivsms)
    
    await call.message.answer(
        f"🔗 **IVSMS Settings**\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"📝 Send new IVSMS URL:\n"
        f"💡 Example: `https://api.ivsms.net/v1`\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"📌 Send URL:"
    )

@router.message(ProviderStates.editing_ivsms)
async def save_ivsms_url(message: Message, state: FSMContext):
    """
    💾 IVSMS URL সেভ
    """
    if not await is_admin(message.from_user.id):
        return
    
    url = message.text.strip()
    
    if not url.startswith("http"):
        await message.answer("❌ Invalid URL! Must start with `http://` or `https://`")
        return
    
    await settings_col().update_one(
        {"id": "bot_settings"},
        {"$set": {"ivsms_url": url}}
    )
    
    await logs_col().insert_one({
        "action": "ivsms_url_updated",
        "admin_id": message.from_user.id,
        "details": "IVSMS URL updated",
        "timestamp": datetime.utcnow()
    })
    
    await message.answer("✅ IVSMS URL updated successfully!")
    await state.clear()
