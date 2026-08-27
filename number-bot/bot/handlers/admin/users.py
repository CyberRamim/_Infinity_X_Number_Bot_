"""
👥 User Management
ফিচার: সার্চ, ব্যান, আনব্যান, ব্যালেন্স অ্যাড/কাট
"""

from aiogram import Router, F, types
from aiogram.types import Message, CallbackQuery, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from datetime import datetime
import logging

from bot.database import users_col, transactions_col, logs_col
from bot.handlers.admin.admin import is_admin

logger = logging.getLogger(__name__)

# ============================================
# 🧠 FSM States
# ============================================
class AdminUserStates(StatesGroup):
    searching_user = State()
    adding_balance = State()
    cutting_balance = State()

# ============================================
# 🚀 রাউটার
# ============================================
router = Router()

# ============================================
# 👥 User Management
# ============================================
@router.callback_query(F.data == "admin_users")
async def admin_users(call: CallbackQuery, state: FSMContext):
    """
    👥 ইউজার ম্যানেজমেন্ট
    """
    if not await is_admin(call.from_user.id):
        await call.answer("🚫 Unauthorized!")
        return
    
    await state.set_state(AdminUserStates.searching_user)
    
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(
            text="⬅️ Back",
            callback_data="admin_panel"
        )
    )
    
    await call.message.edit_text(
        f"👥 **User Management**\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"🔎 Send the **Telegram User ID** to search:\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"💡 Example: `123456789`",
        reply_markup=builder.as_markup()
    )

# ============================================
# 🔎 Search User
# ============================================
@router.message(AdminUserStates.searching_user)
async def search_user(message: Message, state: FSMContext):
    """
    🔎 ইউজার সার্চ
    """
    if not await is_admin(message.from_user.id):
        return
    
    if not message.text.isdigit():
        await message.answer("❌ Invalid ID! Please send a numeric ID.")
        return
    
    user_id = int(message.text)
    user = await users_col().find_one({"user_id": user_id})
    
    if not user:
        await message.answer(f"❌ User `{user_id}` not found!")
        return
    
    await state.update_data(target_user=user_id)
    
    status = "🚫 Banned" if user.get("banned", False) else "✅ Active"
    join_date = user.get("join_date")
    if join_date:
        join_date = join_date.strftime("%B %d, %Y")
    else:
        join_date = "N/A"
    
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(
            text="💰 Add Balance",
            callback_data=f"admin_user_add_balance_{user_id}"
        ),
        InlineKeyboardButton(
            text="💰 Cut Balance",
            callback_data=f"admin_user_cut_balance_{user_id}"
        )
    )
    builder.row(
        InlineKeyboardButton(
            text="🚫 Ban" if not user.get("banned") else "✅ Unban",
            callback_data=f"admin_user_toggle_ban_{user_id}"
        )
    )
    builder.row(
        InlineKeyboardButton(
            text="📊 View Transactions",
            callback_data=f"admin_user_transactions_{user_id}"
        )
    )
    builder.row(
        InlineKeyboardButton(
            text="⬅️ Back",
            callback_data="admin_users"
        )
    )
    
    await message.answer(
        f"👤 **User Profile**\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"🆔 ID: `{user['user_id']}`\n"
        f"👤 Name: {user.get('first_name', 'N/A')}\n"
        f"📧 Username: @{user.get('username', 'N/A')}\n"
        f"💰 Balance: ${user.get('balance', 0):.2f}\n"
        f"🎁 Referrals: {user.get('ref_count', 0)}\n"
        f"🚦 Status: {status}\n"
        f"📅 Joined: {join_date}\n"
        f"━━━━━━━━━━━━━━━━━━━━━",
        reply_markup=builder.as_markup()
    )

# ============================================
# 💰 Add Balance
# ============================================
@router.callback_query(F.data.startswith("admin_user_add_balance_"))
async def add_balance_prompt(call: CallbackQuery, state: FSMContext):
    """
    💰 ব্যালেন্স যোগ করার প্রম্পট
    """
    if not await is_admin(call.from_user.id):
        await call.answer("🚫 Unauthorized!")
        return
    
    user_id = int(call.data.replace("admin_user_add_balance_", ""))
    await state.update_data(target_user=user_id, action="add")
    await state.set_state(AdminUserStates.adding_balance)
    
    await call.message.answer(
        f"💰 **Add Balance**\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"👤 User: `{user_id}`\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"💡 Enter the amount (e.g., `1.50`):"
    )

# ============================================
# 💰 Cut Balance
# ============================================
@router.callback_query(F.data.startswith("admin_user_cut_balance_"))
async def cut_balance_prompt(call: CallbackQuery, state: FSMContext):
    """
    💰 ব্যালেন্স কাটার প্রম্পট
    """
    if not await is_admin(call.from_user.id):
        await call.answer("🚫 Unauthorized!")
        return
    
    user_id = int(call.data.replace("admin_user_cut_balance_", ""))
    await state.update_data(target_user=user_id, action="cut")
    await state.set_state(AdminUserStates.adding_balance)
    
    await call.message.answer(
        f"💰 **Cut Balance**\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"👤 User: `{user_id}`\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"💡 Enter the amount (e.g., `1.50`):"
    )

# ============================================
# 💰 Process Balance Update
# ============================================
@router.message(AdminUserStates.adding_balance)
async def process_balance_update(message: Message, state: FSMContext):
    """
    💰 ব্যালেন্স আপডেট প্রসেস
    """
    if not await is_admin(message.from_user.id):
        return
    
    try:
        amount = float(message.text)
        if amount <= 0:
            await message.answer("❌ Amount must be greater than 0!")
            return
    except:
        await message.answer("❌ Invalid amount! Please send a number.")
        return
    
    data = await state.get_data()
    target_user = data.get("target_user")
    action = data.get("action")
    
    if action == "add":
        await users_col().update_one(
            {"user_id": target_user},
            {"$inc": {"balance": amount}}
        )
        
        # ট্রানজেকশন লগ
        await transactions_col().insert_one({
            "user_id": target_user,
            "type": "add",
            "amount": amount,
            "description": f"Admin added ${amount}",
            "admin_id": message.from_user.id,
            "created_at": datetime.utcnow()
        })
        
        await message.answer(f"✅ ${amount:.2f} added to user `{target_user}`!")
        
    elif action == "cut":
        user = await users_col().find_one({"user_id": target_user})
        if user.get("balance", 0) < amount:
            await message.answer(f"❌ Insufficient balance! User has ${user.get('balance', 0):.2f}")
            return
        
        await users_col().update_one(
            {"user_id": target_user},
            {"$inc": {"balance": -amount}}
        )
        
        # ট্রানজেকশন লগ
        await transactions_col().insert_one({
            "user_id": target_user,
            "type": "cut",
            "amount": amount,
            "description": f"Admin cut ${amount}",
            "admin_id": message.from_user.id,
            "created_at": datetime.utcnow()
        })
        
        await message.answer(f"✅ ${amount:.2f} cut from user `{target_user}`!")
    
    await state.clear()

# ============================================
# 🚫 Toggle Ban
# ============================================
@router.callback_query(F.data.startswith("admin_user_toggle_ban_"))
async def toggle_ban(call: CallbackQuery):
    """
    🚫 ইউজার ব্যান/আনব্যান
    """
    if not await is_admin(call.from_user.id):
        await call.answer("🚫 Unauthorized!")
        return
    
    user_id = int(call.data.replace("admin_user_toggle_ban_", ""))
    user = await users_col().find_one({"user_id": user_id})
    
    if not user:
        await call.answer("❌ User not found!")
        return
    
    new_status = not user.get("banned", False)
    await users_col().update_one(
        {"user_id": user_id},
        {"$set": {"banned": new_status}}
    )
    
    # লগ
    action = "banned" if new_status else "unbanned"
    await logs_col().insert_one({
        "action": f"user_{action}",
        "admin_id": call.from_user.id,
        "target_id": user_id,
        "details": f"User {action} by admin",
        "timestamp": datetime.utcnow()
    })
    
    await call.answer(f"✅ User {action}!", show_alert=True)
    
    # রিফ্রেশ
    await search_user(call.message, call.from_user.id)
