from aiogram import types, Dispatcher
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from database import db
from config import ADMIN_IDS, MAX_RANGES_PER_COUNTRY

# ==============================================================================
# 1. ADMIN PANEL HOME DASHBOARD
# ==============================================================================
async def cmd_admin_panel(message: types.Message):
    """
    Opens the master administrator control panel if user ID is in ADMIN_IDS.
    """
    user_id = message.from_user.id
    if user_id not in ADMIN_IDS:
        await message.reply("<b>❌ Access Denied!</b> <i>You are not authorized to use the admin panel.</i> 🛡️", parse_mode="HTML")
        return

    settings = await db.get_settings()
    maintenance_status = "🔴 ENABLED (Bot Locked)" if settings.get("maintenance_mode", False) else "🟢 DISABLED (Running Smoothly)"
    current_token_preview = settings.get("voltx_token", "N/A")[:15] + "..."

    admin_caption = (
        f"<b>👑 MASTER ADMIN CONTROL CENTER 🛠️</b>\n\n"
        f"<i>Welcome back, Boss! Manage your VoltxSMS gateway and bot settings below.</i> ⚡\n\n"
        f"🔧 <b>Maintenance Mode:</b> <code>{maintenance_status}</code>\n"
        f"🔑 <b>Active Voltx Token:</b> <code>{current_token_preview}</code>\n"
        f"━━━━━━━━━━━━━━━━━━━\n"
        f"<i>👇 Choose an administrative module to configure:</i>"
    )

    keyboard = InlineKeyboardMarkup(row_width=2)
    keyboard.add(
        InlineKeyboardButton("🌍 Manage Countries & Ranges", callback_data="adm_manage_countries"),
        InlineKeyboardButton("🔑 Update VoltxSMS M-Token", callback_data="adm_update_token")
    )
    keyboard.add(
        InlineKeyboardButton("🛠️ Toggle Maintenance Mode", callback_data="adm_toggle_maintenance"),
        InlineKeyboardButton("💰 Manage User Balance", callback_data="adm_manage_balance")
    )
    keyboard.add(InlineKeyboardButton("❌ Close Admin Panel", callback_data="adm_close"))

    if message.chat.type == "private":
        await message.answer(admin_caption, reply_markup=keyboard, parse_mode="HTML")
    else:
        await message.reply(admin_caption, reply_markup=keyboard, parse_mode="HTML")

# ==============================================================================
# 2. VOLTX TOKEN UPDATER & MAINTENANCE TOGGLE
# ==============================================================================
async def adm_toggle_maintenance_callback(query: types.CallbackQuery):
    """
    Toggles global maintenance mode on/off instantly.
    """
    if query.from_user.id not in ADMIN_IDS:
        await query.answer("❌ Unauthorized!", show_alert=True)
        return

    settings = await db.get_settings()
    current_mode = settings.get("maintenance_mode", False)
    new_mode = not current_mode

    await db.update_setting("maintenance_mode", new_mode)
    status_text = "🔴 ENABLED" if new_mode else "🟢 DISABLED"

    await query.answer(f"Maintenance mode is now {status_text}!", show_alert=True)
    await cmd_admin_panel(query.message)

async def adm_update_token_prompt(query: types.CallbackQuery):
    """
    Prompts admin to send the new VoltxSMS M-Token.
    """
    if query.from_user.id not in ADMIN_IDS:
        await query.answer("❌ Unauthorized!", show_alert=True)
        return

    text = (
        "<b>🔑 UPDATE VOLTXSMS M-TOKEN ⚙️</b>\n\n"
        "<i>Please send the new VoltxSMS Bearer Token as a text reply to this message. It will update instantly across the system!</i> 🚀"
    )
    await query.message.edit_text(text, reply_markup=InlineKeyboardMarkup().add(InlineKeyboardButton("« Back to Admin Panel", callback_data="adm_back")), parse_mode="HTML")
    await query.answer()

async def handle_admin_token_update(message: types.Message):
    """
    Saves the new VoltxSMS token to MongoDB database.
    """
    if message.from_user.id not in ADMIN_IDS:
        return

    new_token = message.text.strip()
    if len(new_token) > 20:
        await db.update_setting("voltx_token", new_token)
        await message.reply("<b>✅ VoltxSMS M-Token Updated Successfully!</b> 🚀\n\n<i>All subsequent API requests will use the new token.</i>", parse_mode="HTML")
    else:
        await message.reply("<b>❌ Invalid Token Format!</b> <i>Please provide a valid token string.</i>", parse_mode="HTML")

# ==============================================================================
# 3. COUNTRY & 10-RANGE MANAGEMENT SYSTEM
# ==============================================================================
async def adm_manage_countries_callback(query: types.CallbackQuery):
    """
    Displays list of configured countries and options to add ranges.
    """
    if query.from_user.id not in ADMIN_IDS:
        await query.answer("❌ Unauthorized!", show_alert=True)
        return

    countries = await db.get_all_countries()
    text = (
        f"<b>🌍 COUNTRY & 10-RANGE MANAGEMENT 🌐</b>\n\n"
        f"<i>Currently Configured Countries: <b>{len(countries)}</b></i>\n\n"
        f"<i>👇 Send command to add/update country or ranges in format:</i>\n"
        f"<code>/addcountry [Name] [Code] [Flag]</code>\n"
        f"<i>Example:</i> <code>/addcountry Bangladesh BD 🇧🇩</code>\n\n"
        f"<i>👇 To set up to 10 ranges for a country, use:</i>\n"
        f"<code>/setranges [Code] [range1,range2,range3...]</code>"
    )

    keyboard = InlineKeyboardMarkup(row_width=1)
    keyboard.add(InlineKeyboardButton("« Back to Admin Panel", callback_data="adm_back"))

    await query.message.edit_text(text, reply_markup=keyboard, parse_mode="HTML")
    await query.answer()

async def cmd_add_country(message: types.Message):
    """
    Command handler to add a new country: /addcountry Bangladesh BD 🇧🇩
    """
    if message.from_user.id not in ADMIN_IDS:
        return

    args = message.text.split(maxsplit=3)
    if len(args) < 4:
        await message.reply("<b>❌ Incorrect Format!</b>\nUse: <code>/addcountry [Name] [Code] [Flag]</code>", parse_mode="HTML")
        return

    _, name, code, flag = args
    await db.add_country(name, code, flag)
    await message.reply(f"<b>✅ Country Added Successfully!</b>\n\n🌍 {name} ({code.upper()}) {flag} 🚀", parse_mode="HTML")

async def cmd_set_ranges(message: types.Message):
    """
    Command handler to set 10 ranges for a country: /setranges BD range1,range2,range3
    """
    if message.from_user.id not in ADMIN_IDS:
        return

    args = message.text.split(maxsplit=2)
    if len(args) < 3:
        await message.reply("<b>❌ Incorrect Format!</b>\nUse: <code>/setranges [CountryCode] [range1,range2,range3]</code>", parse_mode="HTML")
        return

    _, country_code, ranges_str = args
    ranges_list = [r.strip() for r in ranges_str.split(",") if r.strip()][:MAX_RANGES_PER_COUNTRY]
    
    await db.set_country_ranges(country_code, ranges_list)
    await message.reply(
        f"<b>✅ Ranges Updated Successfully!</b>\n\n"
        f"🌐 Country: <b>{country_code.upper()}</b>\n"
        f"🔢 Total Ranges Set: <b>{len(ranges_list)}/{MAX_RANGES_PER_COUNTRY}</b> 🚀\n"
        f"📋 Ranges: <code>{ranges_list}</code>",
        parse_mode="HTML"
    )

# ==============================================================================
# 4. USER BALANCE MANAGEMENT (ADD / DEDUCT)
# ==============================================================================
async def adm_manage_balance_prompt(query: types.CallbackQuery):
    """
    Instructions for managing user balances.
    """
    if query.from_user.id not in ADMIN_IDS:
        await query.answer("❌ Unauthorized!", show_alert=True)
        return

    text = (
        f"<b>💰 USER BALANCE MANAGEMENT 💳</b>\n\n"
        f"<i>To add or deduct funds from any user, use the following commands in chat:</i>\n\n"
        f"• <b>Add Balance:</b> <code>/addbal [UserID] [AmountUSD]</code>\n"
        f"  <i>Example:</i> <code>/addbal 5124171378 5.00</code>\n\n"
        f"• <b>Deduct Balance:</b> <code>/subbal [UserID] [AmountUSD]</code>\n"
        f"  <i>Example:</i> <code>/subbal 5124171378 1.50</code> ⚡"
    )
    keyboard = InlineKeyboardMarkup().add(InlineKeyboardButton("« Back to Admin Panel", callback_data="adm_back"))
    await query.message.edit_text(text, reply_markup=keyboard, parse_mode="HTML")
    await query.answer()

async def cmd_add_balance(message: types.Message):
    """
    Command to add balance to user: /addbal [user_id] [amount]
    """
    if message.from_user.id not in ADMIN_IDS:
        return

    args = message.text.split()
    if len(args) < 3:
        await message.reply("<b>❌ Usage:</b> <code>/addbal [user_id] [amount]</code>", parse_mode="HTML")
        return

    try:
        target_user_id = int(args[1])
        amount = float(args[2])
    except ValueError:
        await message.reply("<b>❌ Invalid User ID or Amount!</b>", parse_mode="HTML")
        return

    user = await db.get_user(target_user_id)
    if not user:
        await message.reply("<b>❌ User not found in database!</b>", parse_mode="HTML")
        return

    await db.update_user_balance(target_user_id, amount, operation="add")
    await message.reply(f"<b>✅ Balance Added Successfully!</b>\n\n👤 User: <code>{target_user_id}</code>\n💵 Credited: <b>+${amount:.2f} USD</b> 🚀", parse_mode="HTML")

async def cmd_sub_balance(message: types.Message):
    """
    Command to deduct balance from user: /subbal [user_id] [amount]
    """
    if message.from_user.id not in ADMIN_IDS:
        return

    args = message.text.split()
    if len(args) < 3:
        await message.reply("<b>❌ Usage:</b> <code>/subbal [user_id] [amount]</code>", parse_mode="HTML")
        return

    try:
        target_user_id = int(args[1])
        amount = float(args[2])
    except ValueError:
        await message.reply("<b>❌ Invalid User ID or Amount!</b>", parse_mode="HTML")
        return

    success = await db.update_user_balance(target_user_id, amount, operation="deduct")
    if success:
        await message.reply(f"<b>✅ Balance Deducted Successfully!</b>\n\n👤 User: <code>{target_user_id}</code>\n💸 Deducted: <b>-${amount:.2f} USD</b> ⚡", parse_mode="HTML")
    else:
        await message.reply("<b>❌ Deduction Failed!</b> <i>User has insufficient balance or does not exist.</i>", parse_mode="HTML")

# ==============================================================================
# HANDLER REGISTRATION FUNCTION
# ==============================================================================
def register_admin_handlers(dp: Dispatcher):
    dp.register_message_handler(cmd_admin_panel, commands=["admin", "panel"])
    
    dp.register_callback_query_handler(adm_toggle_maintenance_callback, lambda c: c.data == "adm_toggle_maintenance")
    dp.register_callback_query_handler(adm_update_token_prompt, lambda c: c.data == "adm_update_token")
    dp.register_callback_query_handler(adm_manage_countries_callback, lambda c: c.data == "adm_manage_countries")
    dp.register_callback_query_handler(adm_manage_balance_prompt, lambda c: c.data == "adm_manage_balance")
    dp.register_callback_query_handler(cmd_admin_panel, lambda c: c.data == "adm_back")
    dp.register_callback_query_handler(lambda q: q.message.delete() or True, lambda c: c.data == "adm_close")
    
    dp.register_message_handler(handle_admin_token_update, lambda m: len(m.text.strip()) > 30 and m.from_user.id in ADMIN_IDS and not m.text.startswith("/"))
    
    dp.register_message_handler(cmd_add_country, commands=["addcountry"])
    dp.register_message_handler(cmd_set_ranges, commands=["setranges"])
    dp.register_message_handler(cmd_add_balance, commands=["addbal"])
    dp.register_message_handler(cmd_sub_balance, commands=["subbal"])
  
