import logging
from typing import Dict, Any
from telegram import Update, InlineKeyboardMarkup, InlineKeyboardButton
from telegram.ext import (
    ContextTypes, 
    CommandHandler, 
    CallbackQueryHandler, 
    MessageHandler, 
    filters
)

from config import ADMIN_IDS, DEFAULT_SUPPORT_BOT, DEFAULT_OTP_GROUP_LINK
from database import db
from keyboards import kb

logger = logging.getLogger("AdminPanelHandler")

# Global dynamic admin state tracking for multi-step prompts
ADMIN_STATES: Dict[int, Dict[str, Any]] = {}

class AdminPanelHandler:
    """
    =============================================================================
    MASTER ADMIN PANEL CONTROL ENGINE
    Provides Command & Callback Handlers for User Balance Management (+/-),
    System Wide Mass Broadcasts, Dynamic System Toggles (ON/OFF), Custom
    Country Rates & Range Management, and Bot Configuration Settings.
    =============================================================================
    """

    # ---------------------------------------------------------------------------
    # 👑 /admin COMMAND ENTRY POINT
    # ---------------------------------------------------------------------------
    @staticmethod
    async def admin_command_entry(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """
        Processes /admin command and verifies administrative permissions.
        """
        user = update.effective_user
        if not user or user.id not in ADMIN_IDS:
            logger.warning(f"⚠️ Unauthorized access attempt to /admin by User ID: {user.id if user else 'Unknown'}")
            if update.message:
                await update.message.reply_text("❌ <b>Access Denied!</b> You are not authorized to use the Admin Panel.", parse_mode="HTML")
            return

        text = (
            "👑 <b>Master Admin Control Center</b>\n\n"
            "Welcome Administrator! Select a module below to control bot configurations, "
            "manage user balance, execute mass broadcasts, or toggle feature switches."
        )
        markup = kb.admin_panel_keyboard()

        if update.message:
            await update.message.reply_text(text, reply_markup=markup, parse_mode="HTML")
        elif update.callback_query:
            await update.callback_query.answer()
            await update.callback_query.edit_message_text(text, reply_markup=markup, parse_mode="HTML")

    # ---------------------------------------------------------------------------
    # 🎛️ MAIN ADMIN CALLBACK ROUTER
    # ---------------------------------------------------------------------------
    @staticmethod
    async def admin_callback_router(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """
        Routes all incoming admin panel inline button interactions.
        """
        query = update.callback_query
        user = update.effective_user

        if not query or not user or user.id not in ADMIN_IDS:
            if query:
                await query.answer("❌ Unauthorized Action!", show_alert=True)
            return

        await query.answer()
        data = query.data

        # 1. Navigation Back to Main Admin Panel
        if data == "nav_admin_panel":
            text = "👑 <b>Master Admin Control Center</b>\n\nSelect an admin function to proceed:"
            markup = kb.admin_panel_keyboard()
            await query.edit_message_text(text, reply_markup=markup, parse_mode="HTML")

        # 2. Close Admin Panel Panel
        elif data == "admin_close":
            await query.delete_message()

        # 3. System Toggles Submenu (ON/OFF Switches)
        elif data == "admin_system_toggles":
            toggles = {
                "FORCE_JOIN": bool(int(db.get_setting("toggle_force_join", "1"))),
                "SOUND_EFFECTS": bool(int(db.get_setting("toggle_sound_effects", "1"))),
                "MAINTENANCE_MODE": bool(int(db.get_setting("toggle_maintenance", "0"))),
                "FREE_NUMBERS": bool(int(db.get_setting("toggle_free_numbers", "1"))),
                "WITHDRAWALS": bool(int(db.get_setting("toggle_withdrawals", "1")))
            }
            text = "⚙️ <b>System Feature Toggles (ON / OFF)</b>\n\nClick any toggle button to switch its global operational state:"
            markup = kb.admin_toggles_keyboard(toggles)
            await query.edit_message_text(text, reply_markup=markup, parse_mode="HTML")

        # 4. Handle System Toggle Switch Actions
        elif data.startswith("toggle_switch_"):
            key = data.replace("toggle_switch_", "").lower()
            current_val = db.get_setting(f"toggle_{key}", "1")
            new_val = "0" if current_val == "1" else "1"
            db.set_setting(f"toggle_{key}", new_val)

            # Re-render updated toggles menu
            toggles = {
                "FORCE_JOIN": bool(int(db.get_setting("toggle_force_join", "1"))),
                "SOUND_EFFECTS": bool(int(db.get_setting("toggle_sound_effects", "1"))),
                "MAINTENANCE_MODE": bool(int(db.get_setting("toggle_maintenance", "0"))),
                "FREE_NUMBERS": bool(int(db.get_setting("toggle_free_numbers", "1"))),
                "WITHDRAWALS": bool(int(db.get_setting("toggle_withdrawals", "1")))
            }
            markup = kb.admin_toggles_keyboard(toggles)
            await query.edit_message_text(
                "⚙️ <b>System Feature Toggles (ON / OFF)</b>\n\nStatus updated successfully!",
                reply_markup=markup,
                parse_mode="HTML"
            )

        # 5. User Balance Management Setup
        elif data == "admin_manage_balance":
            ADMIN_STATES[user.id] = {"action": "AWAIT_USER_ID_FOR_BAL"}
            text = (
                "👤 <b>User Balance Management</b>\n\n"
                "Please send the target <b>User Telegram ID</b> (e.g. <code>5124171378</code>):"
            )
            await query.edit_message_text(text, reply_markup=kb.back_button("nav_admin_panel"), parse_mode="HTML")

        # 6. Mass Broadcast Setup
        elif data == "admin_broadcast":
            ADMIN_STATES[user.id] = {"action": "AWAIT_BROADCAST_MSG"}
            text = (
                "📢 <b>Mass Broadcast Engine</b>\n\n"
                "Send the message (Text, Photos, HTML formatting allowed) that you want to send to all bot users:"
            )
            await query.edit_message_text(text, reply_markup=kb.back_button("nav_admin_panel"), parse_mode="HTML")

        # 7. Update Links Setup
        elif data == "admin_update_links":
            ADMIN_STATES[user.id] = {"action": "AWAIT_SUPPORT_BOT_USERNAME"}
            text = (
                "🔗 <b>Update System Links</b>\n\n"
                "Send the new Support Bot Username (e.g. <code>@Infinity_X_Support_Bot</code>):"
            )
            await query.edit_message_text(text, reply_markup=kb.back_button("nav_admin_panel"), parse_mode="HTML")

        # 8. Country Rates & Ranges Management Submenu
        elif data == "admin_country_mgmt":
            text = (
                "🌍 <b>Country Rates & Range Management</b>\n\n"
                "Select an action to modify country BDT reward rates or add range prefixes:"
            )
            buttons = [
                [InlineKeyboardButton("✏️ Change Country Rate", callback_data="admin_set_rate")],
                [InlineKeyboardButton("➕ Add Range Prefix", callback_data="admin_add_range")],
                [InlineKeyboardButton("🔙 Back to Admin Panel", callback_data="nav_admin_panel")]
            ]
            await query.edit_message_text(text, reply_markup=InlineKeyboardMarkup(buttons), parse_mode="HTML")

        # 9. System Analytics Submenu
        elif data == "admin_analytics":
            total_users = len(db.get_all_user_ids())
            text = (
                "📊 <b>System Analytics & Health</b>\n\n"
                f"👥 <b>Total Users:</b> <code>{total_users}</code>\n"
                "🟢 <b>Bot Status:</b> Operational & Active\n"
                "📡 <b>Provider API:</b> VoltxSMS Integrated"
            )
            await query.edit_message_text(text, reply_markup=kb.back_button("nav_admin_panel"), parse_mode="HTML")

        # 10. Set VoltxSMS API Key Setup
        elif data == "admin_set_voltx_key":
            ADMIN_STATES[user.id] = {"action": "AWAIT_VOLTX_API_KEY"}
            text = (
                "🔑 <b>Update VoltxSMS API Key</b>\n\n"
                "Send your new VoltxSMS API Key / Mouth Token below:"
            )
            await query.edit_message_text(text, reply_markup=kb.back_button("nav_admin_panel"), parse_mode="HTML")
            

        # 11. Handle Balance Action Execution Buttons
        elif data.startswith("bal_add_"):
            target_id = int(data.replace("bal_add_", ""))
            ADMIN_STATES[user.id] = {"action": "AWAIT_BAL_ADD_AMOUNT", "target_user_id": target_id}
            await query.edit_message_text(
                f"➕ Enter the amount (BDT ৳) to <b>ADD</b> to User ID <code>{target_id}</code>:",
                reply_markup=kb.back_button("nav_admin_panel"),
                parse_mode="HTML"
            )

        elif data.startswith("bal_cut_"):
            target_id = int(data.replace("bal_cut_", ""))
            ADMIN_STATES[user.id] = {"action": "AWAIT_BAL_CUT_AMOUNT", "target_user_id": target_id}
            await query.edit_message_text(
                f"➖ Enter the amount (BDT ৳) to <b>CUT</b> from User ID <code>{target_id}</code>:",
                reply_markup=kb.back_button("nav_admin_panel"),
                parse_mode="HTML"
            )

    # ---------------------------------------------------------------------------
    # 📝 ADMIN TEXT INPUT PROCESSOR
    # ---------------------------------------------------------------------------
    @staticmethod
    async def process_admin_input(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """
        Processes multi-step input text sent by administrators (e.g., amounts, broadcasts, IDs).
        """
        user = update.effective_user
        if not user or user.id not in ADMIN_IDS or not update.message or not update.message.text:
            return

        state = ADMIN_STATES.get(user.id)
        if not state:
            return  # Not expecting input from this admin

        action = state.get("action")
        input_text = update.message.text.strip()

        # Step A: Process Target User ID for Balance Management
        if action == "AWAIT_USER_ID_FOR_BAL":
            if not input_text.isdigit():
                await update.message.reply_text("❌ Invalid User ID! Please send numbers only.")
                return

            target_user_id = int(input_text)
            ADMIN_STATES[user.id] = {"action": "NONE"}
            
            text = f"👤 <b>Selected Target User:</b> <code>{target_user_id}</code>\n\nChoose balance action:"
            markup = kb.admin_balance_action_keyboard(target_user_id)
            await update.message.reply_text(text, reply_markup=markup, parse_mode="HTML")

        # Step B: Process Balance Addition
        elif action == "AWAIT_BAL_ADD_AMOUNT":
            target_id = state.get("target_user_id")
            try:
                amount = float(input_text)
                new_bal = db.update_user_balance(target_id, amount, operation="ADD")
                ADMIN_STATES[user.id] = {"action": "NONE"}
                
                await update.message.reply_text(
                    f"✅ <b>Balance Added Successfully!</b>\n\n"
                    f"👤 <b>User ID:</b> <code>{target_id}</code>\n"
                    f"➕ <b>Added:</b> ৳ <code>{amount:.3f}</code>\n"
                    f"💰 <b>New Total Balance:</b> ৳ <code>{new_bal:.3f}</code>",
                    parse_mode="HTML"
                )
            except ValueError:
                await update.message.reply_text("❌ Invalid amount format! Send numbers (e.g. 5.50).")

        # Step C: Process Balance Cut
        elif action == "AWAIT_BAL_CUT_AMOUNT":
            target_id = state.get("target_user_id")
            try:
                amount = float(input_text)
                new_bal = db.update_user_balance(target_id, amount, operation="CUT")
                ADMIN_STATES[user.id] = {"action": "NONE"}
                
                await update.message.reply_text(
                    f"✅ <b>Balance Cut Successfully!</b>\n\n"
                    f"👤 <b>User ID:</b> <code>{target_id}</code>\n"
                    f"➖ <b>Deducted:</b> ৳ <code>{amount:.3f}</code>\n"
                    f"💰 <b>New Total Balance:</b> ৳ <code>{new_bal:.3f}</code>",
                    parse_mode="HTML"
                )
            except ValueError:
                await update.message.reply_text("❌ Invalid amount format! Send numbers (e.g. 2.00).")

        # Step D: Execute Mass Broadcast
        elif action == "AWAIT_BROADCAST_MSG":
            ADMIN_STATES[user.id] = {"action": "NONE"}
            user_ids = db.get_all_user_ids()
            
            await update.message.reply_text(f"🚀 Starting Mass Broadcast to <b>{len(user_ids)}</b> registered users...", parse_mode="HTML")
            
            success_count = 0
            fail_count = 0

            for uid in user_ids:
                try:
                    await context.bot.send_message(chat_id=uid, text=input_text, parse_mode="HTML")
                    success_count += 1
                except Exception:
                    fail_count += 1

            await update.message.reply_text(
                f"🎉 <b>Broadcast Execution Completed!</b>\n\n"
                f"✅ <b>Success:</b> {success_count}\n"
                f"❌ <b>Failed/Blocked:</b> {fail_count}",
                parse_mode="HTML"
            )

        # Step E: Update Support Bot Handle
        elif action == "AWAIT_SUPPORT_BOT_USERNAME":
            new_handle = input_text if input_text.startswith("@") else f"@{input_text}"
            db.set_setting("support_bot_username", new_handle)
            ADMIN_STATES[user.id] = {"action": "NONE"}
            
            await update.message.reply_text(
                f"✅ <b>Support Bot Updated!</b>\n\nNew Handle: <code>{new_handle}</code>",
                parse_mode="HTML"
            )
                # Step F: Update VoltxSMS API Key
        elif action == "AWAIT_VOLTX_API_KEY":
            new_api_key = input_text
            db.set_setting("voltx_api_key", new_api_key)
            ADMIN_STATES[user.id] = {"action": "NONE"}

            await update.message.reply_text(
                f"✅ <b>VoltxSMS API Key Successfully Updated!</b>\n\n"
                f"🔑 <b>New Token:</b> <code>{new_api_key}</code>",
                parse_mode="HTML"
            )

def register_admin_handlers(application) -> None:
    """
    Registers admin panel command, callback, and input handlers into Application dispatcher.
    """
    application.add_handler(CommandHandler("admin", AdminPanelHandler.admin_command_entry))
    application.add_handler(CallbackQueryHandler(AdminPanelHandler.admin_callback_router, pattern="^(admin_|nav_admin_panel|toggle_switch_|bal_|admin_analytics|admin_set_voltx_key)"))
    application.add_handler(MessageHandler(filters.TEXT & (~filters.COMMAND), AdminPanelHandler.process_admin_input))
        
