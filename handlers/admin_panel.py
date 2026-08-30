import logging
from aiogram import types
from aiogram.dispatcher import FSMContext
from aiogram.dispatcher.filters.state import State, StatesGroup
from database import db
from voltxsms_api import voltx_api
from config import ADMIN_IDS

logger = logging.getLogger("AdminPanelEngine")

# FSM States for Admin Multi-step Operations
class AdminStates(StatesGroup):
    await_user_id_for_bal = State()
    await_bal_add_amount = State()
    await_bal_cut_amount = State()
    await_broadcast_msg = State()
    await_support_bot = State()
    await_voltx_key = State()
    await_country_rate = State()
    await_range_prefix = State()

# ---------------------------------------------------------------------------
# 👑 /admin COMMAND ENTRY POINT
# ---------------------------------------------------------------------------
async def admin_command_entry(message: types.Message):
    """
    Processes /admin command and verifies administrative permissions.
    """
    user_id = message.from_user.id
    if user_id not in ADMIN_IDS:
        logger.warning(f"⚠️ Unauthorized access attempt to /admin by User ID: {user_id}")
        await message.reply("❌ <b>Access Denied!</b> You are not authorized to use the Admin Panel.", parse_mode="HTML")
        return

    text = (
        "👑 <b>Master Admin Control Center</b> 👑\n\n"
        "<i>Welcome Administrator! Select a module below to control bot configurations, "
        "manage user balance, execute mass broadcasts, or toggle feature switches.</i> 🚀"
    )
    
    keyboard = types.InlineKeyboardMarkup(row_width=2)
    keyboard.add(
        types.InlineKeyboardButton("⚙️ System Toggles", callback_data="admin_system_toggles"),
        types.InlineKeyboardButton("💰 Manage Balance", callback_data="admin_manage_balance"),
        types.InlineKeyboardButton("📢 Mass Broadcast", callback_data="admin_broadcast"),
        types.InlineKeyboardButton("🔗 Support Link", callback_data="admin_update_links"),
        types.InlineKeyboardButton("🌍 Country & Rates", callback_data="admin_country_mgmt"),
        types.InlineKeyboardButton("🔑 Update API Key", callback_data="admin_set_voltx_key"),
        types.InlineKeyboardButton("📊 System Analytics", callback_data="admin_analytics"),
        types.InlineKeyboardButton("❌ Close Panel", callback_data="admin_close")
    )

    await message.reply(text, reply_markup=keyboard, parse_mode="HTML")

# ---------------------------------------------------------------------------
# 🎛️ MAIN ADMIN CALLBACK ROUTER
# ---------------------------------------------------------------------------
async def admin_callback_router(query: types.CallbackQuery, state: FSMContext):
    """
    Routes all incoming admin panel inline button interactions.
    """
    user_id = query.from_user.id

    if user_id not in ADMIN_IDS:
        await query.answer("❌ Unauthorized Action!", show_alert=True)
        return

    data = query.data

    # 1. Navigation Back to Main Admin Panel
    if data == "nav_admin_panel":
        await state.finish()
        text = "👑 <b>Master Admin Control Center</b>\n\nSelect an admin function to proceed:"
        keyboard = types.InlineKeyboardMarkup(row_width=2)
        keyboard.add(
            types.InlineKeyboardButton("⚙️ System Toggles", callback_data="admin_system_toggles"),
            types.InlineKeyboardButton("💰 Manage Balance", callback_data="admin_manage_balance"),
            types.InlineKeyboardButton("📢 Mass Broadcast", callback_data="admin_broadcast"),
            types.InlineKeyboardButton("🔗 Support Link", callback_data="admin_update_links"),
            types.InlineKeyboardButton("🌍 Country & Rates", callback_data="admin_country_mgmt"),
            types.InlineKeyboardButton("🔑 Update API Key", callback_data="admin_set_voltx_key"),
            types.InlineKeyboardButton("📊 System Analytics", callback_data="admin_analytics"),
            types.InlineKeyboardButton("❌ Close Panel", callback_data="admin_close")
        )
        await query.message.edit_text(text, reply_markup=keyboard, parse_mode="HTML")

    # 2. Close Admin Panel
    elif data == "admin_close":
        await state.finish()
        await query.message.delete()

    # 3. System Toggles Submenu (ON/OFF Switches)
    elif data == "admin_system_toggles":
        maint = db.get_setting("maintenance_mode", "false").lower() == "true"
        fj = db.get_setting("toggle_force_join", "1") == "1"
        
        keyboard = types.InlineKeyboardMarkup(row_width=1)
        keyboard.add(
            types.InlineKeyboardButton(f"🛠️ Maintenance Mode: {'🔴 ON' if maint else '🟢 OFF'}", callback_data="toggle_switch_maint"),
            types.InlineKeyboardButton(f"📢 Force Join Verification: {'🟢 ON' if fj else '🔴 OFF'}", callback_data="toggle_switch_fj"),
            types.InlineKeyboardButton("🔙 Back to Admin Panel", callback_data="nav_admin_panel")
        )
        text = "⚙️ <b>System Feature Toggles (ON / OFF)</b>\n\nClick any toggle button to switch its global operational state:"
        await query.message.edit_text(text, reply_markup=keyboard, parse_mode="HTML")

    # 4. Toggle Switch Execution
    elif data.startswith("toggle_switch_"):
        switch_type = data.replace("toggle_switch_", "")
        
        if switch_type == "maint":
            curr = db.get_setting("maintenance_mode", "false").lower() == "true"
            db.set_setting("maintenance_mode", "false" if curr else "true")
        elif switch_type == "fj":
            curr = db.get_setting("toggle_force_join", "1")
            db.set_setting("toggle_force_join", "0" if curr == "1" else "1")

        # Refresh Menu
        maint = db.get_setting("maintenance_mode", "false").lower() == "true"
        fj = db.get_setting("toggle_force_join", "1") == "1"
        
        keyboard = types.InlineKeyboardMarkup(row_width=1)
        keyboard.add(
            types.InlineKeyboardButton(f"🛠️ Maintenance Mode: {'🔴 ON' if maint else '🟢 OFF'}", callback_data="toggle_switch_maint"),
            types.InlineKeyboardButton(f"📢 Force Join Verification: {'🟢 ON' if fj else '🔴 OFF'}", callback_data="toggle_switch_fj"),
            types.InlineKeyboardButton("🔙 Back to Admin Panel", callback_data="nav_admin_panel")
        )
        await query.message.edit_text("⚙️ <b>Status Updated Successfully!</b>", reply_markup=keyboard, parse_mode="HTML")

    # 5. User Balance Management Setup
    elif data == "admin_manage_balance":
        await AdminStates.await_user_id_for_bal.set()
        kb = types.InlineKeyboardMarkup().add(types.InlineKeyboardButton("🔙 Cancel", callback_data="nav_admin_panel"))
        text = "👤 <b>User Balance Management</b>\n\nPlease send the target <b>User Telegram ID</b> (e.g. <code>5124171378</code>):"
        await query.message.edit_text(text, reply_markup=kb, parse_mode="HTML")

    # 6. Mass Broadcast Setup
    elif data == "admin_broadcast":
        await AdminStates.await_broadcast_msg.set()
        kb = types.InlineKeyboardMarkup().add(types.InlineKeyboardButton("🔙 Cancel", callback_data="nav_admin_panel"))
        text = "📢 <b>Mass Broadcast Engine</b>\n\nSend the message (Text/HTML allowed) that you want to broadcast to all registered users:"
        await query.message.edit_text(text, reply_markup=kb, parse_mode="HTML")

    # 7. Update Links Setup
    elif data == "admin_update_links":
        await AdminStates.await_support_bot.set()
        kb = types.InlineKeyboardMarkup().add(types.InlineKeyboardButton("🔙 Cancel", callback_data="nav_admin_panel"))
        text = "🔗 <b>Update Support Username</b>\n\nSend the new Support Bot Username (e.g. <code>@Infinity_X_Support_Bot</code>):"
        await query.message.edit_text(text, reply_markup=kb, parse_mode="HTML")

    # 8. Country Rates & Ranges Management Submenu
    elif data == "admin_country_mgmt":
        keyboard = types.InlineKeyboardMarkup(row_width=1)
        keyboard.add(
            types.InlineKeyboardButton("✏️ Change Country Rate", callback_data="admin_set_rate"),
            types.InlineKeyboardButton("➕ Add Range Prefix", callback_data="admin_add_range"),
            types.InlineKeyboardButton("🔙 Back to Admin Panel", callback_data="nav_admin_panel")
        )
        text = "🌍 <b>Country Rates & Range Management</b>\n\nSelect an action to modify reward rates or range prefixes:"
        await query.message.edit_text(text, reply_markup=keyboard, parse_mode="HTML")

    elif data == "admin_set_rate":
        await AdminStates.await_country_rate.set()
        kb = types.InlineKeyboardMarkup().add(types.InlineKeyboardButton("🔙 Cancel", callback_data="nav_admin_panel"))
        await query.message.edit_text("✏️ Send country code and new rate (e.g. <code>usa 15.5</code>):", reply_markup=kb, parse_mode="HTML")

    elif data == "admin_add_range":
        await AdminStates.await_range_prefix.set()
        kb = types.InlineKeyboardMarkup().add(types.InlineKeyboardButton("🔙 Cancel", callback_data="nav_admin_panel"))
        await query.message.edit_text("➕ Send country code and range prefix (e.g. <code>usa +1202</code>):", reply_markup=kb, parse_mode="HTML")

    # 9. System Analytics
    elif data == "admin_analytics":
        total_users = len(db.get_all_user_ids())
        kb = types.InlineKeyboardMarkup().add(types.InlineKeyboardButton("🔙 Back", callback_data="nav_admin_panel"))
        text = (
            "📊 <b>System Analytics & Health</b>\n\n"
            f"👥 <b>Total Active Users:</b> <code>{total_users}</code>\n"
            "🟢 <b>Bot Engine:</b> Aiogram v2 Operational\n"
            "📡 <b>SMS Provider:</b> VoltxSMS Dual-Token Active"
        )
        await query.message.edit_text(text, reply_markup=kb, parse_mode="HTML")

    # 10. Set VoltxSMS API Key Setup
    elif data == "admin_set_voltx_key":
        await AdminStates.await_voltx_key.set()
        kb = types.InlineKeyboardMarkup().add(types.InlineKeyboardButton("🔙 Cancel", callback_data="nav_admin_panel"))
        text = "🔑 <b>Update VoltxSMS API Key / M-Token</b>\n\nSend your new VoltxSMS API Token (or Bearer <code>ey...</code>) below:"
        await query.message.edit_text(text, reply_markup=kb, parse_mode="HTML")

    # 11. Balance Actions Callback (ADD / CUT)
    elif data.startswith("bal_add_"):
        target_id = int(data.replace("bal_add_", ""))
        await state.update_data(target_user_id=target_id)
        await AdminStates.await_bal_add_amount.set()
        kb = types.InlineKeyboardMarkup().add(types.InlineKeyboardButton("🔙 Cancel", callback_data="nav_admin_panel"))
        await query.message.edit_text(f"➕ Enter amount (BDT ৳) to <b>ADD</b> to User ID <code>{target_id}</code>:", reply_markup=kb, parse_mode="HTML")

    elif data.startswith("bal_cut_"):
        target_id = int(data.replace("bal_cut_", ""))
        await state.update_data(target_user_id=target_id)
        await AdminStates.await_bal_cut_amount.set()
        kb = types.InlineKeyboardMarkup().add(types.InlineKeyboardButton("🔙 Cancel", callback_data="nav_admin_panel"))
        await query.message.edit_text(f"➖ Enter amount (BDT ৳) to <b>DEDUCT</b> from User ID <code>{target_id}</code>:", reply_markup=kb, parse_mode="HTML")

    await query.answer()

# ---------------------------------------------------------------------------
# 📝 ADMIN INPUT PROCESSORS (FSM Handlers)
# ---------------------------------------------------------------------------
async def process_target_user_bal(message: types.Message, state: FSMContext):
    if not message.text.isdigit():
        await message.reply("❌ Invalid User ID! Send digits only.")
        return

    target_id = int(message.text.strip())
    keyboard = types.InlineKeyboardMarkup(row_width=2)
    keyboard.add(
        types.InlineKeyboardButton("➕ Add Balance", callback_data=f"bal_add_{target_id}"),
        types.InlineKeyboardButton("➖ Deduct Balance", callback_data=f"bal_cut_{target_id}"),
        types.InlineKeyboardButton("🔙 Cancel", callback_data="nav_admin_panel")
    )
    await message.reply(f"👤 <b>Target User ID Selected:</b> <code>{target_id}</code>\n\nChoose balance operation:", reply_markup=keyboard, parse_mode="HTML")

async def process_bal_add(message: types.Message, state: FSMContext):
    data = await state.get_data()
    target_id = data.get("target_user_id")
    try:
        amount = float(message.text.strip())
        new_bal = db.update_user_balance(target_id, amount, operation="ADD")
        await state.finish()
        await message.reply(
            f"✅ <b>Balance Added Successfully!</b>\n\n"
            f"👤 <b>User ID:</b> <code>{target_id}</code>\n"
            f"➕ <b>Added:</b> ৳ <code>{amount:.2f}</code>\n"
            f"💰 <b>New Balance:</b> ৳ <code>{new_bal:.2f}</code>",
            parse_mode="HTML"
        )
    except ValueError:
        await message.reply("❌ Invalid number format! Send valid decimal/integer.")

async def process_bal_cut(message: types.Message, state: FSMContext):
    data = await state.get_data()
    target_id = data.get("target_user_id")
    try:
        amount = float(message.text.strip())
        new_bal = db.update_user_balance(target_id, amount, operation="CUT")
        await state.finish()
        await message.reply(
            f"✅ <b>Balance Deducted Successfully!</b>\n\n"
            f"👤 <b>User ID:</b> <code>{target_id}</code>\n"
            f"➖ <b>Deducted:</b> ৳ <code>{amount:.2f}</code>\n"
            f"💰 <b>New Balance:</b> ৳ <code>{new_bal:.2f}</code>",
            parse_mode="HTML"
        )
    except ValueError:
        await message.reply("❌ Invalid number format! Send valid decimal/integer.")

async def process_broadcast(message: types.Message, state: FSMContext):
    broadcast_text = message.text
    await state.finish()
    user_ids = db.get_all_user_ids()
    
    await message.reply(f"🚀 Starting Mass Broadcast to <b>{len(user_ids)}</b> users...", parse_mode="HTML")
    
    success, fail = 0, 0
    for uid in user_ids:
        try:
            await message.bot.send_message(chat_id=uid, text=broadcast_text, parse_mode="HTML")
            success += 1
        except Exception:
            fail += 1

    await message.reply(
        f"🎉 <b>Broadcast Completed!</b>\n\n"
        f"✅ <b>Success:</b> {success}\n"
        f"❌ <b>Failed/Blocked:</b> {fail}",
        parse_mode="HTML"
    )

async def process_support_link(message: types.Message, state: FSMContext):
    handle = message.text.strip()
    handle = handle if handle.startswith("@") else f"@{handle}"
    db.set_setting("support_bot_username", handle)
    await state.finish()
    await message.reply(f"✅ <b>Support Username Updated:</b> <code>{handle}</code>", parse_mode="HTML")

async def process_voltx_key(message: types.Message, state: FSMContext):
    new_token = message.text.strip()
    db.set_setting("voltx_m_token", new_token)
    voltx_api.set_token(new_token)
    await state.finish()
    await message.reply(f"🎉 <b>VoltxSMS M-Token Updated & Live Activated!</b>\n\n<code>{new_token}</code>", parse_mode="HTML")

# ---------------------------------------------------------------------------
# 🔌 HANDLER REGISTRATION
# ---------------------------------------------------------------------------
def register_admin_handlers(dp):
    dp.register_message_handler(admin_command_entry, commands=["admin"], is_admin=True)
    dp.register_callback_query_handler(
        admin_callback_router, 
        lambda c: c.data.startswith(("admin_", "nav_admin_panel", "toggle_switch_", "bal_")),
        state="*"
    )
    dp.register_message_handler(process_target_user_bal, state=AdminStates.await_user_id_for_bal)
    dp.register_message_handler(process_bal_add, state=AdminStates.await_bal_add_amount)
    dp.register_message_handler(process_bal_cut, state=AdminStates.await_bal_cut_amount)
    dp.register_message_handler(process_broadcast, state=AdminStates.await_broadcast_msg)
    dp.register_message_handler(process_support_link, state=AdminStates.await_support_bot)
    dp.register_message_handler(process_voltx_key, state=AdminStates.await_voltx_key)
    
