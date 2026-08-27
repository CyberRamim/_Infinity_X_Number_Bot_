"""
📱 Service Management
ফিচার: অ্যাড/রিমুভ/এডিট/টগল সার্ভিস
"""

from aiogram import Router, F, types
from aiogram.types import Message, CallbackQuery, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from datetime import datetime
import logging

from bot.database import services_col, logs_col
from bot.handlers.admin.admin import is_admin

logger = logging.getLogger(__name__)

# ============================================
# 🧠 FSM States
# ============================================
class AdminServiceStates(StatesGroup):
    adding_service = State()
    editing_service = State()

# ============================================
# 🚀 রাউটার
# ============================================
router = Router()

# ============================================
# 📱 Service Management
# ============================================
@router.callback_query(F.data == "admin_services")
async def admin_services(call: CallbackQuery):
    """
    📱 সার্ভিস ম্যানেজমেন্ট মেনু
    """
    if not await is_admin(call.from_user.id):
        await call.answer("🚫 Unauthorized!")
        return
    
    services = await services_col().find().to_list(None)
    
    builder = InlineKeyboardBuilder()
    
    for svc in services:
        status = "✅" if svc.get("active", True) else "❌"
        builder.row(
            InlineKeyboardButton(
                text=f"{status} {svc['name']}",
                callback_data=f"admin_service_toggle_{svc['_id']}"
            )
        )
    
    builder.row(
        InlineKeyboardButton(
            text="➕ Add Service",
            callback_data="admin_service_add"
        )
    )
    builder.row(
        InlineKeyboardButton(
            text="⬅️ Back",
            callback_data="admin_panel"
        )
    )
    
    await call.message.edit_text(
        f"📱 **Service Management**\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"Total Services: {len(services)}\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"💡 Tap a service to toggle ON/OFF:",
        reply_markup=builder.as_markup()
    )

# ============================================
# ➕ Add Service
# ============================================
@router.callback_query(F.data == "admin_service_add")
async def add_service_prompt(call: CallbackQuery, state: FSMContext):
    """
    ➕ নতুন সার্ভিস যোগ
    """
    if not await is_admin(call.from_user.id):
        await call.answer("🚫 Unauthorized!")
        return
    
    await state.set_state(AdminServiceStates.adding_service)
    
    await call.message.answer(
        f"➕ **Add Service**\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"📝 Enter service name:\n"
        f"💡 Example: `WhatsApp`\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"✏️ Send service name:"
    )

@router.message(AdminServiceStates.adding_service)
async def add_service_save(message: Message, state: FSMContext):
    """
    ➕ সার্ভিস সেভ
    """
    if not await is_admin(message.from_user.id):
        return
    
    name = message.text.strip()
    
    # ডুপ্লিকেট চেক
    exists = await services_col().find_one({"name": name})
    if exists:
        await message.answer(f"❌ Service `{name}` already exists!")
        return
    
    await services_col().insert_one({
        "name": name,
        "active": True,
        "created_at": datetime.utcnow()
    })
    
    await logs_col().insert_one({
        "action": "service_added",
        "admin_id": message.from_user.id,
        "details": f"Added service: {name}",
        "timestamp": datetime.utcnow()
    })
    
    await message.answer(f"✅ Service `{name}` added successfully!")
    await state.clear()

# ============================================
# 🔄 Toggle Service
# ============================================
@router.callback_query(F.data.startswith("admin_service_toggle_"))
async def toggle_service(call: CallbackQuery):
    """
    🔄 সার্ভিস টগল
    """
    if not await is_admin(call.from_user.id):
        await call.answer("🚫 Unauthorized!")
        return
    
    from bson import ObjectId
    service_id = call.data.replace("admin_service_toggle_", "")
    
    service = await services_col().find_one({"_id": ObjectId(service_id)})
    if not service:
        await call.answer("❌ Service not found!")
        return
    
    new_status = not service.get("active", True)
    await services_col().update_one(
        {"_id": ObjectId(service_id)},
        {"$set": {"active": new_status}}
    )
    
    status_text = "activated" if new_status else "deactivated"
    await logs_col().insert_one({
        "action": "service_toggled",
        "admin_id": call.from_user.id,
        "details": f"Service {service['name']} {status_text}",
        "timestamp": datetime.utcnow()
    })
    
    await call.answer(f"✅ Service {status_text}!", show_alert=True)
    await admin_services(call)
