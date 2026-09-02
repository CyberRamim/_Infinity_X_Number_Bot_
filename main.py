"""
====================================================
🦄 INFINITY X NUMBER BOT - MAIN FILE
====================================================
A complete Telegram OTP Bot with:
- Force Join System
- Auto Number Generation
- OTP Detection
- Balance & Withdraw System
- Full Admin Panel
- Auto Country/Service/Range Detection
====================================================
"""
# main.py এর একদম শুরুতে এই লাইন যোগ করুন (ইমপোর্টের পর):
import sys
import os
import logging
import asyncio
import json
import time
from datetime import datetime, timedelta

# ====================================================
# FLASK FOR WEBHOOK
# ====================================================
from flask import Flask, request, jsonify

# ====================================================
# TELEGRAM IMPORTS
# ====================================================
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup, BotCommand
from telegram.constants import ParseMode
from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
    MessageHandler,
    filters,
    ContextTypes,
)

# ====================================================
# ENVIRONMENT & UTILITY
# ====================================================
from dotenv import load_dotenv
import pytz

# ====================================================
# LOAD CONFIGURATION
# ====================================================
load_dotenv()

# ====================================================
# LOGGING SETUP
# ====================================================
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# ====================================================
# FLASK APP FOR WEBHOOK
# ====================================================
app = Flask(__name__)

# ====================================================
# BOT CONFIGURATION
# ====================================================
BOT_TOKEN = os.getenv('BOT_TOKEN')
PORT = int(os.getenv('PORT', 8080))
WEBHOOK_URL = os.getenv('WEBHOOK_URL', '')
ADMIN_IDS = [int(x.strip()) for x in os.getenv('ADMIN_IDS', '').split(',') if x.strip()]
CHANNEL_ID = os.getenv('CHANNEL_ID', '')
CHANNEL_LINK = os.getenv('CHANNEL_LINK', '')
OTP_GROUP_ID = os.getenv('OTP_GROUP_ID', '')
MONGODB_URI = os.getenv('MONGODB_URI', '')
API_KEY = os.getenv('API_KEY', '')
API_URL = os.getenv('API_URL', '')

# ====================================================
# CHECK REQUIRED CONFIGURATIONS
# ====================================================
if not BOT_TOKEN:
    logger.error("❌ BOT_TOKEN not found in environment variables!")
    exit(1)

if not MONGODB_URI:
    logger.error("❌ MONGODB_URI not found in environment variables!")
    exit(1)

if not API_KEY:
    logger.error("❌ API_KEY not found in environment variables!")
    exit(1)

logger.info("✅ All configurations loaded successfully!")

# ====================================================
# IMPORT CUSTOM MODULES (After config check)
# ====================================================
from database import Database
from api import VoltxSMSAPI
from handlers import Handlers
from admin import AdminPanel
from inline import InlineHandlers
from utils import Utils

# ====================================================
# INITIALIZE DATABASE AND API
# ====================================================
try:
    db = Database(MONGODB_URI)
    logger.info("✅ Database connected successfully!")
except Exception as e:
    logger.error(f"❌ Database connection failed: {e}")
    exit(1)

try:
    api = VoltxSMSAPI(API_KEY, API_URL)
    logger.info("✅ API initialized successfully!")
except Exception as e:
    logger.error(f"❌ API initialization failed: {e}")
    exit(1)

# ====================================================
# INITIALIZE HANDLERS
# ====================================================
print("🔄 Initializing Utils...")
utils = Utils()
print("✅ Utils created successfully!")

print("🔄 Initializing Handlers...")
handlers = Handlers(db, api, utils)
print("✅ Handlers created successfully!")
print(f"🔍 Has handle_text_message: {hasattr(handlers, 'handle_text_message')}")

if not hasattr(handlers, 'handle_text_message'):
    print("❌ CRITICAL ERROR: handle_text_message not found in handlers!")
    exit(1)

print("🔄 Initializing AdminPanel...")
admin_panel = AdminPanel(db, api, utils)
print("✅ AdminPanel created successfully!")

print("🔄 Initializing InlineHandlers...")
inline_handlers = InlineHandlers(db, api, utils)
print("✅ InlineHandlers created successfully!")

# ====================================================
# TELEGRAM APPLICATION SETUP
# ====================================================
application = Application.builder().token(BOT_TOKEN).build()

# ✅ ডিবাগ চেক (যোগ করুন)
print(f"✅ Application created with token: {BOT_TOKEN[:10]}...")
print(f"✅ Application type: {type(application)}")
print(f"✅ Application bot: {application.bot}")

if not application or not application.bot:
    print("❌ CRITICAL: Application or bot is None!")
    exit(1)

# ====================================================
# COMMAND HANDLERS
# ====================================================
@application.add_handler(CommandHandler("start", handlers.start_command))
@application.add_handler(CommandHandler("help", handlers.help_command))
@application.add_handler(CommandHandler("balance", handlers.balance_command))
@application.add_handler(CommandHandler("withdraw", handlers.withdraw_command))
@application.add_handler(CommandHandler("admin", admin_panel.admin_command))
@application.add_handler(CommandHandler("status", handlers.status_command))

# ====================================================
# CALLBACK QUERY HANDLERS
# ====================================================
@application.add_handler(CallbackQueryHandler(inline_handlers.handle_callback, pattern="^main_menu$"))
@application.add_handler(CallbackQueryHandler(inline_handlers.handle_callback, pattern="^get_number$"))
@application.add_handler(CallbackQueryHandler(inline_handlers.handle_callback, pattern="^service_"))
@application.add_handler(CallbackQueryHandler(inline_handlers.handle_callback, pattern="^country_"))
@application.add_handler(CallbackQueryHandler(inline_handlers.handle_callback, pattern="^number_"))
@application.add_handler(CallbackQueryHandler(inline_handlers.handle_callback, pattern="^change_number$"))
@application.add_handler(CallbackQueryHandler(inline_handlers.handle_callback, pattern="^change_country$"))
@application.add_handler(CallbackQueryHandler(inline_handlers.handle_callback, pattern="^balance$"))
@application.add_handler(CallbackQueryHandler(inline_handlers.handle_callback, pattern="^withdraw$"))
@application.add_handler(CallbackQueryHandler(inline_handlers.handle_callback, pattern="^support$"))
@application.add_handler(CallbackQueryHandler(inline_handlers.handle_callback, pattern="^withdraw_method_"))
@application.add_handler(CallbackQueryHandler(inline_handlers.handle_callback, pattern="^back_"))
@application.add_handler(CallbackQueryHandler(inline_handlers.handle_callback, pattern="^admin_panel$"))
@application.add_handler(CallbackQueryHandler(inline_handlers.handle_callback, pattern="^user_management$"))
@application.add_handler(CallbackQueryHandler(inline_handlers.handle_callback, pattern="^system_config$"))
@application.add_handler(CallbackQueryHandler(inline_handlers.handle_callback, pattern="^broadcast$"))
@application.add_handler(CallbackQueryHandler(inline_handlers.handle_callback, pattern="^maintenance$"))
@application.add_handler(CallbackQueryHandler(inline_handlers.handle_callback, pattern="^withdraw_ar$"))
@application.add_handler(CallbackQueryHandler(inline_handlers.handle_callback, pattern="^force_join$"))
@application.add_handler(CallbackQueryHandler(inline_handlers.handle_callback, pattern="^otp_group$"))
@application.add_handler(CallbackQueryHandler(inline_handlers.handle_callback, pattern="^country_manager$"))
@application.add_handler(CallbackQueryHandler(inline_handlers.handle_callback, pattern="^api_key$"))
@application.add_handler(CallbackQueryHandler(inline_handlers.handle_callback, pattern="^rate_fix$"))
@application.add_handler(CallbackQueryHandler(inline_handlers.handle_callback, pattern="^approve_withdraw_"))
@application.add_handler(CallbackQueryHandler(inline_handlers.handle_callback, pattern="^reject_withdraw_"))
@application.add_handler(CallbackQueryHandler(inline_handlers.handle_callback, pattern="^toggle_service_"))
@application.add_handler(CallbackQueryHandler(inline_handlers.handle_callback, pattern="^add_range_"))
@application.add_handler(CallbackQueryHandler(inline_handlers.handle_callback, pattern="^remove_range_"))
@application.add_handler(CallbackQueryHandler(inline_handlers.handle_callback, pattern="^add_country_"))
@application.add_handler(CallbackQueryHandler(inline_handlers.handle_callback, pattern="^remove_country_"))
@application.add_handler(CallbackQueryHandler(inline_handlers.handle_callback, pattern="^confirm_"))
@application.add_handler(CallbackQueryHandler(inline_handlers.handle_callback, pattern="^cancel_"))

# ====================================================
# MESSAGE HANDLER (For text inputs)
# ====================================================
@application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handlers.handle_text_message))

# ====================================================
# SETUP BOT COMMANDS
# ====================================================
async def set_bot_commands():
    commands = [
        BotCommand("start", "🚀 Start the bot"),
        BotCommand("help", "🆘 Get help"),
        BotCommand("balance", "💰 Check your balance"),
        BotCommand("withdraw", "💳 Withdraw money"),
        BotCommand("admin", "🔐 Admin Panel (Admins only)"),
        BotCommand("status", "📊 Check bot status"),
    ]
    await application.bot.set_my_commands(commands)
    logger.info("✅ Bot commands set successfully!")

# ====================================================
# AUTO UPDATE SYSTEM (Runs every 5 minutes)
# ====================================================
async def auto_update():
    """Auto update countries, services, and ranges from API"""
    while True:
        try:
            logger.info("🔄 Running auto update...")
            
            # Get live services from API
            services_data = api.get_live_services()
            if services_data.get('status'):
                services = services_data.get('services', [])
                for service in services:
                    service_name = service.get('sid', '')
                    ranges = service.get('ranges', [])
                    
                    # Add service if not exists
                    db.add_service(service_name)
                    
                    # Add ranges for this service
                    for range_str in ranges:
                        # Extract rid from range (remove XXX)
                        rid = range_str.replace('XXX', '')
                        db.add_range(service_name, rid, range_str)
                
                logger.info(f"✅ Updated {len(services)} services")
            
            # Get console data for countries
            console_data = api.get_console()
            if console_data.get('status'):
                hits = console_data.get('hits', [])
                countries = {}
                for hit in hits:
                    # Extract country from hit
                    # This depends on API response structure
                    pass
                
                logger.info(f"✅ Updated console data")
            
            # Update traffic statistics
            db.update_traffic_stats()
            
            logger.info("✅ Auto update completed successfully!")
            
        except Exception as e:
            logger.error(f"❌ Auto update error: {e}")
        
        # Wait 5 minutes before next update
        await asyncio.sleep(300)

# ====================================================
# OTP CHECK SYSTEM
# ====================================================
async def check_otp_loop():
    """Check for pending OTPs every 3 seconds"""
    while True:
        try:
            # Get all pending OTP requests
            pending = db.get_pending_otp_requests()
            
            for request in pending:
                request_id = request.get('request_id')
                number = request.get('number')
                user_id = request.get('user_id')
                
                # Check OTP from API
                otp_data = api.check_otp(number)
                
                if otp_data.get('status'):
                    code = otp_data.get('code')
                    
                    # Update database
                    db.update_otp(request_id, code)
                    
                    # Get user data
                    user = db.get_user(user_id)
                    username = user.get('username', 'User')
                    
                    # Add balance to user
                    otp_rate = db.get_setting('otp_rate', 0.40)
                    db.update_user_balance(user_id, otp_rate)
                    
                    # Get updated balance
                    new_balance = db.get_user_balance(user_id)
                    
                    # Send OTP to user
                    await application.bot.send_message(
                        chat_id=user_id,
                        text=utils.format_otp_received(number, code, otp_rate, new_balance),
                        parse_mode=ParseMode.HTML,
                        reply_markup=utils.get_otp_received_keyboard()
                    )
                    
                    # Forward to OTP group if configured
                    group_id = db.get_setting('otp_group_id', '')
                    if group_id:
                        service = request.get('service', 'Unknown')
                        country = request.get('country', 'Unknown')
                        
                        await application.bot.send_message(
                            chat_id=group_id,
                            text=utils.format_otp_group_forward(
                                number, code, username, service, country
                            ),
                            parse_mode=ParseMode.HTML
                        )
                    
                    # Send notification sound
                    try:
                        await application.bot.send_chat_action(
                            chat_id=user_id,
                            action='typing'
                        )
                    except:
                        pass
                    
                    logger.info(f"✅ OTP delivered to user {user_id}: {code}")
            
        except Exception as e:
            logger.error(f"❌ OTP check loop error: {e}")
        
        # Wait 3 seconds before next check
        await asyncio.sleep(3)

# ====================================================
# CLEANUP SYSTEM (Runs every hour)
# ====================================================
async def cleanup_system():
    """Clean expired OTP requests and old data"""
    while True:
        try:
            # Delete expired OTP requests (older than 24 hours)
            db.delete_expired_otp_requests()
            
            # Clean old logs
            db.clean_old_logs()
            
            logger.info("✅ Cleanup completed successfully!")
            
        except Exception as e:
            logger.error(f"❌ Cleanup error: {e}")
        
        # Wait 1 hour
        await asyncio.sleep(3600)

# ====================================================
# STARTUP FUNCTION
# ====================================================
async def startup():
    """Run startup tasks"""
    logger.info("🦄 Infinity X Number Bot Starting...")
    
    # Set bot commands
    await set_bot_commands()
    
    # Initialize database indexes
    db.create_indexes()
    
    # Check API connection
    if api.check_connection():
        logger.info("✅ API connection verified!")
    else:
        logger.warning("⚠️ API connection failed! Check your API key.")
    
    # Start background tasks
    asyncio.create_task(auto_update())
    asyncio.create_task(check_otp_loop())
    asyncio.create_task(cleanup_system())
    
    logger.info("✅ All background tasks started!")
    logger.info("🚀 Bot is ready to serve!")

# ====================================================
# WEBHOOK ROUTES (Flask)
# ====================================================
@app.route('/', methods=['GET'])
def home():
    """Health check endpoint"""
    return jsonify({
        'status': 'ok',
        'bot': 'Infinity X Number Bot',
        'version': '1.0.0',
        'timestamp': datetime.now().isoformat()
    })

@app.route(f'/{BOT_TOKEN}', methods=['POST'])
async def webhook():
    """Handle incoming webhook updates"""
    try:
        # Get update data
        data = request.get_json()
        
        # Create update object
        update = Update.de_json(data, application.bot)
        
        # Process update
        await application.process_update(update)
        
        return 'ok', 200
    except Exception as e:
        logger.error(f"❌ Webhook error: {e}")
        return 'error', 500

@app.route('/set_webhook', methods=['GET'])
def set_webhook():
    """Set webhook URL"""
    if not WEBHOOK_URL:
        return jsonify({'error': 'WEBHOOK_URL not configured'}), 400
    
    webhook_url = f"{WEBHOOK_URL}/{BOT_TOKEN}"
    
    try:
        result = application.bot.set_webhook(webhook_url)
        if result:
            return jsonify({
                'status': 'success',
                'webhook_url': webhook_url,
                'message': 'Webhook set successfully!'
            })
        else:
            return jsonify({'error': 'Failed to set webhook'}), 500
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/delete_webhook', methods=['GET'])
def delete_webhook():
    """Delete webhook (for testing with polling)"""
    try:
        result = application.bot.delete_webhook()
        if result:
            return jsonify({
                'status': 'success',
                'message': 'Webhook deleted successfully!'
            })
        else:
            return jsonify({'error': 'Failed to delete webhook'}), 500
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# ====================================================
# MAIN FUNCTION
# ====================================================
def main():
    """Main entry point"""
    logger.info("🦄 Starting Infinity X Number Bot...")
    
    # Run startup tasks
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    loop.run_until_complete(startup())
    
    # Start Flask app
    logger.info(f"🚀 Starting Flask server on port {PORT}...")
    app.run(host='0.0.0.0', port=PORT)

# ====================================================
# FOR RENDER (Gunicorn)
# ====================================================
# When running on Render, Gunicorn will use this app
# The webhook will be set automatically

# ====================================================
# ENTRY POINT
# ====================================================
if __name__ == '__main__':
    main()
else:
    # For Gunicorn, we need to set up the application
    # This will be used by Render
    pass

# ====================================================
# END OF FILE
# 🦄 Infinity X Number Bot - main.py
# ====================================================
