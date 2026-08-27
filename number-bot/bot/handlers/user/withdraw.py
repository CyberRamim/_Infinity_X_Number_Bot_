"""
💸 Withdraw System
ফিচার: উইথড্র রিকোয়েস্ট, মিনিমাম $0.50, bKash/Nagad
"""

from aiogram import Router, F, types
from aiogram.types import Message, CallbackQuery, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from datetime import datetime
import logging

from bot.database import users_col, settings_col, withdrawals_col, logs_col
from bot.config import OWNER_ID, MIN_WITHDRAW, USD_TO_BDT

logger = logging.getLogger(__name__)

# ============================================
# 🧠 FSM States
# ============================================
class WithdrawStates(StatesGroup):
    selecting_method = State()
    entering_account = State()

# ============================================
# 🚀 রাউটার
# ============================================
router = Router()

# ============================================
# 💸 Withdraw Command
# ============================================
@router.message(F.text == "💸 Withdraw")
async def withdraw_start(message: Message, state: FSMContext):
    """
    💸 উইথড্র শুরু
    """
    user = await users_col().find_one({"user_id": message.from_user.id})
    balance = user.get("balance", 0)
    
    # মিনিমাম চেক
    if balance < MIN_WITHDRAW:
        await message.answer(
            f"❌ **Insufficient Balance!**\n"
            f"━━━━━━━━━━━━━━━━━━━━━\n"
            f"💰 Your Balance: ${balance:.2f} ({balance * USD_TO_BDT:.0f} TK)\n"
            f"💸 Minimum Withdraw: ${MIN_WITHDRAW:.2f} ({MIN_WITHDRAW * USD_TO_BDT:.0f} TK)\n"
            f"━━━━━━━━━━━━━━━━━━━━━\n"
            f"💡 You need ${(MIN_WITHDRAW - balance):.2f} more to withdraw."
        )
        return
    
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(
            text="🏦 bKash",
            callback_data="wd_method_bkash"
        )
    )
    builder.row(
        InlineKeyboardButton(
            text="🏦 Nagad",
            callback_data="wd_method_nagad"
        )
    )
    builder.row(
        InlineKeyboardButton(
            text="⬅️ Back",
            callback_data="back_to_menu"
        )
    )
    
    await message.answer(
        f"💸 **Withdraw Request**\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"💰 Balance: ${balance:.2f} ({balance * USD_TO_BDT:.0f} TK)\n"
        f"💸 Min Withdraw: ${MIN_WITHDRAW:.2f} ({MIN_WITHDRAW * USD_TO_BDT:.0f} TK)\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"🏦 Select payment method:",
        reply_markup=builder.as_markup()
    )
    
    await state.set_state(WithdrawStates.selecting_method)

# ============================================
# 🏦 Select Method
# ============================================
@router.callback_query(F.data.startswith("wd_method_"))
async def withdraw_method(call: CallbackQuery, state: FSMContext):
    """
    🏦 উইথড্র মেথড সিলেক্ট
    """
    method = call.data.replace("wd_method_", "")
    await state.update_data(method=method)
    
    await state.set_state(WithdrawStates.entering_account)
    
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(
            text="❌ Cancel",
            callback_data="withdraw_cancel"
        )
    )
    
    method_name = "bKash" if method == "bkash" else "Nagad"
    
    await call.message.edit_text(
        f"💸 **{method_name} Withdraw**\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"📞 Enter your {method_name} number:\n"
        f"💡 Example: `01700000000`\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"📌 Send your number:",
        reply_markup=builder.as_markup()
    )

# ============================================
# 📞 Account Number Received
# ============================================
@router.message(WithdrawStates.entering_account)
async def withdraw_account(message: Message, state: FSMContext):
    """
    📞 উইথড্র অ্যাকাউন্ট নম্বর গ্রহণ
    """
    account = message.text.strip()
    
    # ভ্যালিডেশন (সহজ)
    if not account.isdigit() or len(account) < 10:
        await message.answer(
            f"❌ **Invalid Number!**\n"
            f"━━━━━━━━━━━━━━━━━━━━━\n"
            f"💡 Please send a valid phone number.\n"
            f"💡 Example: `01700000000`"
        )
        return
    
    data = await state.get_data()
    method = data.get("method", "bkash")
    
    user = await users_col().find_one({"user_id": message.from_user.id})
    balance = user.get("balance", 0)
    
    # উইথড্র অ্যামাউন্ট (মিনিমাম)
    amount = MIN_WITHDRAW
    
    # ব্যালেন্স চেক
    if balance < amount:
        await message.answer("❌ Insufficient balance!")
        return
    
    # ট্রানজেকশন আইডি
    wd_id = f"WD_{datetime.utcnow().strftime('%Y%m%d%H%M%S')}_{message.from_user.id}"
    
    # উইথড্র রিকোয়েস্ট সেভ
    await withdrawals_col().insert_one({
        "wd_id": wd_id,
        "user_id": message.from_user.id,
        "username": user.get("username", "N/A"),
        "first_name": user.get("first_name", "User"),
        "amount": amount,
        "method": method,
        "account": account,
        "status": "pending",
        "created_at": datetime.utcnow(),
        "processed_at": None
    })
    
    # ব্যালেন্স কাটা
    await users_col().update_one(
        {"user_id": message.from_user.id},
        {"$inc": {"balance": -amount}}
    )
    
    # ইউজারকে কনফার্মেশন
    method_name = "bKash" if method == "bkash" else "Nagad"
    await message.answer(
        f"✅ **Withdraw Request Submitted!**\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"💰 Amount: ${amount:.2f} ({amount * USD_TO_BDT:.0f} TK)\n"
        f"🏦 Method: {method_name}\n"
        f"📞 Account: {account}\n"
        f"🆔 ID: `{wd_id}`\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"⏳ Waiting for admin approval..."
    )
    
    # অ্যাডমিনকে নোটিফিকেশন
    admin_text = (
        f"💸 **New Withdraw Request!**\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"👤 User: @{user.get('username', 'N/A')}\n"
        f"🆔 ID: `{message.from_user.id}`\n"
        f"💰 Amount: ${amount:.2f} ({amount * USD_TO_BDT:.0f} TK)\n"
        f"🏦 Method: {method_name}\n"
        f"📞 Account: {account}\n"
        f"🆔 WD ID: `{wd_id}`\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"⏰ {datetime.now().strftime('%I:%M %p')}"
    )
    
    # অ্যাডমিন গ্রুপে পাঠানো
    settings = await settings_col().find_one({"id": "bot_settings"})
    admin_group = settings.get("admin_group_id")
    
    if admin_group:
        builder = InlineKeyboardBuilder()
        builder.row(
            InlineKeyboardButton(
                text="✅ Approve",
                callback_data=f"admin_wd_approve_{wd_id}"
            ),
            InlineKeyboardButton(
                text="❌ Reject",
                callback_data=f"admin_wd_reject_{wd_id}"
            )
        )
        builder.row(
            InlineKeyboardButton(
                text="👤 View User",
                callback_data=f"admin_view_user_{message.from_user.id}"
            )
        )
        
        await message.bot.send_message(
            admin_group,
            admin_text,
            reply_markup=builder.as_markup()
        )
    
    await state.clear()

# ============================================
# ❌ Cancel Withdraw
# ============================================
@router.callback_query(F.data == "withdraw_cancel")
async def withdraw_cancel(call: CallbackQuery, state: FSMContext):
    """
    ❌ উইথড্র ক্যান্সেল
    """
    await state.clear()
    await withdraw_start(call.message, state)
