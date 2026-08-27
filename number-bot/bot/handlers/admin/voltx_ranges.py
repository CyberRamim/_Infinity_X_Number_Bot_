"""
📊 VoltxSMS Range Management
ফিচার: রেঞ্জ অ্যাড/রিমুভ/লিস্ট
"""

from aiogram import Router, F, types
from aiogram.types import Message, CallbackQuery, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from datetime import datetime
import logging

from bot.database import voltx_ranges_col, logs_col
from bot.handlers.admin.admin import is_admin

logger = logging.getLogger(__name__)

# ============================================
# 🧠 FSM States
# ============================================
class VoltxRangeStates(StatesGroup):
    adding_range = State()

# ============================================
# 🚀 রাউটার
# ============================================
router = Router()

# ============================================
# 📊 VoltxSMS Ranges
# ============================================
@router.callback_query(F.data == "admin_voltx_ranges")
async def admin_voltx_ranges(call: CallbackQuery):
    """
    📊 VoltxSMS রেঞ্জ লিস্ট
    """
    if not await is_admin(call.from_user.id):
        await call.answer("🚫 Unauthorized!")
        return
    
    ranges = await voltx_ranges_col().find().to_list(None)
    
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(
            text="➕ Add Range",
            callback_data="admin_voltx_add"
        )
    )
    
    for r in ranges:
        builder.row(
            InlineKeyboardButton(
                text=f"🗑 {r['range']} — {r['country']} ({r['service']})",
                callback_data=f"admin_voltx_remove_{r['_id']}"
            )
        )
    
    builder.row(
        InlineKeyboardButton(
            text="⬅️ Back",
            callback_data="admin_providers"
        )
    )
    
    text = f"📊 **VoltxSMS Ranges**\n━━━━━━━━━━━━━━━━━━━━━\n"
    text += f"Total Ranges: {len(ranges)}\n━━━━━━━━━━━━━━━━━━━━━\n"
    
    if ranges:
        for r in ranges:
            text += f"📌 {r['range']} — {r['country']} ({r['service']})\n"
    else:
        text += "📭 No ranges added.\n"
    
    await call.message.edit_text(text, reply_markup=builder.as_markup())

# ============================================
# ➕ Add Range
# ============================================
@router.callback_query(F.data == "admin_voltx_add")
async def add_range_prompt(call: CallbackQuery, state: FSMContext):
    """
    ➕ রেঞ্জ যোগ
    """
    if not await is_admin(call.from_user.id):
        await call.answer("🚫 Unauthorized!")
        return
    
    await state.set_state(VoltxRangeStates.adding_range)
    
    await call.message.answer(
        f"➕ **Add VoltxSMS Range**\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"📝 Send range details:\n"
        f"`Range | Country | Service`\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"💡 Example: `27274XXX | BD | whatsapp`\n"
        f"✏️ Send:"
    )

@router.message(VoltxRangeStates.adding_range)
async def save_range(message: Message, state: FSMContext):
    """
    💾 রেঞ্জ সেভ
    """
    if not await is_admin(message.from_user.id):
        return
    
    try:
        parts = message.text.split("|")
        if len(parts) < 3:
            await message.answer("❌ Invalid format! Use: `Range | Country | Service`")
            return
        
        range_str = parts[0].strip().upper()
        country = parts[1].strip().upper()
        service = parts[2].strip().lower()
        
        if "X" not in range_str:
            await message.answer("❌ Range must contain X (wildcard)! Example: 27274XXX")
            return
        
        # ডুপ্লিকেট চেক
        exists = await voltx_ranges_col().find_one({"range": range_str, "country": country})
        if exists:
            await message.answer(f"❌ Range `{range_str}` already exists for {country}!")
            return
        
        await voltx_ranges_col().insert_one({
            "range": range_str,
            "country": country,
            "service": service,
            "created_at": datetime.utcnow()
        })
        
        await logs_col().insert_one({
            "action": "voltx_range_added",
            "admin_id": message.from_user.id,
            "details": f"Added range {range_str} for {country} - {service}",
            "timestamp": datetime.utcnow()
        })
        
        await message.answer(f"✅ Range `{range_str}` added for {country} - {service}!")
        await state.clear()
        
    except Exception as e:
        await message.answer(f"❌ Error: {str(e)}")

# ============================================
# 🗑 Remove Range
# ============================================
@router.callback_query(F.data.startswith("admin_voltx_remove_"))
async def remove_range(call: CallbackQuery):
    """
    🗑 রেঞ্জ রিমুভ
    """
    if not await is_admin(call.from_user.id):
        await call.answer("🚫 Unauthorized!")
        return
    
    from bson import ObjectId
    range_id = call.data.replace("admin_voltx_remove_", "")
    
    result = await voltx_ranges_col().delete_one({"_id": ObjectId(range_id)})
    
    if result.deleted_count > 0:
        await logs_col().insert_one({
            "action": "voltx_range_removed",
            "admin_id": call.from_user.id,
            "details": "Removed VoltxSMS range",
            "timestamp": datetime.utcnow()
        })
        await call.answer("✅ Range removed!", show_alert=True)
    else:
        await call.answer("❌ Failed to remove!", show_alert=True)
    
    await admin_voltx_ranges(call)
