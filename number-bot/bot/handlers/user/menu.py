"""
📌 User Menu Handler
ফিচার: মেইন মেনু, Reply Keyboard, নেভিগেশন
"""

from aiogram import Router, F, types
from aiogram.types import Message, CallbackQuery, ReplyKeyboardMarkup, KeyboardButton, ReplyKeyboardRemove
from aiogram.utils.keyboard import InlineKeyboardBuilder
from datetime import datetime
import logging

from bot.database import users_col, settings_col, traffic_col

# ============================================
# 📊 Logger
# ============================================
logger = logging.getLogger(__name__)

# ============================================
# 🚀 রাউটার
# ============================================
router = Router()

# ============================================
# ⌨️ মেইন মেনু কিবোর্ড তৈরি
# ============================================
def get_main_keyboard():
    """
    🏠 মেইন মেনুর রিপ্লাই কিবোর্ড
    - ৭টি সারি, ২টি করে বাটন
    - মোবাইলের জন্য resize করা
    """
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
        resize_keyboard=True,       # 📱 মোবাইলের জন্য
        one_time_keyboard=False,    # 🔄 সব সময় থাকবে
        input_field_placeholder="📲 Select an option..."
    )

# ============================================
# 🏠 মেইন মেনু দেখানো
# ============================================
async def show_main_menu(message: Message):
    """
    🏠 মেইন মেনু দেখানো
    """
    user = await users_col().find_one({"user_id": message.from_user.id})
    if not user:
        await message.answer("❌ User not found! Please /start again.")
        return
    
    # 🚫 বanned চেক
    if user.get("banned", False):
        await message.answer("🚫 You are banned!")
        return
    
    # 📝 ট্রাফিক লগ
    await traffic_col().insert_one({
        "user_id": user['user_id'],
        "action": "main_menu",
        "timestamp": datetime.utcnow()
    })
    
    # কাস্টম মেসেজ (Admin Panel থেকে)
    settings = await settings_col().find_one({"id": "bot_settings"})
    menu_text = settings.get("msg_main_menu", 
        f"🏠 **Main Menu**\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"👤 Welcome back, {user.get('first_name', 'User')}!\n"
        f"💰 Balance: ${user.get('balance', 0):.2f}\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"💡 Select an option below:"
    )
    
    await message.answer(
        menu_text,
        reply_markup=get_main_keyboard()
    )

# ============================================
# 📁 Back to Folders
# ============================================
@router.message(F.text == "📁 Back to Folders")
async def back_to_folders(message: Message):
    """📁 ব্যাক বাটন - মেইন মেনুতে ফেরত"""
    await show_main_menu(message)

# ============================================
# 💬 Status
# ============================================
@router.message(F.text == "💬 Status")
async def status_command(message: Message):
    """
    💬 ইউজারের স্ট্যাটাস দেখানো
    """
    user = await users_col().find_one({"user_id": message.from_user.id})
    if not user:
        await message.answer("❌ User not found! Please /start again.")
        return
    
    status = "✅ Active" if not user.get("banned", False) else "🚫 Banned"
    balance = user.get("balance", 0)
    ref_count = user.get("ref_count", 0)
    total_numbers = user.get("total_numbers", 0)
    total_otp = user.get("total_otp", 0)
    
    # BDT তে কনভার্ট
    from bot.config import USD_TO_BDT
    bdt = balance * USD_TO_BDT
    
    await message.answer(
        f"💬 **Your Status**\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"👤 Status: {status}\n"
        f"💰 Balance: ${balance:.2f} ({bdt:.0f} TK)\n"
        f"📲 Numbers Used: {total_numbers}\n"
        f"🔑 OTP Received: {total_otp}\n"
        f"🎁 Referrals: {ref_count}\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"📅 Last updated: {datetime.now().strftime('%I:%M %p')}"
    )

# ============================================
# 👤 Profile
# ============================================
@router.message(F.text == "👤 Profile")
async def profile_command(message: Message):
    """
    👤 ইউজারের প্রোফাইল দেখানো
    """
    user = await users_col().find_one({"user_id": message.from_user.id})
    if not user:
        await message.answer("❌ User not found! Please /start again.")
        return
    
    join_date = user.get("join_date")
    if join_date:
        join_date = join_date.strftime("%B %d, %Y")
    else:
        join_date = "N/A"
    
    await message.answer(
        f"👤 **Your Profile**\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"🆔 ID: `{user['user_id']}`\n"
        f"👤 Name: {user.get('first_name', 'N/A')}\n"
        f"📧 Username: @{user.get('username', 'N/A')}\n"
        f"💰 Balance: ${user.get('balance', 0):.2f}\n"
        f"🎁 Referrals: {user.get('ref_count', 0)}\n"
        f"📅 Joined: {join_date}\n"
        f"━━━━━━━━━━━━━━━━━━━━━"
    )

# ============================================
# 🌐 Language Switch
# ============================================
@router.message(F.text == "🌐 Language")
async def language_command(message: Message):
    """
    🌐 ভাষা পরিবর্তন
    """
    builder = InlineKeyboardBuilder()
    builder.row(
        types.InlineKeyboardButton(text="🇬🇧 English", callback_data="lang_en"),
        types.InlineKeyboardButton(text="🇧🇩 বাংলা", callback_data="lang_bn")
    )
    builder.row(types.InlineKeyboardButton(text="⬅️ Back", callback_data="back_to_menu"))
    
    await message.answer(
        f"🌐 **Select Language / ভাষা নির্বাচন করুন**\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"💡 Choose your preferred language:",
        reply_markup=builder.as_markup()
    )

@router.callback_query(F.data.startswith("lang_"))
async def set_language(call: CallbackQuery):
    """ভাষা সেট করা"""
    lang = call.data.replace("lang_", "")
    
    await users_col().update_one(
        {"user_id": call.from_user.id},
        {"$set": {"language": lang}}
    )
    
    msg = "✅ Language set to English!" if lang == "en" else "✅ ভাষা বাংলা সেট করা হয়েছে!"
    await call.answer(msg, show_alert=True)
    
    from bot.handlers.user.menu import show_main_menu
    await call.message.delete()
    await show_main_menu(call.message)
