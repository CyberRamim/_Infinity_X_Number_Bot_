"""
🌐 Language System
ফিচার: ইংরেজি/বাংলা সুইচ
"""

from aiogram import Router, F, types
from aiogram.types import Message, CallbackQuery, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder
import logging

from bot.database import users_col

logger = logging.getLogger(__name__)

# ============================================
# 🚀 রাউটার
# ============================================
router = Router()

# ============================================
# 🌐 Language Command
# ============================================
@router.message(F.text == "🌐 Language")
async def language_command(message: Message):
    """
    🌐 ভাষা পরিবর্তন মেনু
    """
    user = await users_col().find_one({"user_id": message.from_user.id})
    current_lang = user.get("language", "en")
    
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(
            text="🇬🇧 English" + (" ✅" if current_lang == "en" else ""),
            callback_data="lang_en"
        ),
        InlineKeyboardButton(
            text="🇧🇩 বাংলা" + (" ✅" if current_lang == "bn" else ""),
            callback_data="lang_bn"
        )
    )
    builder.row(
        InlineKeyboardButton(
            text="⬅️ Back",
            callback_data="back_to_menu"
        )
    )
    
    await message.answer(
        f"🌐 **Select Language / ভাষা নির্বাচন করুন**\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"🔹 Current Language: {'English' if current_lang == 'en' else 'বাংলা'}\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"💡 Choose your preferred language:",
        reply_markup=builder.as_markup()
    )

# ============================================
# 🌐 Set Language
# ============================================
@router.callback_query(F.data.startswith("lang_"))
async def set_language(call: CallbackQuery):
    """
    🌐 ভাষা সেট করা
    """
    lang = call.data.replace("lang_", "")
    
    await users_col().update_one(
        {"user_id": call.from_user.id},
        {"$set": {"language": lang}}
    )
    
    msg = "✅ Language set to English!" if lang == "en" else "✅ ভাষা বাংলা সেট করা হয়েছে!"
    await call.answer(msg, show_alert=True)
    
    # মেনু রিফ্রেশ
    await language_command(call.message)
