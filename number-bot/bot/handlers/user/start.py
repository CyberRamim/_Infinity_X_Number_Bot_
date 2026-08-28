"""
📌 User Start Handler - Complete Version
ফিচার: /start কমান্ড, ফোর্স জয়েন চেক, ওয়েলকাম মেসেজ, ইউজার রেজিস্ট্রেশন
"""

from aiogram import Router, F, types
from aiogram.filters import Command, StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import Message, CallbackQuery, InlineKeyboardButton, ReplyKeyboardMarkup, KeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder
from datetime import datetime
import logging
import re

from bot.database import users_col, settings_col, traffic_col, logs_col, transactions_col
from bot.config import OWNER_ID, USER_COMMISSION, USD_TO_BDT

# ============================================
# 📊 Logger Setup
# ============================================
logger = logging.getLogger(__name__)

# ============================================
# 🧠 FSM States (যদি দরকার হয়)
# ============================================
class StartStates(StatesGroup):
    waiting_for_referral = State()

# ============================================
# 🚀 রাউটার
# ============================================
router = Router()

# ============================================
# ⌨️ Main Menu Keyboard
# ============================================
def get_main_keyboard():
    """🏠 মেইন মেনুর রিপ্লাই কিবোর্ড"""
    return ReplyKeyboardMarkup(
        keyboard=[
            [
                KeyboardButton(text="📲 Get Number"),
                KeyboardButton(text="🌍 Country")
            ],
            [
                KeyboardButton(text="📁 Back to Folders"),
                KeyboardButton(text="💬 Status")
            ],
            [
                KeyboardButton(text="🆘 Support"),
                KeyboardButton(text="💰 Balance")
            ],
            [
                KeyboardButton(text="💸 Withdraw"),
                KeyboardButton(text="📤 Method Channel")
            ],
            [
                KeyboardButton(text="🇺🇸 USA Name"),
                KeyboardButton(text="🔐 2FA Online")
            ],
            [
                KeyboardButton(text="📊 Traffic"),
                KeyboardButton(text="🎁 Refer")
            ],
            [
                KeyboardButton(text="👤 Profile"),
                KeyboardButton(text="🌐 Language")
            ]
        ],
        resize_keyboard=True,
        one_time_keyboard=False,
        input_field_placeholder="📲 Select an option..."
    )

# ============================================
# 💬 Helper: ইউজার তৈরি/আপডেট
# ============================================
async def get_or_create_user(user_id: int, first_name: str, username: str = None, ref_by: int = None):
    """ইউজার খুঁজে বের করে, না থাকলে নতুন বানায়"""
    user = await users_col().find_one({"user_id": user_id})
    
    if not user:
        # ✅ নতুন ইউজার তৈরি
        user_data = {
            "user_id": user_id,
            "first_name": first_name,
            "username": username or "N/A",
            "balance": 0.02,  # ওয়েলকাম বোনাস
            "banned": False,
            "join_date": datetime.utcnow(),
            "ref_count": 0,
            "ref_by": ref_by,
            "ref_earnings": 0.0,
            "language": "en",
            "total_numbers": 0,
            "total_otp": 0,
            "last_activity": datetime.utcnow()
        }
        await users_col().insert_one(user_data)
        logger.info(f"🆕 New user registered: {user_id} ({first_name})")
        
        # 📝 লগ
        await logs_col().insert_one({
            "action": "user_joined",
            "user_id": user_id,
            "details": f"New user {first_name} joined",
            "timestamp": datetime.utcnow()
        })
        
        # 📝 ট্রানজেকশন লগ (ওয়েলকাম বোনাস)
        await transactions_col().insert_one({
            "user_id": user_id,
            "type": "bonus",
            "amount": 0.02,
            "description": "Welcome bonus",
            "created_at": datetime.utcnow()
        })
        
        # 🎁 রেফারেল বোনাস
        if ref_by:
            referrer = await users_col().find_one({"user_id": ref_by})
            if referrer:
                settings = await settings_col().find_one({"id": "bot_settings"})
                reward = settings.get("referral_reward", 0.50)
                
                await users_col().update_one(
                    {"user_id": ref_by},
                    {"$inc": {"ref_count": 1, "balance": reward, "ref_earnings": reward}}
                )
                
                await transactions_col().insert_one({
                    "user_id": ref_by,
                    "type": "referral",
                    "amount": reward,
                    "description": f"Referral bonus for user {user_id}",
                    "created_at": datetime.utcnow()
                })
                
                logger.info(f"🎁 Referral bonus: {ref_by} got ${reward}")
        
        return user_data
    else:
        # ✅ পুরোনো ইউজার আপডেট
        if username and user.get("username") != username:
            await users_col().update_one(
                {"user_id": user_id},
                {"$set": {"username": username, "last_activity": datetime.utcnow()}}
            )
        else:
            await users_col().update_one(
                {"user_id": user_id},
                {"$set": {"last_activity": datetime.utcnow()}}
            )
        return user

# ============================================
# 🔍 Helper: ফোর্স জয়েন চেক
# ============================================
async def check_force_join(user_id: int, bot) -> tuple:
    """ফোর্স জয়েন চেক করে, জয়েন না করলে চ্যানেল লিস্ট রিটার্ন করে"""
    settings = await settings_col().find_one({"id": "bot_settings"})
    
    if not settings or not settings.get("force_join", False):
        return True, []  # ফোর্স জয়েন অফ
    
    channels = settings.get("channels", [])
    not_joined = []
    
    for channel in channels:
        try:
            channel_id = channel.get('id')
            if not channel_id:
                continue
                
            member = await bot.get_chat_member(channel_id, user_id)
            if member.status in ["left", "kicked"]:
                not_joined.append(channel)
        except Exception as e:
            logger.warning(f"⚠️ Could not check channel {channel.get('id')}: {e}")
            not_joined.append(channel)
    
    return len(not_joined) == 0, not_joined

# ============================================
# 👋 ওয়েলকাম মেসেজ
# ============================================
async def show_welcome(message: Message, user: dict):
    """ওয়েলকাম মেসেজ দেখানো"""
    
    settings = await settings_col().find_one({"id": "bot_settings"})
    
    # কাস্টম ওয়েলকাম মেসেজ (Admin Panel থেকে এডিট করা)
    welcome_text = settings.get("msg_welcome", 
        f"👋 **Welcome {user.get('first_name', 'User')}!**\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"🎉 You have been successfully verified!\n"
        f"💰 **Welcome Bonus:** +$0.02\n"
        f"💵 **Balance:** ${user.get('balance', 0):.2f} ({user.get('balance', 0) * USD_TO_BDT:.0f} TK)\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"💡 Use the menu below to get started."
    )
    
    # 📝 ট্রাফিক লগ
    await traffic_col().insert_one({
        "user_id": user['user_id'],
        "action": "start",
        "timestamp": datetime.utcnow()
    })
    
    await message.answer(
        welcome_text,
        reply_markup=get_main_keyboard()
    )

# ============================================
# 🚀 /start কমান্ড
# ============================================
@router.message(Command("start"))
async def start_command(message: Message, state: FSMContext):
    """
    📌 /start কমান্ড হ্যান্ডলার
    - ইউজার চেক/রেজিস্টার
    - ফোর্স জয়েন চেক
    - ওয়েলকাম মেসেজ
    - মেইন মেনু দেখানো
    """
    user_id = message.from_user.id
    first_name = message.from_user.first_name
    username = message.from_user.username
    
    logger.info(f"📩 /start from {user_id} ({first_name})")
    
    # 🔍 রেফারেল কোড চেক
    args = message.text.split()
    ref_by = None
    if len(args) > 1 and args[1].startswith("ref_"):
        try:
            ref_by = int(args[1].replace("ref_", ""))
            if ref_by == user_id:
                ref_by = None  # নিজেকে রেফার করতে পারে না
        except:
            pass
    
    # ✅ ইউজার তৈরি/আপডেট
    user = await get_or_create_user(user_id, first_name, username, ref_by)
    
    # 🚫 Banned চেক
    if user.get("banned", False):
        await message.answer(
            f"🚫 **You are Banned!**\n"
            f"━━━━━━━━━━━━━━━━━━━━━\n"
            f"❌ You have been banned from using this bot.\n"
            f"💡 Contact admin for more information."
        )
        return
    
    # 🔒 ফোর্স জয়েন চেক
    passed, not_joined = await check_force_join(user_id, message.bot)
    
    if not passed:
        # ❌ জয়েন না করলে
        builder = InlineKeyboardBuilder()
        
        for ch in not_joined:
            name = ch.get('name', 'Channel')
            link = ch.get('link', '#')
            builder.row(
                InlineKeyboardButton(
                    text=f"🔗 Join {name}",
                    url=link
                )
            )
        
        builder.row(
            InlineKeyboardButton(
                text="✅ I've Joined",
                callback_data="verify_join"
            ),
            InlineKeyboardButton(
                text="🔄 Check Again",
                callback_data="check_join"
            )
        )
        
        await message.answer(
            f"📢 **Force Join Required!**\n"
            f"━━━━━━━━━━━━━━━━━━━━━\n"
            f"❌ You haven't joined our required channel(s)!\n"
            f"━━━━━━━━━━━━━━━━━━━━━\n"
            f"👇 Please join first:\n"
            f"━━━━━━━━━━━━━━━━━━━━━\n"
            f"💡 After joining, click **I've Joined**.",
            reply_markup=builder.as_markup()
        )
        return
    
    # ✅ সব চেক পাস
    await show_welcome(message, user)

# ============================================
# ✅ ফোর্স জয়েন ভেরিফাই
# ============================================
@router.callback_query(F.data == "verify_join")
async def verify_join(call: CallbackQuery):
    """
    ✅ ইউজার জয়েন ভেরিফাই করতে চাইলে
    """
    user_id = call.from_user.id
    
    passed, not_joined = await check_force_join(user_id, call.bot)
    
    if not passed:
        # ❌ এখনও জয়েন করেনি
        builder = InlineKeyboardBuilder()
        for ch in not_joined:
            name = ch.get('name', 'Channel')
            link = ch.get('link', '#')
            builder.row(
                InlineKeyboardButton(
                    text=f"🔗 Join {name}",
                    url=link
                )
            )
        builder.row(
            InlineKeyboardButton(
                text="✅ I've Joined",
                callback_data="verify_join"
            ),
            InlineKeyboardButton(
                text="🔄 Check Again",
                callback_data="check_join"
            )
        )
        
        await call.answer("❌ You still haven't joined!", show_alert=True)
        await call.message.edit_text(
            f"📢 **Force Join Required!**\n"
            f"━━━━━━━━━━━━━━━━━━━━━\n"
            f"❌ You still haven't joined!\n"
            f"👇 Please join first:\n"
            f"━━━━━━━━━━━━━━━━━━━━━\n"
            f"💡 After joining, click **I've Joined**.",
            reply_markup=builder.as_markup()
        )
        return
    
    # ✅ ভেরিফাই সফল
    await call.answer("✅ Verification Successful!", show_alert=True)
    await call.message.delete()
    
    # ইউজার ডাটা নেওয়া
    user = await users_col().find_one({"user_id": user_id})
    if not user:
        user = await get_or_create_user(user_id, call.from_user.first_name, call.from_user.username)
    
    await show_welcome(call.message, user)

# ============================================
# 🔄 ফোর্স জয়েন রিচেক
# ============================================
@router.callback_query(F.data == "check_join")
async def check_join(call: CallbackQuery):
    """🔄 ফোর্স জয়েন রিচেক"""
    await verify_join(call)

# ============================================
# 🔙 Back to Main Menu
# ============================================
@router.callback_query(F.data == "back_to_menu")
async def back_to_menu(call: CallbackQuery):
    """🔙 মেইন মেনুতে ফেরত"""
    await call.message.delete()
    user = await users_col().find_one({"user_id": call.from_user.id})
    if user:
        await show_welcome(call.message, user)
    else:
        await call.message.answer(
            "🏠 **Main Menu**\n━━━━━━━━━━━━━━━━━━━━━",
            reply_markup=get_main_keyboard()
        )

# ============================================
# 🏠 Back to Folders (Reply Keyboard)
# ============================================
@router.message(F.text == "📁 Back to Folders")
async def back_to_folders(message: Message):
    """📁 ব্যাক বাটন - মেইন মেনুতে ফেরত"""
    user = await users_col().find_one({"user_id": message.from_user.id})
    if user:
        await show_welcome(message, user)
    else:
        await message.answer(
            "🏠 **Main Menu**\n━━━━━━━━━━━━━━━━━━━━━",
            reply_markup=get_main_keyboard()
    )
