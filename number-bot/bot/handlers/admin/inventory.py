"""
📁 Custom Inventory Management
ফিচার: ফাইল আপলোড, লিস্ট, ডিলিট, কাউন্ট
"""

from aiogram import Router, F, types
from aiogram.types import Message, CallbackQuery, InlineKeyboardButton, Document
from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from datetime import datetime
import logging
import io

from bot.database import inventory_col, files_col, logs_col
from bot.handlers.admin.admin import is_admin

logger = logging.getLogger(__name__)

# ============================================
# 🧠 FSM States
# ============================================
class InventoryStates(StatesGroup):
    uploading_file = State()
    selecting_country = State()
    selecting_service = State()

# ============================================
# 🚀 রাউটার
# ============================================
router = Router()

# ============================================
# 📁 Inventory Management
# ============================================
@router.callback_query(F.data == "admin_inventory")
async def admin_inventory(call: CallbackQuery):
    """
    📁 ইনভেন্টরি ম্যানেজমেন্ট
    """
    if not await is_admin(call.from_user.id):
        await call.answer("🚫 Unauthorized!")
        return
    
    # পরিসংখ্যান
    total = await inventory_col().count_documents({})
    used = await inventory_col().count_documents({"used": True})
    available = total - used
    
    # ফাইল লিস্ট
    files = await files_col().find().to_list(None)
    
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(
            text="📤 Upload File",
            callback_data="admin_inv_upload"
        )
    )
    builder.row(
        InlineKeyboardButton(
            text="📋 View Files",
            callback_data="admin_inv_files"
        )
    )
    builder.row(
        InlineKeyboardButton(
            text="🗑 Clear Used",
            callback_data="admin_inv_clear"
        )
    )
    builder.row(
        InlineKeyboardButton(
            text="🔄 Refresh",
            callback_data="admin_inventory"
        )
    )
    builder.row(
        InlineKeyboardButton(
            text="⬅️ Back",
            callback_data="admin_panel"
        )
    )
    
    await call.message.edit_text(
        f"📁 **Inventory Management**\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"📊 Total Numbers: {total}\n"
        f"✅ Used: {used}\n"
        f"📭 Available: {available}\n"
        f"📂 Files: {len(files)}\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"💡 Select an option:",
        reply_markup=builder.as_markup()
    )

# ============================================
# 📤 Upload File
# ============================================
@router.callback_query(F.data == "admin_inv_upload")
async def upload_file_prompt(call: CallbackQuery, state: FSMContext):
    """
    📤 ফাইল আপলোড প্রম্পট
    """
    if not await is_admin(call.from_user.id):
        await call.answer("🚫 Unauthorized!")
        return
    
    await state.set_state(InventoryStates.uploading_file)
    
    await call.message.answer(
        f"📤 **Upload Custom Numbers**\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"📝 Send a text file with numbers:\n"
        f"💡 Each number in a new line:\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"💡 Example:\n"
        f"`+8801750000000`\n"
        f"`+8801750000001`\n"
        f"`+8801750000002`\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"📌 Then select Country & Service."
    )

# ============================================
# 📄 File Received
# ============================================
@router.message(InventoryStates.uploading_file, F.document)
async def file_received(message: Message, state: FSMContext):
    """
    📄 ফাইল রিসিভ
    """
    if not await is_admin(message.from_user.id):
        return
    
    document = message.document
    
    if not document.file_name.endswith('.txt'):
        await message.answer("❌ Only .txt files are supported!")
        return
    
    # ফাইল ডাউনলোড
    file = await message.bot.get_file(document.file_id)
    file_content = await file.download()
    
    # নাম্বার পড়া
    content = file_content.read().decode('utf-8')
    numbers = [n.strip() for n in content.split('\n') if n.strip()]
    
    if not numbers:
        await message.answer("❌ No numbers found in file!")
        return
    
    await state.update_data(file_numbers=numbers, file_name=document.file_name)
    
    # কান্ট্রি সিলেক্ট
    builder = InlineKeyboardBuilder()
    
    countries = await countries_col().find({"active": True}).to_list(None)
    for cnt in countries:
        builder.row(
            InlineKeyboardButton(
                text=f"{cnt.get('flag', '🏳️')} {cnt['name']} ({cnt['code']})",
                callback_data=f"inv_country_{cnt['code']}"
            )
        )
    
    builder.row(
        InlineKeyboardButton(
            text="❌ Cancel",
            callback_data="admin_inventory"
        )
    )
    
    await message.answer(
        f"📁 **Select Country**\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"📊 {len(numbers)} numbers loaded\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"🌍 Select country:",
        reply_markup=builder.as_markup()
    )
    
    await state.set_state(InventoryStates.selecting_country)

# ============================================
# 🌍 Country Selected
# ============================================
@router.callback_query(F.data.startswith("inv_country_"))
async def country_selected(call: CallbackQuery, state: FSMContext):
    """
    🌍 কান্ট্রি সিলেক্ট
    """
    if not await is_admin(call.from_user.id):
        await call.answer("🚫 Unauthorized!")
        return
    
    country = call.data.replace("inv_country_", "")
    await state.update_data(country=country)
    
    # সার্ভিস সিলেক্ট
    builder = InlineKeyboardBuilder()
    
    services = await services_col().find({"active": True}).to_list(None)
    for svc in services:
        builder.row(
            InlineKeyboardButton(
                text=f"📱 {svc['name']}",
                callback_data=f"inv_service_{svc['name']}"
            )
        )
    
    builder.row(
        InlineKeyboardButton(
            text="❌ Cancel",
            callback_data="admin_inventory"
        )
    )
    
    await call.message.edit_text(
        f"📱 **Select Service**\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"🌍 Country: {country}\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"📲 Select service:",
        reply_markup=builder.as_markup()
    )
    
    await state.set_state(InventoryStates.selecting_service)

# ============================================
# 📱 Service Selected - Save
# ============================================
@router.callback_query(F.data.startswith("inv_service_"))
async def service_selected(call: CallbackQuery, state: FSMContext):
    """
    📱 সার্ভিস সিলেক্ট ও সেভ
    """
    if not await is_admin(call.from_user.id):
        await call.answer("🚫 Unauthorized!")
        return
    
    service = call.data.replace("inv_service_", "")
    data = await state.get_data()
    
    numbers = data.get("file_numbers", [])
    country = data.get("country", "BD")
    file_name = data.get("file_name", "unknown.txt")
    
    if not numbers:
        await call.answer("❌ No numbers found!")
        return
    
    # ফাইল আইডি
    file_id = f"file_{datetime.utcnow().timestamp()}_{call.from_user.id}"
    
    # ইনভেন্টরিতে সেভ
    added = 0
    for number in numbers:
        await inventory_col().insert_one({
            "number": number,
            "country": country,
            "service": service,
            "file_id": file_id,
            "used": False,
            "assigned_to": None,
            "assigned_at": None,
            "created_at": datetime.utcnow()
        })
        added += 1
    
    # ফাইল ইনফো সেভ
    await files_col().insert_one({
        "file_id": file_id,
        "file_name": file_name,
        "country": country,
        "service": service,
        "total": added,
        "used": 0,
        "created_at": datetime.utcnow(),
        "created_by": call.from_user.id
    })
    
    # লগ
    await logs_col().insert_one({
        "action": "inventory_uploaded",
        "admin_id": call.from_user.id,
        "details": f"Uploaded {added} numbers for {service} - {country}",
        "timestamp": datetime.utcnow()
    })
    
    await call.answer(f"✅ {added} numbers uploaded!", show_alert=True)
    await state.clear()
    await admin_inventory(call)

# ============================================
# 📋 View Files
# ============================================
@router.callback_query(F.data == "admin_inv_files")
async def view_files(call: CallbackQuery):
    """
    📋 ফাইল লিস্ট
    """
    if not await is_admin(call.from_user.id):
        await call.answer("🚫 Unauthorized!")
        return
    
    files = await files_col().find().to_list(None)
    
    if not files:
        await call.answer("📭 No files found!", show_alert=True)
        return
    
    builder = InlineKeyboardBuilder()
    
    for f in files:
        remaining = f['total'] - f['used']
        builder.row(
            InlineKeyboardButton(
                text=f"📂 {f['file_name']} — {remaining} available",
                callback_data=f"inv_file_{f['file_id']}"
            )
        )
    
    builder.row(
        InlineKeyboardButton(
            text="⬅️ Back",
            callback_data="admin_inventory"
        )
    )
    
    await call.message.edit_text(
        f"📋 **Files List**\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"Total Files: {len(files)}\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"💡 Tap a file to view details:",
        reply_markup=builder.as_markup()
    )

# ============================================
# 🗑 Clear Used Numbers
# ============================================
@router.callback_query(F.data == "admin_inv_clear")
async def clear_used(call: CallbackQuery):
    """
    🗑 ব্যবহৃত নাম্বার ক্লিয়ার
    """
    if not await is_admin(call.from_user.id):
        await call.answer("🚫 Unauthorized!")
        return
    
    result = await inventory_col().delete_many({"used": True})
    
    await logs_col().insert_one({
        "action": "inventory_cleared",
        "admin_id": call.from_user.id,
        "details": f"Cleared {result.deleted_count} used numbers",
        "timestamp": datetime.utcnow()
    })
    
    await call.answer(f"✅ {result.deleted_count} used numbers cleared!", show_alert=True)
    await admin_inventory(call)

# ============================================
# 👁️ View File Details
# ============================================
@router.callback_query(F.data.startswith("inv_file_"))
async def view_file_details(call: CallbackQuery):
    """
    👁️ ফাইল ডিটেইলস
    """
    if not await is_admin(call.from_user.id):
        await call.answer("🚫 Unauthorized!")
        return
    
    file_id = call.data.replace("inv_file_", "")
    file = await files_col().find_one({"file_id": file_id})
    
    if not file:
        await call.answer("❌ File not found!")
        return
    
    remaining = file['total'] - file['used']
    
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(
            text="🗑 Delete File",
            callback_data=f"inv_delete_{file_id}"
        )
    )
    builder.row(
        InlineKeyboardButton(
            text="⬅️ Back",
            callback_data="admin_inv_files"
        )
    )
    
    await call.message.edit_text(
        f"📂 **File Details**\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"📄 Name: {file['file_name']}\n"
        f"🌍 Country: {file['country']}\n"
        f"📱 Service: {file['service']}\n"
        f"📊 Total: {file['total']}\n"
        f"✅ Used: {file['used']}\n"
        f"📭 Remaining: {remaining}\n"
        f"📅 Added: {file['created_at'].strftime('%B %d, %Y')}\n"
        f"━━━━━━━━━━━━━━━━━━━━━",
        reply_markup=builder.as_markup()
    )

# ============================================
# 🗑 Delete File
# ============================================
@router.callback_query(F.data.startswith("inv_delete_"))
async def delete_file(call: CallbackQuery):
    """
    🗑 ফাইল ডিলিট
    """
    if not await is_admin(call.from_user.id):
        await call.answer("🚫 Unauthorized!")
        return
    
    file_id = call.data.replace("inv_delete_", "")
    
    # ফাইল ইনফো ডিলিট
    file = await files_col().find_one_and_delete({"file_id": file_id})
    
    if file:
        # সব নাম্বার ডিলিট
        result = await inventory_col().delete_many({"file_id": file_id})
        
        await logs_col().insert_one({
            "action": "file_deleted",
            "admin_id": call.from_user.id,
            "details": f"Deleted file {file['file_name']} ({result.deleted_count} numbers)",
            "timestamp": datetime.utcnow()
        })
        
        await call.answer(f"✅ File deleted! ({result.deleted_count} numbers)", show_alert=True)
    else:
        await call.answer("❌ Failed to delete!", show_alert=True)
    
    await view_files(call)
