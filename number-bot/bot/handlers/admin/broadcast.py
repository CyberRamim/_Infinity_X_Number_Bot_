"""
📢 Broadcast System
ফিচার: সব ইউজারকে মেসেজ পাঠানো
"""

from aiogram import Router, F, types
from aiogram.types import Message, CallbackQuery, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from datetime import datetime
import logging
import asyncio

from bot.database import users_col, logs_col
from bot.handlers.admin.admin import is_admin

logger = logging.getLogger(__name__)

# ============================================
# 🧠 FSM States
# ============================================
class BroadcastStates(StatesGroup):
    waiting_message = State()
    waiting_confirmation = State()

# ============================================
# 🚀 রাউটার
# ============================================
router = Router()

# ============================================
# 📢 Broadcast Menu
# ============================================
@router.callback_query(F.data == "admin_broadcast")
async def broadcast_menu(call: CallbackQuery, state: FSMContext):
    """
    📢 ব্রডকাস্ট মেনু
    """
    if not await is_admin(call.from_user.id):
        await call.answer("🚫 Unauthorized!")
        return
    
    total_users = await users_col().count_documents({})
    
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(
            text="📝 Send to All Users",
            callback_data="broadcast_send"
        )
    )
    builder.row(
        InlineKeyboardButton(
            text="⬅️ Back",
            callback_data="admin_panel"
        )
    )
    
    await call.message.edit_text(
        f"📢 **Broadcast System**\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"👥 Total Users: {total_users}\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"💡 Send a message to all users!\n"
        f"⚠️ This action cannot be undone.\n"
        f"━━━━━━━━━━━━━━━━━━━━━",
        reply_markup=builder.as_markup()
    )

# ============================================
# 📝 Send Broadcast
# ============================================
@router.callback_query(F.data == "broadcast_send")
async def broadcast_send_prompt(call: CallbackQuery, state: FSMContext):
    """
    📝 ব্রডকাস্ট মেসেজ প্রম্পট
    """
    if not await is_admin(call.from_user.id):
        await call.answer("🚫 Unauthorized!")
        return
    
    await state.set_state(BroadcastStates.waiting_message)
    
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(
            text="❌ Cancel",
            callback_data="broadcast_cancel"
        )
    )
    
    await call.message.edit_text(
        f"📝 **Send Broadcast**\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"✏️ Write your message below:\n"
        f"💡 You can use formatting and emojis.\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"📌 Send your message:",
        reply_markup=builder.as_markup()
    )

# ============================================
# 📩 Broadcast Message Received
# ============================================
@router.message(BroadcastStates.waiting_message)
async def broadcast_message_received(message: Message, state: FSMContext):
    """
    📩 ব্রডকাস্ট মেসেজ গ্রহণ
    """
    if not await is_admin(message.from_user.id):
        return
    
    await state.update_data(broadcast_message=message)
    
    total_users = await users_col().count_documents({})
    
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(
            text="✅ Confirm Send",
            callback_data="broadcast_confirm"
        )
    )
    builder.row(
        InlineKeyboardButton(
            text="❌ Cancel",
            callback_data="broadcast_cancel"
        )
    )
    
    await message.answer(
        f"📢 **Broadcast Confirmation**\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"👥 Total Users: {total_users}\n"
        f"📝 Message Preview:\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"{message.text or '📷 Media Message'}\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"⚠️ This will send to ALL users!\n"
        f"💡 Are you sure?",
        reply_markup=builder.as_markup()
    )
    
    await state.set_state(BroadcastStates.waiting_confirmation)

# ============================================
# ✅ Confirm Broadcast
# ============================================
@router.callback_query(F.data == "broadcast_confirm")
async def broadcast_confirm(call: CallbackQuery, state: FSMContext):
    """
    ✅ ব্রডকাস্ট কনফার্ম ও সেন্ড
    """
    if not await is_admin(call.from_user.id):
        await call.answer("🚫 Unauthorized!")
        return
    
    data = await state.get_data()
    msg = data.get("broadcast_message")
    
    if not msg:
        await call.answer("❌ No message found!")
        return
    
    await call.message.edit_text(
        f"🚀 **Broadcast Started...**\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"⏳ Please wait, this may take a moment.\n"
        f"━━━━━━━━━━━━━━━━━━━━━"
    )
    
    # সব ইউজার আনা
    users = await users_col().find({}, {"user_id": 1}).to_list(None)
    total = len(users)
    sent = 0
    failed = 0
    
    for user in users:
        try:
            if msg.text:
                await msg.copy_to(chat_id=user['user_id'])
            else:
                await call.bot.send_message(user['user_id'], "📢 Broadcast Message")
            sent += 1
            await asyncio.sleep(0.05)  # Rate limit
        except Exception as e:
            failed += 1
            logger.warning(f"⚠️ Failed to send to {user['user_id']}: {e}")
    
    # লগ
    await logs_col().insert_one({
        "action": "broadcast",
        "admin_id": call.from_user.id,
        "details": f"Broadcast sent to {sent} users, failed: {failed}",
        "timestamp": datetime.utcnow()
    })
    
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(
            text="⬅️ Back",
            callback_data="admin_broadcast"
        )
    )
    
    await call.message.edit_text(
        f"📢 **Broadcast Complete!**\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"✅ Sent: {sent}\n"
        f"❌ Failed: {failed}\n"
        f"👥 Total: {total}\n"
        f"━━━━━━━━━━━━━━━━━━━━━",
        reply_markup=builder.as_markup()
    )
    
    await state.clear()

# ============================================
# ❌ Cancel Broadcast
# ============================================
@router.callback_query(F.data == "broadcast_cancel")
async def broadcast_cancel(call: CallbackQuery, state: FSMContext):
    """
    ❌ ব্রডকাস্ট ক্যান্সেল
    """
    await state.clear()
    await broadcast_menu(call, state)
