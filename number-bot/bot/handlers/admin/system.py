"""
⚙️ System Control
ফিচার: কুলডাউন, কোয়ান্টিটি, উইথড্র লিমিট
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
