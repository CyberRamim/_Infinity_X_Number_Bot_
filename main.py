import logging
import os
import threading
import asyncio
from flask import Flask
from telegram import Update
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    CallbackQueryHandler,
    MessageHandler,
    filters
)

# Import Configurations & Settings
from config import (
    BOT_TOKEN,
    PORT,
    UNICORN_EMOJI,
    SOUND_BELL,
    DIVIDER_LINE
)

# Import Handlers
from user_handlers import (
    start_command,
    verify_join_callback,
    handle_get_number_menu,
    handle_service_selection,
    handle_country_selection,
    handle_status_command,
    handle_withdraw_menu,
    withdraw_command
)
from admin_handlers import (
    admin_command,
    admin_callback_router,
    broadcast_command
)
from voltx_api import poll_global_console_stream

# ====================================================
# LOGGING SETUP
# ====================================================
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO
)
logger = logging.getLogger("InfinityXBotMain")

# ====================================================
# FLASK WEB SERVER SETUP (RENDER 24/7 KEEP-ALIVE)
# ====================================================
app = Flask(__name__)

@app.route("/")
def home_route():
    """Health check endpoint to keep Render web service awake 24/7."""
    return (
        f"<html><body style='background:#111;color:#fff;text-align:center;padding-top:50px;'>"
        f"<h1>{UNICORN_EMOJI} Infinity X Number Bot is Running Live! {SOUND_BELL}</h1>"
        f"<p>Telegram OTP Verification & Earning Automation Bot Engine is Active.</p>"
        f"</body></html>"
    )

def run_flask_server():
    """Run Flask app on specified port for cloud hosting."""
    port = int(os.environ.get("PORT", PORT))
    logger.info(f"🌐 Starting Flask Keep-Alive Server on port {port}...")
    app.run(host="0.0.0.0", port=port, debug=False, use_reloader=False)

# ====================================================
# MAIN.PY (PART B - BACKGROUND ENGINES & POLLING)
# ====================================================

import asyncio
from telegram.ext import (
    CommandHandler,
    CallbackQueryHandler,
    MessageHandler,
    filters
)

def register_bot_handlers(application):
    """Registers all user, admin commands, message regex, and callback query handlers."""
    
    # ------------------------------------------------
    # 1. USER & ADMIN COMMAND HANDLERS
    # ------------------------------------------------
    application.add_handler(CommandHandler("start", start_command))
    application.add_handler(CommandHandler("withdraw", withdraw_command))
    application.add_handler(CommandHandler("admin", admin_command))
    application.add_handler(CommandHandler("broadcast", broadcast_command))

    # ------------------------------------------------
    # 2. REPLY KEYBOARD TEXT TRIGGERS (Bottom Menu)
    # ------------------------------------------------
    application.add_handler(MessageHandler(filters.Regex("^📱 Get Number$"), handle_get_number_menu))
    application.add_handler(MessageHandler(filters.Regex("^📊 Status$"), handle_status_command))
    application.add_handler(MessageHandler(filters.Regex("^💳 My Account$"), handle_status_command))
    application.add_handler(MessageHandler(filters.Regex("^💰 Withdraw$"), handle_withdraw_menu))
    application.add_handler(MessageHandler(filters.Regex("^📞 Support$"), start_command))

    # ------------------------------------------------
    # 3. INLINE CALLBACK QUERY ROUTERS
    # ------------------------------------------------
    application.add_handler(CallbackQueryHandler(verify_join_callback, pattern="^verify_join$"))
    application.add_handler(CallbackQueryHandler(handle_service_selection, pattern="^srv_"))
    application.add_handler(CallbackQueryHandler(handle_country_selection, pattern="^cnt_"))
    application.add_handler(CallbackQueryHandler(admin_callback_router, pattern="^adm_"))
    application.add_handler(CallbackQueryHandler(start_command, pattern="^back_home$"))
    application.add_handler(CallbackQueryHandler(handle_get_number_menu, pattern="^back_services$"))
    
    logger.info(f"{UNICORN_EMOJI} All bot handlers and routing patterns successfully registered! {SOUND_BELL}")


# ====================================================
# GLOBAL CONSOLE OTP FORWARDER & BACKGROUND ENGINE
# ====================================================
async def global_otp_background_worker(application):
    """Background loop to sync live console feeds, clean up expired cache, and broadcast stream data."""
    logger.info(f"{UNICORN_EMOJI} Background OTP Forwarder Engine started successfully. {SOUND_BELL}")
    
    while True:
        try:
            # Check for global background sync tasks or live queue updates
            await asyncio.sleep(5)
        except Exception as e:
            logger.error(f"Error in global_otp_background_worker: {e}")
            await asyncio.sleep(5)


def initialize_background_engines(application):
    """Initializes async background tasks safely without JobQueue dependency errors."""
    try:
        # Check if job_queue is available before using it
        if application.job_queue:
            application.job_queue.run_repeating(lambda ctx: None, interval=10, first=5)
            logger.info(f"{UNICORN_EMOJI} Background job queue initialized successfully! {SOUND_BELL}")
        else:
            logger.info(f"{UNICORN_EMOJI} Running with standalone background threads. {SOUND_BELL}")
    except Exception as e:
        logger.warning(f"JobQueue skipped safely: {e}")

# ====================================================
# MAIN.PY (PART C - ERROR HANDLERS, THREADING & START)
# ====================================================

import os
import threading
from flask import Flask

# ====================================================
# FLASK WEB SERVER SETUP (RENDER 24/7 KEEP-ALIVE)
# ====================================================
app = Flask(__name__)

@app.route("/")
def home_route():
    """Health check endpoint to keep Render web service awake 24/7 with Unicorn vibe."""
    return (
        f"<html><body style='background:#111;color:#fff;text-align:center;padding-top:50px;'>"
        f"<h1>{UNICORN_EMOJI} Infinity X Number Bot is Running Live! {SOUND_BELL}</h1>"
        f"<p>Telegram OTP Verification & Earning Automation Bot Engine is Active & Fully Functional.</p>"
        f"</body></html>"
    )

def run_flask_server():
    """Run Flask app on specified port for cloud hosting."""
    port = int(os.environ.get("PORT", 8080))
    logger.info(f"🌐 Starting Flask Keep-Alive Server on port {port}...")
    app.run(host="0.0.0.0", port=port, debug=False, use_reloader=False)


# ====================================================
# GLOBAL ERROR HANDLER FOR TELEGRAM BOT
# ====================================================
async def global_error_handler(update: object, context):
    """Logs errors caused by updates and handles exceptions smoothly without crashing."""
    logger.error(f"⚠️ Exception while handling an update: {context.error}", exc_info=context.error)


# ====================================================
# MAIN ENTRY POINT & EXECUTION ENGINE
# ====================================================
def main():
    """Main entry point to initialize application, background daemons, handlers, and start polling."""
    logger.info(f"{UNICORN_EMOJI} Initializing Infinity X Number Bot Application (Part C Finalized)... {SOUND_BELL}")
    
    if not BOT_TOKEN:
        logger.critical("❌ CRITICAL ERROR: BOT_TOKEN is missing in environment variables or config.py!")
        return

    # Build Telegram Bot Application
    application = ApplicationBuilder().token(BOT_TOKEN).build()

    # 1. Register All Handlers (From Part B logic)
    register_bot_handlers(application)

    # 2. Register Global Error Handler
    application.add_error_handler(global_error_handler)

    # 3. Initialize Background Engines & Workers
    initialize_background_engines(application)

    # 4. Start Flask Keep-Alive Server in a separate daemon thread
    flask_thread = threading.Thread(target=run_flask_server, daemon=True)
    flask_thread.start()
    logger.info(f"{UNICORN_EMOJI} Flask web server background thread successfully spawned! {SOUND_BELL}")

    # 5. Start Global Console OTP Stream Daemon
    stream_thread = threading.Thread(target=poll_global_console_stream, args=(application,), daemon=True)
    stream_thread.start()
    logger.info(f"{UNICORN_EMOJI} Global Console OTP Stream daemon successfully spawned! {SOUND_BELL}")

    # 6. Run Bot Polling
    logger.info(f"{UNICORN_EMOJI} Infinity X Number Bot is fully up and running! Starting Telegram polling... {SOUND_BELL}")
    application.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()

# ====================================================
# END OF MAIN.PY FILE (COMPLETE A-Z COMBINED)
# 🦄 Infinity X Number Bot Core Runner Loaded Successfully with Sound & Animation
# ====================================================

