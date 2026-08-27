"""
⚙️ System Control - Complete Settings
ফিচার: কুলডাউন, কোয়ান্টিটি, উইথড্র লিমিট, রেফার রিওয়ার্ড
"""

from aiogram import Router, F, types
from aiogram.types import Message, CallbackQuery, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from datetime import datetime
import logging

from bot.database import settings_col, logs_col
from bot.config import USD_TO_BDT, MIN_WITHDRAW
from bot.handlers.admin.admin import is_admin

logger = logging.getLogger(__name__)

# ============================================
# 🧠 FSM States
# ============================================
class SystemStates(StatesGroup):
    editing_cooldown = State()
    editing_quantity = State()
    editing_withdraw = State()
    editing_reward = State()

# ============================================
# 🚀 রাউটার
# ============================================
router = Router()

# ============================================
# ⚙️ System Control
# ============================================
@router.callback_query(F.data == "admin_system")
async def system_control(call: CallbackQuery):
    """
    ⚙️ সিস্টেম কন্ট্রোল মেনু
    """
    if not await is_admin(call.from_user.id):
        await call.answer("🚫 Unauthorized!")
        return
    
    settings = await settings_col().find_one({"id": "bot_settings"})
    
    cooldown = settings.get("cooldown", 2)
    default_qty = settings.get("default_qty", 3)
    min_withdraw = settings.get("min_withdraw", MIN_WITHDRAW)
    referral_reward = settings.get("referral_reward", 0.50)
    
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(
            text=f"⏱ Cooldown: {cooldown}s",
            callback_data="admin_sys_cooldown"
        )
    )
    builder.row(
        InlineKeyboardButton(
            text=f"📊 Default Qty: {default_qty}",
            callback_data="admin_sys_quantity"
        )
    )
    builder.row(
        InlineKeyboardButton(
            text=f"💸 Min Withdraw: ${min_withdraw:.2f}",
            callback_data="admin_sys_withdraw"
        )
    )
    builder.row(
        InlineKeyboardButton(
            text=f"🎁 Refer Reward: ${referral_reward:.2f}",
            callback_data="admin_sys_reward"
        )
    )
    builder.row(
        InlineKeyboardButton(
            text="⬅️ Back",
            callback_data="admin_panel"
        )
    )
    
    await call.message.edit_text(
        f"⚙️ **System Control**\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"⏱ Cooldown: `{cooldown}s`\n"
        f"📊 Default Qty: `{default_qty}`\n"
        f"💸 Min Withdraw: `${min_withdraw:.2f}` ({min_withdraw * USD_TO_BDT:.0f} TK)\n"
        f"🎁 Refer Reward: `${referral_reward:.2f}`\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"💡 Tap to edit any setting:",
        reply_markup=builder.as_markup()
    )

# ============================================
# ⏱ Edit Cooldown
# ============================================
@router.callback_query(F.data == "admin_sys_cooldown")
async def edit_cooldown(call: CallbackQuery, state: FSMContext):
    """
    ⏱ কুলডাউন এডিট
    """
    if not await is_admin(call.from_user.id):
        await call.answer("🚫 Unauthorized!")
        return
    
    await state.set_state(SystemStates.editing_cooldown)
    
    await call.message.answer(
        f"⏱ **Edit Cooldown**\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"📝 Send new cooldown time in seconds:\n"
        f"💡 Min: 1, Max: 60\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"✏️ Send:"
    )

@router.message(SystemStates.editing_cooldown)
async def save_cooldown(message: Message, state: FSMContext):
    """
    💾 কুলডাউন সেভ
    """
    if not await is_admin(message.from_user.id):
        return
    
    try:
        cooldown = int(message.text)
        if cooldown < 1 or cooldown > 60:
            await message.answer("❌ Must be between 1 and 60!")
            return
        
        await settings_col().update_one(
            {"id": "bot_settings"},
            {"$set": {"cooldown": cooldown}}
        )
        
        await logs_col().insert_one({
            "action": "cooldown_updated",
            "admin_id": message.from_user.id,
            "details": f"Cooldown set to {cooldown}s",
            "timestamp": datetime.utcnow()
        })
        
        await message.answer(f"✅ Cooldown set to `{cooldown}s`!")
        await state.clear()
        
    except ValueError:
        await message.answer("❌ Please send a valid number!")

# ============================================
# 📊 Edit Default Quantity
# ============================================
@router.callback_query(F.data == "admin_sys_quantity")
async def edit_quantity(call: CallbackQuery, state: FSMContext):
    """
    📊 ডিফল্ট কোয়ান্টিটি এডিট
    """
    if not await is_admin(call.from_user.id):
        await call.answer("🚫 Unauthorized!")
        return
    
    await state.set_state(SystemStates.editing_quantity)
    
    await call.message.answer(
        f"📊 **Edit Default Quantity**\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"📝 Send new default quantity:\n"
        f"💡 Min: 1, Max: 10\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"✏️ Send:"
    )

@router.message(SystemStates.editing_quantity)
async def save_quantity(message: Message, state: FSMContext):
    """
    💾 কোয়ান্টিটি সেভ
    """
    if not await is_admin(message.from_user.id):
        return
    
    try:
        qty = int(message.text)
        if qty < 1 or qty > 10:
            await message.answer("❌ Must be between 1 and 10!")
            return
        
        await settings_col().update_one(
            {"id": "bot_settings"},
            {"$set": {"default_qty": qty}}
        )
        
        await logs_col().insert_one({
            "action": "quantity_updated",
            "admin_id": message.from_user.id,
            "details": f"Default quantity set to {qty}",
            "timestamp": datetime.utcnow()
        })
        
        await message.answer(f"✅ Default quantity set to `{qty}`!")
        await state.clear()
        
    except ValueError:
        await message.answer("❌ Please send a valid number!")

# ============================================
# 💸 Edit Min Withdraw
# ============================================
@router.callback_query(F.data == "admin_sys_withdraw")
async def edit_withdraw(call: CallbackQuery, state: FSMContext):
    """
    💸 মিনিমাম উইথড্র এডিট
    """
    if not await is_admin(call.from_user.id):
        await call.answer("🚫 Unauthorized!")
        return
    
    await state.set_state(SystemStates.editing_withdraw)
    
    await call.message.answer(
        f"💸 **Edit Minimum Withdraw**\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"📝 Send new minimum withdraw amount:\n"
        f"💡 Example: `0.50`\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"✏️ Send:"
    )

@router.message(SystemStates.editing_withdraw)
async def save_withdraw(message: Message, state: FSMContext):
    """
    💾 মিনিমাম উইথড্র সেভ
    """
    if not await is_admin(message.from_user.id):
        return
    
    try:
        amount = float(message.text)
        if amount <= 0:
            await message.answer("❌ Amount must be greater than 0!")
            return
        
        await settings_col().update_one(
            {"id": "bot_settings"},
            {"$set": {"min_withdraw": amount}}
        )
        
        await logs_col().insert_one({
            "action": "min_withdraw_updated",
            "admin_id": message.from_user.id,
            "details": f"Min withdraw set to ${amount}",
            "timestamp": datetime.utcnow()
        })
        
        await message.answer(f"✅ Min withdraw set to `${amount:.2f}` ({amount * USD_TO_BDT:.0f} TK)!")
        await state.clear()
        
    except ValueError:
        await message.answer("❌ Please send a valid number!")

# ============================================
# 🎁 Edit Referral Reward
# ============================================
@router.callback_query(F.data == "admin_sys_reward")
async def edit_reward(call: CallbackQuery, state: FSMContext):
    """
    🎁 রেফার রিওয়ার্ড এডিট
    """
    if not await is_admin(call.from_user.id):
        await call.answer("🚫 Unauthorized!")
        return
    
    await state.set_state(SystemStates.editing_reward)
    
    await call.message.answer(
        f"🎁 **Edit Referral Reward**\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"📝 Send new referral reward amount:\n"
        f"💡 Example: `0.50`\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"✏️ Send:"
    )

@router.message(SystemStates.editing_reward)
async def save_reward(message: Message, state: FSMContext):
    """
    💾 রেফার রিওয়ার্ড সেভ
    """
    if not await is_admin(message.from_user.id):
        return
    
    try:
        amount = float(message.text)
        if amount <= 0:
            await message.answer("❌ Amount must be greater than 0!")
            return
        
        await settings_col().update_one(
            {"id": "bot_settings"},
            {"$set": {"referral_reward": amount}}
        )
        
        await logs_col().insert_one({
            "action": "referral_reward_updated",
            "admin_id": message.from_user.id,
            "details": f"Referral reward set to ${amount}",
            "timestamp": datetime.utcnow()
        })
        
        await message.answer(f"✅ Referral reward set to `${amount:.2f}`!")
        await state.clear()
        
    except ValueError:
        await message.answer("❌ Please send a valid number!")
