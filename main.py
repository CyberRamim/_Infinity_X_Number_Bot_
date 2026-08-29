import logging
import asyncio
import os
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

# Configure Logging System
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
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
        logger.error(f"❌ Database registration error: {e}")

    # Allow Admins to Bypass Force Join Checks
    if user.id in ADMIN_IDS:
        return True

    # 2. Check Force Join Toggle State
    try:
        force_join_enabled = bool(int(db.get_setting("toggle_force_join", "1")))
    except Exception:
        force_join_enabled = False

    if not force_join_enabled:
        return True

    # Check Channel Membership Status
    channels = db.get_force_join_channels() or DEFAULT_FORCE_JOIN_CHANNELS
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
            logger.warning(f"⚠️ Unable to verify membership for {channel_id}: {e}")

    if unjoined_channels:
        text = (
            "<b>📢 Force Join Required!</b>\n\n"
            "To use this bot, you must join our official channels first. "
            "Click the buttons below to join, then click <b>Verify & Join Complete</b>!"
        )
        markup = kb.force_join_keyboard(unjoined_channels)
        
        if update.message:
            await update.message.reply_text(text, reply_markup=markup, parse_mode="HTML")
        elif update.callback_query:
            await update.callback_query.message.reply_text(text, reply_markup=markup, parse_mode="HTML")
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
    welcome_text = (
        f"👋 <b>Welcome {user.first_name if user else 'User'}!</b>\n\n"
        "🤖 <b>Infinity X Number Bot</b>-এ আপনাকে স্বাগতম!\n"
        "এখানে আপনি ভার্চুয়াল নম্বর, লাইভ OTP সেবা, এবং দ্রুত 2FA কোড জেনারেট করতে পারবেন।\n\n"
        "👇 নিচের বোতামগুলো ব্যবহার করে আপনার পছন্দমতো সার্ভিস সিলেক্ট করুন:"
    )
    markup = kb.main_menu_reply_keyboard()
    
    if update.message:
        await update.message.reply_text(welcome_text, reply_markup=markup, parse_mode="HTML")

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
        await query.message.delete()
        await query.message.reply_text(
            "✅ <b>Verification Successful!</b> You can now use all features of the bot.",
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
            await update.message.reply_text(
                f"✅ <b>VoltxSMS API Key updated successfully!</b>\n\n🔑 <b>New Token:</b> <code>{text}</code>",
                parse_mode="HTML"
            )
            return

    if not await middleware_check(update, context):
        return

    # 1. Virtual Number & USA Name Handler
    if any(keyword in text for keyword in ["Get Number", "USA Name", "USA Number", "📱", "🇺🇸"]):
        try:
            countries = db.get_active_countries()
            markup = kb.country_selection_keyboard(countries)
            await update.message.reply_text(
                "🌐 <b>Select Available Country:</b>\nChoose a country to get instant numbers:",
                reply_markup=markup,
                parse_mode="HTML"
            )
        except Exception as e:
            logger.error(f"Error fetching countries: {e}")
            await update.message.reply_text("❌ Failed to load country list. Please try again.")

    # 2. My Account Handler
    elif "My Account" in text or "👤" in text:
        try:
            user_data = db.register_or_get_user(user.id, user.username, user.first_name) or {}
            balance = user_data.get("balance", 0.0)
            total_orders = user_data.get("total_orders", 0)
        except Exception:
            balance = 0.0
            total_orders = 0
        
        acc_text = (
            "👤 <b>User Profile Details</b>\n\n"
            f"🆔 <b>User ID:</b> <code>{user.id}</code>\n"
            f"👤 <b>Name:</b> {user.full_name}\n"
            f"💰 <b>Current Balance:</b> ৳ <code>{balance:.3f}</code> BDT\n"
            f"📱 <b>Total Orders:</b> {total_orders}"
        )
        await update.message.reply_text(acc_text, parse_mode="HTML")

    # 3. Withdrawal Handler
    elif "Withdrawal" in text or "💰" in text:
        try:
            withdraw_enabled = bool(int(db.get_setting("toggle_withdrawals", "1")))
        except Exception:
            withdraw_enabled = True

        if not withdraw_enabled:
            await update.message.reply_text("🔴 <b>Withdrawals are currently disabled by Admin!</b>", parse_mode="HTML")
            return

        try:
            user_data = db.register_or_get_user(user.id, user.username, user.first_name) or {}
            balance = user_data.get("balance", 0.0)
        except Exception:
            balance = 0.0
        
        text_out = (
            "💰 <b>Balance Withdrawal Request</b>\n\n"
            f"Your Balance: ৳ <code>{balance:.3f}</code> BDT\n"
            "Minimum payout threshold: ৳ 50.00 BDT.\n\n"
            "Contact Admin / Support to process manual withdrawals."
        )
        await update.message.reply_text(text_out, reply_markup=kb.support_keyboard(), parse_mode="HTML")

    # 4. 2FA Code Generator Handler
    elif "2FA" in text or "🛡️" in text:
        totp_dummy = "849201"
        token_dummy = f"totp_{user.id}"
        
        session = two_fa_engine.create_2fa_session(user.id, token_dummy, totp_dummy)
        
        msg = await update.message.reply_text(
            two_fa_engine._build_2fa_text(totp_dummy, session["remaining_seconds"]),
            reply_markup=kb.two_fa_countdown_keyboard(session["remaining_seconds"], token_dummy),
            parse_mode="HTML"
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
        await update.message.reply_text(
            "☎️ <b>Official Support & Channel Links</b>\n\nClick below to contact Admin or Join Live OTP Group:",
            reply_markup=markup,
            parse_mode="HTML"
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

    await query.answer()
    data = query.data

    # Main Menu Navigation Callback
    if data == "nav_main_menu":
        await query.message.reply_text("📱 <b>Main Menu</b>", reply_markup=kb.main_menu_reply_keyboard(), parse_mode="HTML")

    # Get Number Navigation Callback
    elif data == "nav_get_number":
        countries = db.get_active_countries()
        markup = kb.country_selection_keyboard(countries)
        await query.edit_message_text(
            "🌐 <b>Select Available Country:</b>\nChoose a country to get instant numbers:",
            reply_markup=markup,
            parse_mode="HTML"
        )

    # Country Selected -> Show Services
    elif data.startswith("select_country_"):
        country_code = data.replace("select_country_", "").upper()
        services = db.get_active_services()
        markup = kb.service_selection_keyboard(services, country_code)
        await query.edit_message_text(
            f"📱 <b>Select Service for Country [{country_code}]:</b>",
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
            await query.edit_message_text("🔄 <i>Requesting number from VoltxSMS API... Please wait...</i>", parse_mode="HTML")
            
            res = await voltx_api.get_number(country_code, service_key)
            
            if res.get("success"):
                order_id = res["order_id"]
                phone_num = res["phone_number"]
                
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
                    f"📱 <b>Number Reserved Successfully!</b>\n\n"
                    f"📞 <b>Phone Number:</b> <code>{phone_num}</code>\n"
                    f"🌍 <b>Country:</b> {country_code}\n"
                    f"🆔 <b>Order ID:</b> <code>{order_id}</code>\n\n"
                    "⏳ <i>Waiting for OTP... Polling server automatically...</i>"
                )
                markup = kb.active_number_keyboard(order_id, country_code)
                msg = await query.edit_message_text(card_text, reply_markup=markup, parse_mode="HTML")
                
                await otp_handler.start_otp_polling(
                    order_id=order_id,
                    chat_id=msg.chat_id,
                    message_id=msg.message_id,
                    context=context
                )
            else:
                error_msg = res.get("error", "Failed to fetch number!")
                await query.edit_message_text(
                    f"❌ <b>Order Failed!</b>\n\n<code>{error_msg}</code>",
                    reply_markup=kb.back_button("nav_get_number"),
                    parse_mode="HTML"
                )

# =============================================================================
# 🎯 DUMMY WEB SERVER FOR RENDER PORT SCANNING
# =============================================================================
async def handle_ping(request):
    return web.Response(text="Bot is Alive & Operational!")

async def start_dummy_server():
    app_web = web.Application()
    app_web.router.add_get('/', handle_ping)
    runner = web.AppRunner(app_web)
    await runner.setup()
    port = int(os.getenv("PORT", 8080))
    site = web.TCPSite(runner, "0.0.0.0", port)
    await site.start()
    logger.info(f"🌐 Dummy web server bound to port {port}")

# =============================================================================
# 🎯 MAIN INITIALIZATION & DISPATCHER BOOTSTRAP
# =============================================================================
def main() -> None:
    """
    Boots up Telegram Application instance, attaches handlers, and starts Long Polling.
    """
    logger.info("🚀 Starting Master Infinity X Telegram Number Bot Engine...")

    if not BOT_TOKEN:
        logger.critical("❌ BOT_TOKEN is missing in config.py! Aborting startup.")
        return

    # Build Telegram Bot Application
    app = ApplicationBuilder().token(BOT_TOKEN).build()

    # Attach Web Server on Startup for Render compatibility
    async def post_init(application):
        await start_dummy_server()

    app.post_init = post_init

    # 1. Register Admin Module Handlers FIRST
    register_admin_handlers(app)

    # 2. Register Commands
    app.add_handler(CommandHandler("start", start_command))

    # 3. Register Callbacks
    app.add_handler(CallbackQueryHandler(force_join_verify_callback, pattern="^check_force_join$"))
    app.add_handler(CallbackQueryHandler(universal_callback_router))

    # 4. Register Menu Text Filter Router (Catches all reply keyboard text clicks)
    app.add_handler(MessageHandler(filters.TEXT & (~filters.COMMAND), user_menu_text_router))

    # Boot Polling
    logger.info("🟢 Bot is active and listening for updates...")
    app.run_polling(drop_pending_updates=True)

if __name__ == "__main__":
    main()
            
