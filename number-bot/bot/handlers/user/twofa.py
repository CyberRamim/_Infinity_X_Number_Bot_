"""
🔐 2FA Online System
ফিচার: Secret Key থেকে OTP জেনারেট, টাইমার, কপি
"""

import asyncio
import pyotp
from datetime import datetime
from aiogram import Router, F, types
from aiogram.types import Message, CallbackQuery, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
import logging

from bot.database import traffic_col
from bot.config import USER_COMMISSION

# ============================================
# 📊 Logger
# ============================================
logger = logging.getLogger(__name__)

# ============================================
# 🧠 FSM States
# ============================================
class TwoFAStates(StatesGroup):
    waiting_key = State()

# ============================================
# 🚀 রাউটার
# ============================================
router = Router()

# ============================================
# 🔐 2FA Main Menu
# ============================================
@router.message(F.text == "🔐 2FA Online")
async def twofa_menu(message: Message, state: FSMContext):
    """
    🔐 2FA মেইন মেনু
    """
    await state.clear()
    
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(
            text="📤 Paste Secret Key",
            callback_data="2fa_paste_key"
        )
    )
    builder.row(
        InlineKeyboardButton(
            text="⬅️ Back",
            callback_data="back_to_menu"
        )
    )
    
    await message.answer(
        f"🔐 **2FA OTP Generator**\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"📝 **Paste your 2FA Secret Key**\n\n"
        f"💡 Example: `JBSWY3DPEHPK3PXP`\n\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"⏳ The key must be Base32 encoded.\n"
        f"🔑 OTP will be generated instantly.\n"
        f"━━━━━━━━━━━━━━━━━━━━━",
