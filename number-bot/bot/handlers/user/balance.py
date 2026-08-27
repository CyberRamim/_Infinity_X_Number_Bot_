"""
💰 Balance System
ফিচার: ব্যালেন্স দেখা, USD + BDT ফরম্যাটে
"""

from aiogram import Router, F, types
from aiogram.types import Message, CallbackQuery, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder
from datetime import datetime
import logging

from bot.database import users_col, transactions_col
from bot.config import USD_TO_BDT

# ============================================
# 📊 Logger
# ============================================
logger = logging.getLogger(__name__)

# ============================================
# 🚀 রাউটার
# ============================================
router = Router()

# ============================================
# 💰 Balance Command
# ============================================
@router.message(F.text == "💰 Balance")
async def balance_command(message: Message):
    """
    💰 ইউজারের ব্যালেন্স দেখানো
    """
    user = await users_col().find_one({"user_id": message.from_user.id})
    
    if not user:
        await message.answer("❌ User not found! Please /start again.")
        return
    
    balance = user.get("balance", 0)
    ref_earnings = user.get("ref_earnings", 0)
    total_numbers = user.get("total_numbers", 0)
    total_otp = user.get("total_otp", 0)
    
    # BDT তে কনভার্ট
    bdt = balance * USD_TO_BDT
    
    # ট্রানজেকশন হিস্টোরি
    transactions = await transactions_col().find(
        {"user_id": message.from_user.id}
    ).sort("created_at", -1).limit(5).to_list(None)
    
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(
            text="💸 Withdraw",
            callback_data="withdraw_start"
        )
    )
    builder.row(
        InlineKeyboardButton(
            text="📊 Transaction History",
            callback_data="transaction_history"
        )
    )
    builder.row(
        InlineKeyboardButton(
            text="⬅️ Back",
            callback_data="back_to_menu"
        )
    )
    
    await message.answer(
        f"💰 **Your Balance**\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"💵 USD: **${balance:.2f}**\n"
        f"🇧🇩 BDT: **{bdt:.0f} TK**\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"🎁 Referral Earnings: ${ref_earnings:.2f}\n"
        f"📲 Numbers Used: {total_numbers}\n"
        f"🔑 OTP Received: {total_otp}\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"💸 Min Withdraw: $0.50 (60 TK)\n"
        f"━━━━━━━━━━━━━━━━━━━━━",
        reply_markup=builder.as_markup()
    )

# ============================================
# 📊 Transaction History
# ============================================
@router.callback_query(F.data == "transaction_history")
async def transaction_history(call: CallbackQuery):
    """
    📊 ইউজারের ট্রানজেকশন হিস্টোরি
    """
    transactions = await transactions_col().find(
        {"user_id": call.from_user.id}
    ).sort("created_at", -1).limit(10).to_list(None)
    
    if not transactions:
        await call.answer("📭 No transactions yet!", show_alert=True)
        return
    
    text = f"📊 **Transaction History**\n━━━━━━━━━━━━━━━━━━━━━\n"
    
    for txn in transactions:
        txn_type = txn.get("type", "unknown")
        amount = txn.get("amount", 0)
        description = txn.get("description", "")
        time = txn.get("created_at", datetime.utcnow()).strftime("%I:%M %p")
        
        emoji = "➕" if amount > 0 else "➖"
        text += f"{emoji} ${amount:.2f} — {description}\n"
        text += f"   ⏰ {time}\n"
    
    text += f"━━━━━━━━━━━━━━━━━━━━━"
    
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(
            text="⬅️ Back",
            callback_data="balance"
        )
    )
    
    await call.message.edit_text(text, reply_markup=builder.as_markup())
