"""
🌍 Country Management
ফিচার: অ্যাড/রিমুভ/এডিট/ফ্ল্যাগ
"""

from aiogram import Router, F, types
from aiogram.types import Message, CallbackQuery, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from datetime import datetime
import logging

from bot.database import countries_col, logs_col
from bot.handlers.admin.admin import is_admin

logger = logging.getLogger(__name__)

# ============================================
# 🧠 FSM States
# ============================================
class AdminCountryStates(StatesGroup):
    adding_country = State()

# ============================================
# 🚀 রাউটার
# ============================================
router = Router()

# ============================================
# 🌍 Country Management
# ============================================
@router.callback_query(F.data == "admin_countries")
async def admin_countries(call: CallbackQuery):
    """
    🌍 কান্ট্রি ম্যানেজমেন্ট
    """
    if not await is_admin(call.from_user.id):
        await call.answer("🚫 Unauthorized!")
        return
    
    countries = await countries_col().find().to_list(None)
    
    builder = InlineKeyboardBuilder()
    
    for cnt in countries:
        status = "✅" if cnt.get("active", True) else "❌"
        builder.row(
            InlineKeyboardButton(
                text=f"{status} {cnt.get('flag', '🏳️')} {cnt['name']} ({cnt['code']})",
                callback_data=f"admin_country_toggle_{cnt['_id']}"
            )
        )
    
    builder.row(
        InlineKeyboardButton(
            text="➕ Add Country",
            callback_data="admin_country_add"
        )
    )
    builder.row(
        InlineKeyboardButton(
            text="⬅️ Back",
            callback_data="admin_panel"
        )
    )
    
    await call.message.edit_text(
        f"🌍 **Country Management**\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"Total Countries: {len(countries)}\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"💡 Tap a country to toggle ON/OFF:",
        reply_markup=builder.as_markup()
    )

# ============================================
# ➕ Add Country
# ============================================
@router.callback_query(F.data == "admin_country_add")
async def add_country_prompt(call: CallbackQuery, state: FSMContext):
    """
    ➕ নতুন দেশ যোগ
    """
    if not await is_admin(call.from_user.id):
        await call.answer("🚫 Unauthorized!")
        return
    
    await state.set_state(AdminCountryStates.adding_country)
    
    await call.message.answer(
        f"➕ **Add Country**\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"📝 Send country details in this format:\n"
        f"`Flag | Name | Code`\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"💡 Example: `🇧🇩 | Bangladesh | BD`\n"
        f"✏️ Send:"
    )

@router.message(AdminCountryStates.adding_country)
async def add_country_save(message: Message, state: FSMContext):
    """
    ➕ দেশ সেভ
    """
    if not await is_admin(message.from_user.id):
        return
    
    try:
        parts = message.text.split("|")
        if len(parts) < 3:
            await message.answer("❌ Invalid format! Use: `Flag | Name | Code`")
            return
        
        flag = parts[0].strip()
        name = parts[1].strip()
        code = parts[2].strip().upper()
        
        # ডুপ্লিকেট চেক
        exists = await countries_col().find_one({"code": code})
        if exists:
            await message.answer(f"❌ Country `{code}` already exists!")
            return
        
        await countries_col().insert_one({
            "flag": flag,
            "name": name,
            "code": code,
            "active": True,
            "created_at": datetime.utcnow()
        })
        
        await logs_col().insert_one({
            "action": "country_added",
            "admin_id": message.from_user.id,
            "details": f"Added country: {name} ({code})",
            "timestamp": datetime.utcnow()
        })
        
        await message.answer(f"✅ Country `{name} ({code})` added successfully!")
        await state.clear()
        
    except Exception as e:
        await message.answer(f"❌ Error: {str(e)}")

# ============================================
# 🔄 Toggle Country
# ============================================
@router.callback_query(F.data.startswith("admin_country_toggle_"))
async def toggle_country(call: CallbackQuery):
    """
    🔄 দেশ টগল
    """
    if not await is_admin(call.from_user.id):
        await call.answer("🚫 Unauthorized!")
        return
    
    from bson import ObjectId
    country_id = call.data.replace("admin_country_toggle_", "")
    
    country = await countries_col().find_one({"_id": ObjectId(country_id)})
    if not country:
        await call.answer("❌ Country not found!")
        return
    
    new_status = not country.get("active", True)
    await countries_col().update_one(
        {"_id": ObjectId(country_id)},
        {"$set": {"active": new_status}}
    )
    
    status_text = "activated" if new_status else "deactivated"
    await logs_col().insert_one({
        "action": "country_toggled",
        "admin_id": call.from_user.id,
        "details": f"Country {country['name']} {status_text}",
        "timestamp": datetime.utcnow()
    })
    
    await call.answer(f"✅ Country {status_text}!", show_alert=True)
    await admin_countries(call)
