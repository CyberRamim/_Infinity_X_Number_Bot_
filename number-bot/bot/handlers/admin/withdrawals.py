"""
💸 Admin Withdraw Management
ফিচার: উইথড্র অ্যাপ্রুভ/রিজেক্ট
"""

from aiogram import Router, F, types
from aiogram.types import CallbackQuery, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder
from datetime import datetime
import logging
from bson import ObjectId

from bot.database import withdrawals_col, users_col, transactions_col, logs_col
from bot.config import OWNER_ID, USD_TO_BDT
from bot.handlers.admin.admin import is_admin

logger = logging.getLogger(__name__)

# ============================================
# 🚀 রাউটার
# ============================================
router = Router()

# ============================================
# 💸 Withdrawals List
# ============================================
@router.callback_query(F.data == "admin_withdrawals")
async def admin_withdrawals(call: CallbackQuery):
    """
    💸 পেন্ডিং উইথড্র লিস্ট
    """
    if not await is_admin(call.from_user.id):
        await call.answer("🚫 Unauthorized!")
        return
    
    pending = await withdrawals_col().find({"status": "pending"}).to_list(None)
    approved = await withdrawals_col().find({"status": "approved"}).to_list(None)
    rejected = await withdrawals_col().find({"status": "rejected"}).to_list(None)
    
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(
            text=f"⏳ Pending: {len(pending)}",
            callback_data="admin_wd_pending"
        )
    )
    builder.row(
        InlineKeyboardButton(
            text=f"✅ Approved: {len(approved)}",
            callback_data="admin_wd_approved"
        )
    )
    builder.row(
        InlineKeyboardButton(
            text=f"❌ Rejected: {len(rejected)}",
            callback_data="admin_wd_rejected"
        )
    )
    builder.row(
        InlineKeyboardButton(
            text="⬅️ Back",
            callback_data="admin_panel"
        )
    )
    
    await call.message.edit_text(
        f"💸 **Withdraw Management**\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"⏳ Pending: {len(pending)}\n"
        f"✅ Approved: {len(approved)}\n"
        f"❌ Rejected: {len(rejected)}\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"💡 Select an option:",
        reply_markup=builder.as_markup()
    )

# ============================================
# ⏳ Pending Withdrawals
# ============================================
@router.callback_query(F.data == "admin_wd_pending")
async def admin_wd_pending(call: CallbackQuery):
    """
    ⏳ পেন্ডিং উইথড্র দেখানো
    """
    if not await is_admin(call.from_user.id):
        await call.answer("🚫 Unauthorized!")
        return
    
    pending = await withdrawals_col().find({"status": "pending"}).to_list(None)
    
    if not pending:
        await call.answer("📭 No pending withdrawals!", show_alert=True)
        return
    
    builder = InlineKeyboardBuilder()
    
    for wd in pending:
        method = wd.get("method", "unknown").capitalize()
        amount = wd.get("amount", 0)
        user_id = wd.get("user_id", 0)
        
        builder.row(
            InlineKeyboardButton(
                text=f"💰 {user_id} — ${amount:.2f} ({method})",
                callback_data=f"admin_wd_view_{wd['_id']}"
            )
        )
    
    builder.row(
        InlineKeyboardButton(
            text="⬅️ Back",
            callback_data="admin_withdrawals"
        )
    )
    
    await call.message.edit_text(
        f"⏳ **Pending Withdrawals**\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"Total: {len(pending)}\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"💡 Tap to view & process:",
        reply_markup=builder.as_markup()
    )

# ============================================
# 👁️ View Withdraw
# ============================================
@router.callback_query(F.data.startswith("admin_wd_view_"))
async def admin_wd_view(call: CallbackQuery):
    """
    👁️ উইথড্র ডিটেইলস
    """
    if not await is_admin(call.from_user.id):
        await call.answer("🚫 Unauthorized!")
        return
    
    wd_id = call.data.replace("admin_wd_view_", "")
    wd = await withdrawals_col().find_one({"_id": ObjectId(wd_id)})
    
    if not wd:
        await call.answer("❌ Withdrawal not found!")
        return
    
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
            text="⬅️ Back",
            callback_data="admin_wd_pending"
        )
    )
    
    await call.message.edit_text(
        f"💸 **Withdraw Details**\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"🆔 ID: `{wd.get('wd_id', 'N/A')}`\n"
        f"👤 User: `{wd.get('user_id', 'N/A')}`\n"
        f"💰 Amount: ${wd.get('amount', 0):.2f} ({wd.get('amount', 0) * USD_TO_BDT:.0f} TK)\n"
        f"🏦 Method: {wd.get('method', 'N/A').capitalize()}\n"
        f"📞 Account: {wd.get('account', 'N/A')}\n"
        f"⏰ Time: {wd.get('created_at', datetime.utcnow()).strftime('%I:%M %p')}\n"
        f"━━━━━━━━━━━━━━━━━━━━━",
        reply_markup=builder.as_markup()
    )

# ============================================
# ✅ Approve Withdraw
# ============================================
@router.callback_query(F.data.startswith("admin_wd_approve_"))
async def admin_wd_approve(call: CallbackQuery):
    """
    ✅ উইথড্র অ্যাপ্রুভ
    """
    if not await is_admin(call.from_user.id):
        await call.answer("🚫 Unauthorized!")
        return
    
    wd_id = call.data.replace("admin_wd_approve_", "")
    wd = await withdrawals_col().find_one({"_id": ObjectId(wd_id)})
    
    if not wd:
        await call.answer("❌ Withdrawal not found!")
        return
    
    # আপডেট
    await withdrawals_col().update_one(
        {"_id": ObjectId(wd_id)},
        {"$set": {"status": "approved", "processed_at": datetime.utcnow()}}
    )
    
    # লগ
    await logs_col().insert_one({
        "action": "withdraw_approved",
        "admin_id": call.from_user.id,
        "details": f"Approved withdrawal ${wd.get('amount', 0)} for user {wd.get('user_id')}",
        "timestamp": datetime.utcnow()
    })
    
    # ইউজারকে নোটিফিকেশন
    settings = await settings_col().find_one({"id": "bot_settings"})
    msg = settings.get("msg_withdraw_approved", 
        f"✅ **Withdraw Approved!**\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"💰 Amount: ${wd.get('amount', 0):.2f}\n"
        f"🏦 Method: {wd.get('method', 'N/A').capitalize()}\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"✅ Successfully Completed!"
    )
    
    try:
        await call.bot.send_message(wd.get('user_id'), msg)
    except:
        pass
    
    await call.answer("✅ Withdraw Approved!", show_alert=True)
    await admin_wd_pending(call)

# ============================================
# ❌ Reject Withdraw
# ============================================
@router.callback_query(F.data.startswith("admin_wd_reject_"))
async def admin_wd_reject(call: CallbackQuery):
    """
    ❌ উইথড্র রিজেক্ট
    """
    if not await is_admin(call.from_user.id):
        await call.answer("🚫 Unauthorized!")
        return
    
    wd_id = call.data.replace("admin_wd_reject_", "")
    wd = await withdrawals_col().find_one({"_id": ObjectId(wd_id)})
    
    if not wd:
        await call.answer("❌ Withdrawal not found!")
        return
    
    # আপডেট
    await withdrawals_col().update_one(
        {"_id": ObjectId(wd_id)},
        {"$set": {"status": "rejected", "processed_at": datetime.utcnow()}}
    )
    
    # ব্যালেন্স রিফান্ড
    await users_col().update_one(
        {"user_id": wd.get('user_id')},
        {"$inc": {"balance": wd.get('amount', 0)}}
    )
    
    # লগ
    await logs_col().insert_one({
        "action": "withdraw_rejected",
        "admin_id": call.from_user.id,
        "details": f"Rejected withdrawal ${wd.get('amount', 0)} for user {wd.get('user_id')}",
        "timestamp": datetime.utcnow()
    })
    
    # ইউজারকে নোটিফিকেশন
    settings = await settings_col().find_one({"id": "bot_settings"})
    msg = settings.get("msg_withdraw_rejected", 
        f"❌ **Withdraw Rejected!**\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"💰 Amount: ${wd.get('amount', 0):.2f}\n"
        f"🏦 Method: {wd.get('method', 'N/A').capitalize()}\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"💵 Balance Refunded!"
    )
    
    try:
        await call.bot.send_message(wd.get('user_id'), msg)
    except:
        pass
    
    await call.answer("❌ Withdraw Rejected!", show_alert=True)
    await admin_wd_pending(call)
