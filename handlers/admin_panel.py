import logging
from typing import Dict, Any
from telegram import Update, InlineKeyboardMarkup, InlineKeyboardButton
from telegram.ext import (
    ContextTypes,
    CommandHandler,
    CallbackQueryHandler,
    MessageHandler,
    ConversationHandler,
    filters,
)
from database import db
from voltxsms_api import voltx_api
from config import ADMIN_IDS

logger = logging.getLogger("AdminPanelEngine")

# State constants for ConversationHandler (Replacing Aiogram FSM)
(
    AWAIT_USER_ID_FOR_BAL,
    AWAIT_BAL_ADD_AMOUNT,
    AWAIT_BAL_CUT_AMOUNT,
    AWAIT_BROADCAST_MSG,
    AWAIT_SUPPORT_BOT,
    AWAIT_VOLTX_KEY,
    AWAIT_COUNTRY_RATE,
    AWAIT_RANGE_PREFIX,
    AWAIT_BAN_USER_ID,
    AWAIT_REJECT_REASON,
) = range(10)


# ---------------------------------------------------------------------------
# 👑 HELPER & KEYBOARD BUILDERS
# ---------------------------------------------------------------------------
def is_admin(user_id: int) -> bool:
    """Verifies if a user ID exists in configured ADMIN_IDS."""
    return user_id in ADMIN_IDS


def build_admin_main_keyboard() -> InlineKeyboardMarkup:
    """Generates the main Admin Panel inline keyboard layout."""
    buttons = [
        [
            InlineKeyboardButton("⚙️ System Toggles", callback_data="admin_system_toggles"),
            InlineKeyboardButton("💰 Manage Balance", callback_data="admin_manage_balance"),
        ],
        [
            InlineKeyboardButton("💸 Pending Withdrawals", callback_data="admin_pending_withdraws"),
            InlineKeyboardButton("🚫 Ban / Unban User", callback_data="admin_ban_mgmt"),
        ],
        [
            InlineKeyboardButton("📢 Mass Broadcast", callback_data="admin_broadcast"),
            InlineKeyboardButton("🔗 Support Link", callback_data="admin_update_links"),
        ],
        [
            InlineKeyboardButton("🌍 Country & Rates", callback_data="admin_country_mgmt"),
            InlineKeyboardButton("🔑 Update API Key", callback_data="admin_set_voltx_key"),
        ],
        [
            InlineKeyboardButton("📊 System Analytics", callback_data="admin_analytics"),
            InlineKeyboardButton("❌ Close Panel", callback_data="admin_close"),
        ],
    ]
    return InlineKeyboardMarkup(buttons)


# ---------------------------------------------------------------------------
# 👑 /admin COMMAND ENTRY POINT
# ---------------------------------------------------------------------------
async def admin_command_entry(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """
    Processes /admin command and verifies administrative permissions.
    """
    user = update.effective_user
    if not user or not is_admin(user.id):
        logger.warning(f"⚠️ Unauthorized access attempt to /admin by User ID: {user.id if user else 'Unknown'}")
        if update.message:
            await update.message.reply_html("❌ <b>Access Denied!</b> You are not authorized to use the Admin Panel.")
        return

    text = (
        "👑 <b>Master Admin Control Center ⚡</b>\n\n"
        "<i>Welcome Administrator! Select a module below to control bot configurations, "
        "manage user balance, approve withdrawals, execute mass broadcasts, or toggle feature switches.</i> 🚀"
    )

    await update.message.reply_html(text, reply_markup=build_admin_main_keyboard())


# ---------------------------------------------------------------------------
# 🎛️ MAIN ADMIN CALLBACK ROUTER
# ---------------------------------------------------------------------------
async def admin_callback_router(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """
    Routes all incoming admin panel inline button interactions.
    """
    query = update.callback_query
    if not query:
        return ConversationHandler.END

    await query.answer()
    user_id = query.from_user.id

    if not is_admin(user_id):
        await query.answer("❌ Unauthorized Action!", show_alert=True)
        return ConversationHandler.END

    data = query.data

    # 1. Navigation Back to Main Admin Panel
    if data == "nav_admin_panel":
        text = "👑 <b>Master Admin Control Center ⚡</b>\n\nSelect an admin function to proceed:"
        await query.edit_message_text(text, reply_markup=build_admin_main_keyboard(), parse_mode="HTML")
        return ConversationHandler.END

    # 2. Close Admin Panel
    elif data == "admin_close":
        await query.message.delete()
        return ConversationHandler.END

    # 3. System Toggles Submenu (ON/OFF Switches)
    elif data == "admin_system_toggles":
        maint = str(db.get_setting("maintenance_mode", "false")).lower() == "true"
        fj = str(db.get_setting("toggle_force_join", "1")) == "1"

        buttons = [
            [InlineKeyboardButton(f"🛠️ Maintenance Mode: {'🔴 ON' if maint else '🟢 OFF'}", callback_data="toggle_switch_maint")],
            [InlineKeyboardButton(f"📢 Force Join Verification: {'🟢 ON' if fj else '🔴 OFF'}", callback_data="toggle_switch_fj")],
            [InlineKeyboardButton("🔙 Back to Admin Panel 🚀", callback_data="nav_admin_panel")],
        ]
        text = "⚙️ <b>System Feature Toggles (ON / OFF)</b>\n\nClick any toggle button to switch its global operational state:"
        await query.edit_message_text(text, reply_markup=InlineKeyboardMarkup(buttons), parse_mode="HTML")

    # 4. Toggle Switch Execution
    elif data.startswith("toggle_switch_"):
        switch_type = data.replace("toggle_switch_", "")

        if switch_type == "maint":
            curr = str(db.get_setting("maintenance_mode", "false")).lower() == "true"
            db.set_setting("maintenance_mode", "false" if curr else "true")
        elif switch_type == "fj":
            curr = str(db.get_setting("toggle_force_join", "1"))
            db.set_setting("toggle_force_join", "0" if curr == "1" else "1")

        maint = str(db.get_setting("maintenance_mode", "false")).lower() == "true"
        fj = str(db.get_setting("toggle_force_join", "1")) == "1"

        buttons = [
            [InlineKeyboardButton(f"🛠️ Maintenance Mode: {'🔴 ON' if maint else '🟢 OFF'}", callback_data="toggle_switch_maint")],
            [InlineKeyboardButton(f"📢 Force Join Verification: {'🟢 ON' if fj else '🔴 OFF'}", callback_data="toggle_switch_fj")],
            [InlineKeyboardButton("🔙 Back to Admin Panel 🚀", callback_data="nav_admin_panel")],
        ]
        await query.edit_message_text("⚙️ <b>Status Updated Successfully! ⚡</b>", reply_markup=InlineKeyboardMarkup(buttons), parse_mode="HTML")

    # 5. User Balance Management Setup
    elif data == "admin_manage_balance":
        kb = InlineKeyboardMarkup([[InlineKeyboardButton("🔙 Cancel 🚀", callback_data="nav_admin_panel")]])
        text = "👤 <b>User Balance Management</b>\n\nPlease send the target <b>User Telegram ID</b> (e.g. <code>5124171378</code>):"
        await query.edit_message_text(text, reply_markup=kb, parse_mode="HTML")
        return AWAIT_USER_ID_FOR_BAL

    # 6. Pending Withdrawal Approval Module
    elif data == "admin_pending_withdraws":
        pending_list = db.get_pending_withdrawals() if hasattr(db, 'get_pending_withdrawals') else []
        
        if not pending_list:
            kb = InlineKeyboardMarkup([[InlineKeyboardButton("🔙 Back 🚀", callback_data="nav_admin_panel")]])
            await query.edit_message_text("💸 <b>Pending Withdrawals</b>\n\n✨ <i>No pending withdrawal requests found! All clean.</i>", reply_markup=kb, parse_mode="HTML")
            return ConversationHandler.END

        for withdraw in pending_list[:5]: # Display up to 5 pending items
            w_id = withdraw.get("id")
            u_id = withdraw.get("user_id")
            amount = withdraw.get("amount", 0.0)
            method = withdraw.get("method", "bKash/Nagad")
            number = withdraw.get("number", "N/A")

            text = (
                f"💸 <b>WITHDRAWAL REQUEST #{w_id}</b>\n"
                f"━━━━━━━━━━━━━━━━━━━━━\n"
                f"👤 <b>User ID:</b> <code>{u_id}</code>\n"
                f"💵 <b>Amount:</b> ৳ <code>{amount:.2f}</code>\n"
                f"🏦 <b>Method:</b> <code>{method}</code>\n"
                f"📱 <b>Account No:</b> <code>{number}</code>"
            )

            buttons = [
                [
                    InlineKeyboardButton("✅ Approve Payout", callback_data=f"wd_approve_{w_id}"),
                    InlineKeyboardButton("❌ Reject Request", callback_data=f"wd_reject_{w_id}"),
                ]
            ]
            await query.message.reply_html(text, reply_markup=InlineKeyboardMarkup(buttons))
        
        kb = InlineKeyboardMarkup([[InlineKeyboardButton("🔙 Back to Admin Panel 🚀", callback_data="nav_admin_panel")]])
        await query.message.reply_html("<i>End of pending list.</i>", reply_markup=kb)

    elif data.startswith("wd_approve_"):
        w_id = data.replace("wd_approve_", "")
        if hasattr(db, 'update_withdrawal_status'):
            db.update_withdrawal_status(w_id, "APPROVED")
        await query.edit_message_text(f"✅ <b>Withdrawal #{w_id} Approved & Processed! ⚡</b>", parse_mode="HTML")

    elif data.startswith("wd_reject_"):
        w_id = data.replace("wd_reject_", "")
        context.user_data["reject_withdraw_id"] = w_id
        kb = InlineKeyboardMarkup([[InlineKeyboardButton("🔙 Cancel 🚀", callback_data="nav_admin_panel")]])
        await query.edit_message_text(f"❌ Enter reason for rejecting Withdrawal #{w_id}:", reply_markup=kb, parse_mode="HTML")
        return AWAIT_REJECT_REASON

    # 7. User Ban / Unban Module
    elif data == "admin_ban_mgmt":
        kb = InlineKeyboardMarkup([[InlineKeyboardButton("🔙 Cancel 🚀", callback_data="nav_admin_panel")]])
        text = "🚫 <b>User Suspension & Ban Center</b>\n\nPlease send the <b>User Telegram ID</b> you wish to Ban/Unban:"
        await query.edit_message_text(text, reply_markup=kb, parse_mode="HTML")
        return AWAIT_BAN_USER_ID

    # 8. Mass Broadcast Setup
    elif data == "admin_broadcast":
        kb = InlineKeyboardMarkup([[InlineKeyboardButton("🔙 Cancel 🚀", callback_data="nav_admin_panel")]])
        text = "📢 <b>Mass Broadcast Engine 🚀</b>\n\nSend the message (Text/HTML allowed) that you want to broadcast to all registered users:"
        await query.edit_message_text(text, reply_markup=kb, parse_mode="HTML")
        return AWAIT_BROADCAST_MSG

    # 9. Update Links Setup
    elif data == "admin_update_links":
        kb = InlineKeyboardMarkup([[InlineKeyboardButton("🔙 Cancel 🚀", callback_data="nav_admin_panel")]])
        text = "🔗 <b>Update Support Username</b>\n\nSend the new Support Bot Username (e.g. <code>@Infinity_X_Support_Bot</code>):"
        await query.edit_message_text(text, reply_markup=kb, parse_mode="HTML")
        return AWAIT_SUPPORT_BOT

    # 10. Country Rates & Ranges Management Submenu
    elif data == "admin_country_mgmt":
        buttons = [
            [InlineKeyboardButton("✏️ Change Country Rate ⚡", callback_data="admin_set_rate")],
            [InlineKeyboardButton("➕ Add Range Prefix ⚡", callback_data="admin_add_range")],
            [InlineKeyboardButton("🔙 Back to Admin Panel 🚀", callback_data="nav_admin_panel")],
        ]
        text = "🌍 <b>Country Rates & Range Management</b>\n\nSelect an action to modify reward rates or range prefixes:"
        await query.edit_message_text(text, reply_markup=InlineKeyboardMarkup(buttons), parse_mode="HTML")

    elif data == "admin_set_rate":
        kb = InlineKeyboardMarkup([[InlineKeyboardButton("🔙 Cancel 🚀", callback_data="nav_admin_panel")]])
        await query.edit_message_text("✏️ Send country code and new rate (e.g. <code>usa 15.5</code>):", reply_markup=kb, parse_mode="HTML")
        return AWAIT_COUNTRY_RATE

    elif data == "admin_add_range":
        kb = InlineKeyboardMarkup([[InlineKeyboardButton("🔙 Cancel 🚀", callback_data="nav_admin_panel")]])
        await query.edit_message_text("➕ Send country code and range prefix (e.g. <code>usa +1202</code>):", reply_markup=kb, parse_mode="HTML")
        return AWAIT_RANGE_PREFIX

    # 11. System Analytics
    elif data == "admin_analytics":
        total_users = len(db.get_all_user_ids())
        kb = InlineKeyboardMarkup([[InlineKeyboardButton("🔙 Back 🚀", callback_data="nav_admin_panel")]])
        text = (
            "📊 <b>System Analytics & Health ⚡</b>\n\n"
            f"👥 <b>Total Active Users:</b> <code>{total_users}</code>\n"
            "🟢 <b>Bot Engine:</b> Python-Telegram-Bot v20+ Operational\n"
            "📡 <b>SMS Provider:</b> VoltxSMS Dual-Token Active"
        )
        await query.edit_message_text(text, reply_markup=kb, parse_mode="HTML")

    # 12. Set VoltxSMS API Key Setup
    elif data == "admin_set_voltx_key":
        kb = InlineKeyboardMarkup([[InlineKeyboardButton("🔙 Cancel 🚀", callback_data="nav_admin_panel")]])
        text = "🔑 <b>Update VoltxSMS API Key / M-Token</b>\n\nSend your new VoltxSMS API Token (or Bearer <code>ey...</code>) below:"
        await query.edit_message_text(text, reply_markup=kb, parse_mode="HTML")
        return AWAIT_VOLTX_KEY

    # 13. Balance Actions Callback (ADD / CUT)
    elif data.startswith("bal_add_"):
        target_id = int(data.replace("bal_add_", ""))
        context.user_data["target_user_id"] = target_id
        kb = InlineKeyboardMarkup([[InlineKeyboardButton("🔙 Cancel 🚀", callback_data="nav_admin_panel")]])
        await query.edit_message_text(f"➕ Enter amount (BDT ৳) to <b>ADD</b> to User ID <code>{target_id}</code>:", reply_markup=kb, parse_mode="HTML")
        return AWAIT_BAL_ADD_AMOUNT

    elif data.startswith("bal_cut_"):
        target_id = int(data.replace("bal_cut_", ""))
        context.user_data["target_user_id"] = target_id
        kb = InlineKeyboardMarkup([[InlineKeyboardButton("🔙 Cancel 🚀", callback_data="nav_admin_panel")]])
        await query.edit_message_text(f"➖ Enter amount (BDT ৳) to <b>DEDUCT</b> from User ID <code>{target_id}</code>:", reply_markup=kb, parse_mode="HTML")
        return AWAIT_BAL_CUT_AMOUNT

    return ConversationHandler.END


# ---------------------------------------------------------------------------
# 📝 ADMIN INPUT PROCESSORS (FSM Replacement)
# ---------------------------------------------------------------------------
async def process_target_user_bal(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    text = update.message.text.strip()
    if not text.isdigit():
        await update.message.reply_html("❌ Invalid User ID! Send digits only.")
        return AWAIT_USER_ID_FOR_BAL

    target_id = int(text)
    buttons = [
        [
            InlineKeyboardButton("➕ Add Balance", callback_data=f"bal_add_{target_id}"),
            InlineKeyboardButton("➖ Deduct Balance", callback_data=f"bal_cut_{target_id}"),
        ],
        [InlineKeyboardButton("🔙 Cancel 🚀", callback_data="nav_admin_panel")],
    ]
    await update.message.reply_html(
        f"👤 <b>Target User ID Selected:</b> <code>{target_id}</code>\n\nChoose balance operation:",
        reply_markup=InlineKeyboardMarkup(buttons),
    )
    return ConversationHandler.END


async def process_bal_add(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    target_id = context.user_data.get("target_user_id")
    try:
        amount = float(update.message.text.strip())
        new_bal = db.update_user_balance(target_id, amount, operation="ADD")
        await update.message.reply_html(
            f"✅ <b>Balance Added Successfully! ⚡</b>\n\n"
            f"👤 <b>User ID:</b> <code>{target_id}</code>\n"
            f"➕ <b>Added:</b> ৳ <code>{amount:.2f}</code>\n"
            f"💰 <b>New Balance:</b> ৳ <code>{new_bal:.2f}</code>"
        )
    except ValueError:
        await update.message.reply_html("❌ Invalid number format! Send valid decimal/integer.")
        return AWAIT_BAL_ADD_AMOUNT

    return ConversationHandler.END


async def process_bal_cut(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    target_id = context.user_data.get("target_user_id")
    try:
        amount = float(update.message.text.strip())
        new_bal = db.update_user_balance(target_id, amount, operation="CUT")
        await update.message.reply_html(
            f"✅ <b>Balance Deducted Successfully! ⚡</b>\n\n"
            f"👤 <b>User ID:</b> <code>{target_id}</code>\n"
            f"➖ <b>Deducted:</b> ৳ <code>{amount:.2f}</code>\n"
            f"💰 <b>New Balance:</b> ৳ <code>{new_bal:.2f}</code>"
        )
    except ValueError:
        await update.message.reply_html("❌ Invalid number format! Send valid decimal/integer.")
        return AWAIT_BAL_CUT_AMOUNT

    return ConversationHandler.END


async def process_ban_user(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    text = update.message.text.strip()
    if not text.isdigit():
        await update.message.reply_html("❌ Invalid User ID! Send digits only.")
        return AWAIT_BAN_USER_ID

    target_id = int(text)
    user_data = db.get_user(target_id)
    is_banned = user_data.get("is_banned", 0) == 1 if user_data else False

    new_status = 0 if is_banned else 1
    if hasattr(db, 'set_user_ban_status'):
        db.set_user_ban_status(target_id, new_status)

    status_str = "🟢 UNBANNED" if is_banned else "🔴 BANNED"
    await update.message.reply_html(f"✅ <b>User ID <code>{target_id}</code> status updated:</b> {status_str} ⚡")
    return ConversationHandler.END


async def process_reject_reason(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    reason = update.message.text.strip()
    w_id = context.user_data.get("reject_withdraw_id")
    
    if hasattr(db, 'update_withdrawal_status'):
        db.update_withdrawal_status(w_id, "REJECTED", reason=reason)
        
    await update.message.reply_html(f"❌ <b>Withdrawal #{w_id} Rejected.</b>\nReason: <i>{reason}</i>")
    return ConversationHandler.END


async def process_broadcast(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    broadcast_text = update.message.text
    user_ids = db.get_all_user_ids()

    await update.message.reply_html(f"🚀 Starting Mass Broadcast to <b>{len(user_ids)}</b> users...")

    success, fail = 0, 0
    for uid in user_ids:
        try:
            await context.bot.send_message(chat_id=uid, text=broadcast_text, parse_mode="HTML")
            success += 1
        except Exception:
            fail += 1

    await update.message.reply_html(
        f"🎉 <b>Broadcast Completed! ⚡</b>\n\n"
        f"✅ <b>Success:</b> {success}\n"
        f"❌ <b>Failed/Blocked:</b> {fail}"
    )
    return ConversationHandler.END


async def process_support_link(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    handle = update.message.text.strip()
    handle = handle if handle.startswith("@") else f"@{handle}"
    db.set_setting("support_bot_username", handle)
    await update.message.reply_html(f"✅ <b>Support Username Updated:</b> <code>{handle}</code> ⚡")
    return ConversationHandler.END


async def process_voltx_key(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    new_token = update.message.text.strip()
    db.set_setting("voltx_m_token", new_token)
    voltx_api.set_token(new_token)
    await update.message.reply_html(f"🎉 <b>VoltxSMS M-Token Updated & Live Activated! ⚡</b>\n\n<code>{new_token}</code>")
    return ConversationHandler.END


async def process_country_rate(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    text = update.message.text.strip()
    try:
        country, rate = text.split()
        if hasattr(db, 'set_country_rate'):
            db.set_country_rate(country.lower(), float(rate))
        await update.message.reply_html(f"✅ <b>Country Rate Updated!</b>\n<code>{country.upper()}</code> ➡️ ৳ <code>{float(rate):.2f}</code>")
    except Exception:
        await update.message.reply_html("❌ Invalid format! Use: <code>usa 15.5</code>")
        return AWAIT_COUNTRY_RATE
    return ConversationHandler.END


async def process_range_prefix(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    text = update.message.text.strip()
    try:
        parts = text.split()
        country_code = parts[0].lower()
        prefix = parts[1]
        db.add_country_range(country_code, prefix)
        await update.message.reply_html(f"✅ <b>Range Prefix Added!</b>\nCountry: <code>{country_code.upper()}</code> ➡️ Prefix: <code>{prefix}</code>")
    except Exception:
        await update.message.reply_html("❌ Invalid format! Use: <code>usa +1202</code>")
        return AWAIT_RANGE_PREFIX
    return ConversationHandler.END


# ---------------------------------------------------------------------------
# 🛠️ ADMIN HANDLER REGISTRATION ENTRY POINT
# ---------------------------------------------------------------------------
def register_admin_handlers(app) -> None:
    """Registers the Admin ConversationHandler with the Telegram Application."""
    admin_conv_handler = ConversationHandler(
        entry_points=[
            CommandHandler("admin", admin_command_entry),
            CallbackQueryHandler(admin_callback_router, pattern="^admin_")
        ],
        states={
            AWAIT_USER_ID_FOR_BAL: [MessageHandler(filters.TEXT & (~filters.COMMAND), process_target_user_bal)],
            AWAIT_BAL_ADD_AMOUNT: [MessageHandler(filters.TEXT & (~filters.COMMAND), process_bal_add)],
            AWAIT_BAL_CUT_AMOUNT: [MessageHandler(filters.TEXT & (~filters.COMMAND), process_bal_cut)],
            AWAIT_BROADCAST_MSG: [MessageHandler(filters.TEXT & (~filters.COMMAND), process_broadcast)],
            AWAIT_SUPPORT_BOT: [MessageHandler(filters.TEXT & (~filters.COMMAND), process_support_link)],
            AWAIT_VOLTX_KEY: [MessageHandler(filters.TEXT & (~filters.COMMAND), process_voltx_key)],
            AWAIT_COUNTRY_RATE: [MessageHandler(filters.TEXT & (~filters.COMMAND), process_country_rate)],
            AWAIT_RANGE_PREFIX: [MessageHandler(filters.TEXT & (~filters.COMMAND), process_range_prefix)],
            AWAIT_BAN_USER_ID: [MessageHandler(filters.TEXT & (~filters.COMMAND), process_ban_user)],
            AWAIT_REJECT_REASON: [MessageHandler(filters.TEXT & (~filters.COMMAND), process_reject_reason)],
        },
        fallbacks=[
            CallbackQueryHandler(admin_callback_router, pattern="^nav_admin_panel$"),
            CommandHandler("admin", admin_command_entry)
        ],
        allow_reentry=True
    )
    
    app.add_handler(admin_conv_handler)
    app.add_handler(CallbackQueryHandler(admin_callback_router, pattern="^(toggle_switch_|wd_|bal_)"))
