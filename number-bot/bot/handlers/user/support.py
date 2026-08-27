"""
🆘 Support System
ফিচার: ইউজার সাপোর্ট মেসেজ পাঠানো, অ্যাডমিন রিপ্লাই
"""

from aiogram import Router, F, types
from aiogram.types import Message, CallbackQuery, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from datetime import datetime
import logging

from bot.database import support_col, users_col, settings_col, logs_col
from bot.config import OWNER_ID

logger = logging.getLogger(__name__)

# ============================================
# 🧠 FSM States
# ============================================
class SupportStates(StatesGroup):
    waiting_message = State()
    waiting_reply = State()

# ============================================
# 🚀 রাউটার
# ============================================
router = Router()

# ============================================
# 🆘 Support Command
# ============================================
@router.message(F.text == "🆘 Support")
async def support_start(message: Message, state: FSMContext):
    """
    🆘 সাপোর্ট মেনু
    """
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(
            text="📝 Send Message",
            callback_data="support_send"
        )
    )
    builder.row(
        InlineKeyboardButton(
            text="📊 My Tickets",
            callback_data="support_tickets"
        )
    )
    builder.row(
        InlineKeyboardButton(
            text="⬅️ Back",
            callback_data="back_to_menu"
        )
    )
    
    await message.answer(
        f"🆘 **Support Center**\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"💡 Need help? Send us a message!\n"
        f"📝 Our team will reply ASAP.\n"
        f"━━━━━━━━━━━━━━━━━━━━━",
        reply_markup=builder.as_markup()
    )

# ============================================
# 📝 Send Support Message
# ============================================
@router.callback_query(F.data == "support_send")
async def support_send(call: CallbackQuery, state: FSMContext):
    """
    📝 সাপোর্ট মেসেজ লেখার প্রম্পট
    """
    await state.set_state(SupportStates.waiting_message)
    
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(
            text="❌ Cancel",
            callback_data="support_cancel"
        )
    )
    
    await call.message.edit_text(
        f"📝 **Send Support Message**\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"💡 Describe your issue in detail.\n"
        f"📌 Include any relevant information.\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"✏️ Write your message below:",
        reply_markup=builder.as_markup()
    )

# ============================================
# 📩 Support Message Received
# ============================================
@router.message(SupportStates.waiting_message)
async def support_message_received(message: Message, state: FSMContext):
    """
    📩 ইউজারের সাপোর্ট মেসেজ গ্রহণ
    """
    user_id = message.from_user.id
    user = await users_col().find_one({"user_id": user_id})
    
    # টিকিট তৈরি
    ticket = {
        "user_id": user_id,
        "username": user.get("username", "N/A"),
        "first_name": user.get("first_name", "User"),
        "message": message.text,
        "status": "open",
        "admin_reply": None,
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow()
    }
    
    result = await support_col().insert_one(ticket)
    ticket_id = str(result.inserted_id)
    
    # অ্যাডমিনকে নোটিফিকেশন
    admin_text = (
        f"🆘 **New Support Ticket**\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"🆔 Ticket: `{ticket_id}`\n"
        f"👤 User: @{user.get('username', 'N/A')}\n"
        f"🆔 ID: `{user_id}`\n"
        f"📝 Message:\n"
        f"{message.text}\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"⏰ {datetime.now().strftime('%I:%M %p')}"
    )
    
    # অ্যাডমিন গ্রুপে পাঠানো (যদি সেট করা থাকে)
    settings = await settings_col().find_one({"id": "bot_settings"})
    admin_group = settings.get("admin_group_id")
    
    if admin_group:
        builder = InlineKeyboardBuilder()
        builder.row(
            InlineKeyboardButton(
                text="💬 Reply",
                callback_data=f"admin_reply_{ticket_id}_{user_id}"
            )
        )
        builder.row(
            InlineKeyboardButton(
                text="👤 View User",
                callback_data=f"admin_view_user_{user_id}"
            )
        )
        
        await message.bot.send_message(
            admin_group,
            admin_text,
            reply_markup=builder.as_markup()
        )
    
    # ইউজারকে কনফার্মেশন
    await message.answer(
        f"✅ **Support Message Sent!**\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"🆔 Ticket ID: `{ticket_id}`\n"
        f"📝 We'll get back to you soon!\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"💡 Check 'My Tickets' for updates."
    )
    
    await state.clear()

# ============================================
# 📊 My Tickets
# ============================================
@router.callback_query(F.data == "support_tickets")
async def support_tickets(call: CallbackQuery):
    """
    📊 ইউজারের সব টিকিট
    """
    tickets = await support_col().find(
        {"user_id": call.from_user.id}
    ).sort("created_at", -1).to_list(None)
    
    if not tickets:
        await call.answer("📭 No support tickets found!", show_alert=True)
        return
    
    text = f"📊 **Your Support Tickets**\n━━━━━━━━━━━━━━━━━━━━━\n"
    
    for ticket in tickets:
        status = "🟢 Open" if ticket.get("status") == "open" else "🔴 Closed"
        time = ticket.get("created_at", datetime.utcnow()).strftime("%I:%M %p")
        msg = ticket.get("message", "")[:30] + "..." if len(ticket.get("message", "")) > 30 else ticket.get("message", "")
        
        text += f"🆔 `{str(ticket['_id'])[:8]}` — {status}\n"
        text += f"   📝 {msg}\n"
        text += f"   ⏰ {time}\n\n"
    
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(
            text="⬅️ Back",
            callback_data="support"
        )
    )
    
    await call.message.edit_text(text, reply_markup=builder.as_markup())

# ============================================
# ❌ Cancel Support
# ============================================
@router.callback_query(F.data == "support_cancel")
async def support_cancel(call: CallbackQuery, state: FSMContext):
    """
    ❌ সাপোর্ট ক্যান্সেল
    """
    await state.clear()
    await support_start(call.message, state)

# ============================================
# 🔙 Back to Support
# ============================================
@router.callback_query(F.data == "support")
async def support_back(call: CallbackQuery, state: FSMContext):
    """
    🔙 সাপোর্ট মেনুতে ফেরত
    """
    await state.clear()
    await support_start(call.message, state)

# ============================================
# 👤 View User (Admin)
# ============================================
@router.callback_query(F.data.startswith("admin_view_user_"))
async def admin_view_user(call: CallbackQuery):
    """
    👤 অ্যাডমিন ইউজার দেখতে চাইলে
    """
    user_id = int(call.data.replace("admin_view_user_", ""))
    user = await users_col().find_one({"user_id": user_id})
    
    if not user:
        await call.answer("❌ User not found!", show_alert=True)
        return
    
    await call.message.answer(
        f"👤 **User Profile**\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"🆔 ID: `{user['user_id']}`\n"
        f"👤 Name: {user.get('first_name', 'N/A')}\n"
        f"📧 Username: @{user.get('username', 'N/A')}\n"
        f"💰 Balance: ${user.get('balance', 0):.2f}\n"
        f"🚫 Banned: {user.get('banned', False)}\n"
        f"━━━━━━━━━━━━━━━━━━━━━"
)
