import logging
import asyncio
import os
import sys
from aiohttp import web
from typing import Dict, Any, Optional

from telegram import Update, ReplyKeyboardRemove
from telegram.ext import (
    Application,
    ApplicationBuilder,
    CommandHandler,
    CallbackQueryHandler,
    MessageHandler,
    ContextTypes,
    filters
)

# Core Project Modules Import
from config import (
    BOT_TOKEN,
    ADMIN_IDS,
    DEFAULT_FORCE_JOIN_CHANNELS,
    SYSTEM_TOGGLES,
    DEFAULT_SUPPORT_BOT
)
from database import db
from keyboards import kb
from voltxsms_api import voltx_api
from two_fa import two_fa_engine
from otp_handler import otp_handler
from handlers.admin_panel import register_admin_handlers

# Configure High-Verbosity Logging System
logging.basicConfig(
    format="%(asctime)s - [%(levelname)s] - %(name)s - %(message)s",
    level=logging.INFO
)
logger = logging.getLogger("InfinityX_MainDriver")

# =============================================================================
# 🛡️ MIDDLEWARE: FORCE JOIN & USER REGISTRATION CHECK
# =============================================================================
async def middleware_check(update: Update, context: ContextTypes.DEFAULT_TYPE) -> bool:
    """
    Ensures user registration in Database and checks Force Join Channel requirements.
    """
    user = update.effective_user
    if not user:
        return True

    # 1. Safe User Registration
    try:
        db.register_or_get_user(
            user_id=user.id,
            username=user.username,
            first_name=user.first_name
        )
    except Exception as e:
        logger.error(f"❌ Database registration error for user {user.id}: {e}")

    # Allow Admins to Bypass Force Join Checks
    if user.id in ADMIN_IDS:
        return True

    # 2. Check Force Join Toggle State
    try:
        force_join_enabled = bool(int(db.get_setting("toggle_force_join", "1")))
    except Exception:
        force_join_enabled = True

    if not force_join_enabled:
        return True

    # Check Channel Membership Status
    try:
        channels = db.get_force_join_channels() or DEFAULT_FORCE_JOIN_CHANNELS
    except Exception as e:
        logger.warning(f"⚠️ Failed to load channels from DB, using default: {e}")
        channels = DEFAULT_FORCE_JOIN_CHANNELS

    unjoined_channels = []

    for ch in channels:
        channel_id = ch.get("channel_id")
        if not channel_id:
            continue
        try:
            member = await context.bot.get_chat_member(chat_id=channel_id, user_id=user.id)
            if member.status in ("left", "kicked"):
                unjoined_channels.append(ch)
        except Exception as e:
            logger.warning(f"⚠️ Unable to verify membership for user {user.id} in channel {channel_id}: {e}")

    if unjoined_channels:
        text = (
            "<b>📢 FORCE JOIN REQUIRED! ✨</b>\n"
            "━━━━━━━━━━━━━━━━━━━━━\n"
            "<i>To unlock full access to numbers, OTPs, and features, you must join our official channels first!</i> 🚀\n\n"
            "👇 <b>Click the channel buttons below to join, then click 'Verify & Join Complete'!</b>"
        )
        markup = kb.force_join_keyboard(unjoined_channels)
        
        try:
            if update.message:
                await update.message.reply_html(text, reply_markup=markup)
            elif update.callback_query and update.callback_query.message:
                await update.callback_query.message.reply_html(text, reply_markup=markup)
        except Exception as err:
            logger.error(f"❌ Error sending force join alert: {err}")
            
        return False

    return True

# =============================================================================
# 🚀 CORE COMMAND & USER MENU HANDLERS
# =============================================================================
async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """
    Processes /start command and renders Main Menu Reply Keyboard.
    """
    if not await middleware_check(update, context):
        return

    user = update.effective_user
    user_name = user.first_name if user else "Valued User"
    
    welcome_text = (
        f"👋 <b>WELCOME ❄️ —͟͟͞͞𖣘 {user_name}!</b>\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"🤖 <b>Infinity X Premier SMS Engine</b>-এ আপনাকে স্বাগতম! ⚡\n\n"
        f"এখানে আপনি খুব সহজেই পাবেন:\n"
        f"🔹 <b>Virtual Numbers:</b> USA, BD এবং বিশ্বব্যাপী সব দেশের নম্বর।\n"
        f"🔹 <b>Live OTP Receiver:</b> দ্রুততম সময়ে লাইভ ওটিপি রিসিভ সুবিধা (1.5s Fast Loop)।\n"
        f"🔹 <b>2FA Code Generator:</b> ইনস্ট্যান্ট সিকিউর টোকেন জেনারেটর।\n\n"
        f"👇 <i>নিচের কন্ট্রোল প্যানেল থেকে আপনার প্রয়োজনীয় সেবাটি বেছে নিন:</i>"
    )
    markup = kb.main_menu_reply_keyboard()
    
    if update.message:
        await update.message.reply_html(welcome_text, reply_markup=markup)

async def force_join_verify_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """
    Verifies user force-join state when clicking 'Verify & Join Complete'.
    """
    query = update.callback_query
    if not query:
        return

    await query.answer()

    is_joined = await middleware_check(update, context)
    if is_joined:
        try:
            if query.message:
                await query.message.delete()
        except Exception:
            pass
            
        if update.effective_chat:
            await context.bot.send_message(
                chat_id=update.effective_chat.id,
                text=(
                    "<b>✅ VERIFICATION SUCCESSFUL! ✨</b>\n"
                    "━━━━━━━━━━━━━━━━━━━━━\n"
                    "<i>Congratulations! You now have full access to all bot services and tools.</i> 🚀"
                ),
                reply_markup=kb.main_menu_reply_keyboard(),
                parse_mode="HTML"
            )

# =============================================================================
# 📱 USER REPLY KEYBOARD TEXT ROUTER
# =============================================================================
async def user_menu_text_router(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """
    Routes main menu reply keyboard text inputs.
    """
    if not update.message or not update.message.text:
        return

    text = update.message.text.strip()
    user = update.effective_user
    if not user:
        return

    # Admin Input Interceptor (For updating VoltxSMS Key)
    if context.user_data.get("awaiting_api_key"):
        if user.id in ADMIN_IDS:
            db.set_setting("voltx_api_key", text)
            context.user_data["awaiting_api_key"] = False
            await update.message.reply_html(
                f"<b>✅ VoltxSMS API Key updated successfully! 🎉</b>\n\n🔑 <b>New Token:</b> <code>{text}</code>"
            )
            return

    if not await middleware_check(update, context):
        return

    # 1. Virtual Number & USA Name Handler
    if any(keyword in text for keyword in ["Get Number", "USA Name", "USA Number", "📱", "🇺🇸"]):
        try:
            countries = db.get_active_countries()
            markup = kb.country_selection_keyboard(countries)
            await update.message.reply_html(
                "🌐 <b>SELECT AVAILABLE COUNTRY ⚡</b>\n"
                "━━━━━━━━━━━━━━━━━━━━━\n"
                "<i>Choose a target country to fetch dynamic virtual numbers:</i>",
                reply_markup=markup
            )
        except Exception as e:
            logger.error(f"Error fetching countries: {e}")
            await update.message.reply_html("❌ <b>Failed to load country list!</b> Please try again shortly.")

    # 2. My Account Handler
    elif "My Account" in text or "👤" in text:
        try:
            user_data = db.register_or_get_user(user.id, user.username, user.first_name) or {}
            balance = float(user_data.get("balance", 0.0))
            total_orders = int(user_data.get("total_orders", 0))
        except Exception as e:
            logger.error(f"Error reading user profile: {e}")
            balance = 0.0
            total_orders = 0
        
        acc_text = (
            f"👤 <b>USER PROFILE DASHBOARD 📊</b>\n"
            f"━━━━━━━━━━━━━━━━━━━━━\n"
            f"🆔 <b>User ID:</b> <code>{user.id}</code>\n"
            f"👤 <b>Name:</b> {user.full_name}\n"
            f"💰 <b>Current Balance:</b> <b>৳ {balance:.2f} BDT</b> ৳\n"
            f"📱 <b>Total Orders:</b> <code>{total_orders}</code> 📦\n"
            f"━━━━━━━━━━━━━━━━━━━━━\n"
            f"<i>💡 Keep receiving OTPs to build up your account earnings!</i> 🚀"
        )
        await update.message.reply_html(acc_text)

    # 3. Withdrawal Handler
    elif "Withdrawal" in text or "💰" in text:
        try:
            withdraw_enabled = bool(int(db.get_setting("toggle_withdrawals", "1")))
        except Exception:
            withdraw_enabled = True

        if not withdraw_enabled:
            await update.message.reply_html("🔴 <b>Withdrawals are currently undergoing maintenance!</b>")
            return

        try:
            user_data = db.register_or_get_user(user.id, user.username, user.first_name) or {}
            balance = float(user_data.get("balance", 0.0))
        except Exception:
            balance = 0.0
        
        text_out = (
            f"<b>💰 BALANCE WITHDRAWAL CENTER 💵</b>\n"
            f"━━━━━━━━━━━━━━━━━━━━━\n"
            f"📊 <b>Your Balance:</b> ৳ <code>{balance:.2f}</code> BDT\n"
            f"🎯 <b>Minimum Withdrawal:</b> ৳ <code>50.00</code> BDT\n\n"
            f"<i> Contact support below to place your withdrawal payout request!</i>"
        )
        await update.message.reply_html(text_out, reply_markup=kb.support_keyboard())

    # 4. 2FA Code Generator Handler
    elif "2FA" in text or "🛡️" in text:
        totp_dummy = "849201"
        token_dummy = f"totp_{user.id}"
        
        session = two_fa_engine.create_2fa_session(user.id, token_dummy, totp_dummy)
        
        msg = await update.message.reply_html(
            two_fa_engine._build_2fa_text(totp_dummy, session["remaining_seconds"]),
            reply_markup=two_fa_engine._build_2fa_keyboard(session["remaining_seconds"], token_dummy)
        )
        
        await two_fa_engine.start_live_countdown(
            chat_id=msg.chat_id,
            message_id=msg.message_id,
            secret_token=token_dummy,
            context=context
        )

    # 5. Support Handler
    elif "Support" in text or "☎️" in text:
        try:
            support_bot = db.get_setting("support_bot_username", DEFAULT_SUPPORT_BOT)
        except Exception:
            support_bot = DEFAULT_SUPPORT_BOT
            
        markup = kb.support_keyboard(support_bot=support_bot)
        await update.message.reply_html(
            "<b>☎️ OFFICIAL SUPPORT & UPDATES CENTER 🛡️</b>\n"
            "━━━━━━━━━━━━━━━━━━━━━\n"
            "<i>Need quick help, balance topup, or live OTP group updates? Click below:</i>",
            reply_markup=markup
        )

# =============================================================================
# 🔘 UNIVERSAL CALLBACK QUERY ROUTER
# =============================================================================
async def universal_callback_router(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """
    Handles inline button interactions across service selections, country ranges, and navigation.
    """
    query = update.callback_query
    if not query:
        return

    data = query.data or ""

    # Skip admin panel specific callbacks to allow conversation handlers to capture them
    if data.startswith(("admin_", "toggle_switch_", "bal_", "wd_")):
        return

    await query.answer()

    # Main Menu Navigation Callback
    if data == "nav_main_menu":
        if query.message:
            await query.message.reply_html("📱 <b>Main Menu Control Dashboard ⚡</b>", reply_markup=kb.main_menu_reply_keyboard())

    # Get Number Navigation Callback
    elif data == "nav_get_number":
        countries = db.get_active_countries()
        markup = kb.country_selection_keyboard(countries)
        if query.message:
            await query.message.edit_text(
                "🌐 <b>SELECT AVAILABLE COUNTRY ⚡</b>\n"
                "━━━━━━━━━━━━━━━━━━━━━\n"
                "<i>Choose a country to get instant virtual numbers:</i>",
                reply_markup=markup,
                parse_mode="HTML"
            )

    # Country Selected -> Show Services
    elif data.startswith("select_country_"):
        country_code = data.replace("select_country_", "").upper()
        services = db.get_active_services()
        markup = kb.service_selection_keyboard(services, country_code)
        if query.message:
            await query.message.edit_text(
                f"📱 <b>Select Desired Service for [{country_code}] 🎯:</b>\n"
                f"━━━━━━━━━━━━━━━━━━━━━\n"
                f"<i>Choose the application you want to receive OTP for:</i>",
                reply_markup=markup,
                parse_mode="HTML"
            )

    # Request Number Execution from VoltxSMS
    elif data.startswith("get_num_"):
        parts = data.split("_")
        if len(parts) >= 4:
            country_code = parts[2]
            service_key = parts[3]
            
            user = update.effective_user
            if query.message:
                await query.message.edit_text("🌀 <i>Connecting to VoltxSMS Gateway... Requesting live number...</i> ⚡", parse_mode="HTML")
            
            res = await voltx_api.get_number(country_code, service_key)
            
            if res.get("success"):
                order_id = res["order_id"]
                phone_num = res["phone_number"]
                used_range = res.get("used_range", "Standard")
                
                # Register Active Order in Memory Tracker
                otp_handler.register_active_order(
                    order_id=order_id,
                    user_id=user.id if user else 0,
                    phone_number=phone_num,
                    country_code=country_code,
                    service_key=service_key,
                    reward_amount=0.50
                )
                
                card_text = (
                    f"☎️ <b>NUMBER RESERVED SUCCESSFULLY! ✨</b>\n"
                    f"━━━━━━━━━━━━━━━━━━━━━\n"
                    f"📱 <b>Phone Number:</b> <code>{phone_num}</code>\n"
                    f"🌐 <b>Country Code:</b> <code>{country_code}</code> | Range: <code>{used_range}</code>\n"
                    f"🆔 <b>Order ID:</b> <code>{order_id}</code>\n\n"
                    f"⏱️ <i>Waiting for OTP... 20-Worker engine is auto-polling (1.5s loop)!</i> 🎯"
                )
                markup = kb.active_number_keyboard(order_id, country_code)
                if query.message:
                    msg = await query.message.edit_text(card_text, reply_markup=markup, parse_mode="HTML")
                    
                    # Push task to 20-Worker Queue
                    await otp_handler.start_otp_polling(
                        order_id=order_id,
                        chat_id=msg.chat_id,
                        message_id=msg.message_id,
                        context=context
                    )
            else:
                error_msg = res.get("message", res.get("error", "No stock available across ranges."))
                if query.message:
                    await query.message.edit_text(
                        f"<b>❌ Order Request Failed!</b>\n"
                        f"━━━━━━━━━━━━━━━━━━━━━\n"
                        f"⚠️ <i>Reason: {error_msg}</i>",
                        reply_markup=kb.back_button("nav_get_number"),
                        parse_mode="HTML"
                    )

# =============================================================================
# 🎯 DUMMY WEB SERVER FOR RENDER PORT SCANNING
# =============================================================================
async def handle_ping(request):
    return web.Response(text="Infinity X Premier Engine is Alive & Operational 🚀")

async def start_dummy_server(app: Application):
    try:
        app_web = web.Application()
        app_web.router.add_get('/', handle_ping)
        runner = web.AppRunner(app_web)
        await runner.setup()
        port = int(os.getenv("PORT", 8080))
        site = web.TCPSite(runner, "0.0.0.0", port)
        await site.start()
        logger.info(f"🌐 Dummy web server successfully bound to port {port}")
    except Exception as e:
        logger.error(f"⚠️ Web server failed to start: {e}")

# =============================================================================
# 🎯 MAIN INITIALIZATION & DISPATCHER BOOTSTRAP
# =============================================================================
def main() -> None:
    """
    Boots up Telegram Application instance, attaches handlers, initializes 20-Worker Queue, and starts Long Polling.
    """
    logger.info("🚀 Starting Master Infinity X Telegram Number Bot Engine...")

    if not BOT_TOKEN:
        logger.critical("❌ BOT_TOKEN is missing in config.py! Aborting startup.")
        sys.exit(1)

    # Build Telegram Bot Application
    app = ApplicationBuilder().token(BOT_TOKEN).build()

    # Lifecycle Hooks: Startup and Graceful Shutdown
    async def post_init(application: Application):
        await start_dummy_server(application)
        # Start 20-Worker Async OTP Queue
        await otp_handler.start_workers(application)

    async def post_stop(application: Application):
        # Stop 20-Worker Async OTP Queue
        await otp_handler.stop_workers()

    app.post_init = post_init
    app.post_stop = post_stop

    # 1. Register Admin Module Handlers FIRST
    try:
        register_admin_handlers(app)
        logger.info("✅ Admin module handlers loaded.")
    except Exception as e:
        logger.error(f"⚠️ Admin handlers registration warning: {e}")

    # 2. Register Core Commands
    app.add_handler(CommandHandler("start", start_command))

    # 3. Register Callback Handlers
    app.add_handler(CallbackQueryHandler(force_join_verify_callback, pattern="^check_force_join$"))
    app.add_handler(CallbackQueryHandler(universal_callback_router))

    # 4. Register Menu Text Filter Router (Catches all reply keyboard text clicks)
    app.add_handler(MessageHandler(filters.TEXT & (~filters.COMMAND), user_menu_text_router))

    # Boot Polling
    logger.info("🟢 Bot is active and listening for updates from Telegram...")
    app.run_polling(drop_pending_updates=True)

if __name__ == "__main__":
    main()
        
