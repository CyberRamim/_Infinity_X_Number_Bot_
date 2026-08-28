"""
⚙️ Configuration File - Complete Version
ফিচার: সব এনভায়রনমেন্ট ভেরিয়েবল লোড, ডিফল্ট ভ্যালু, টাইপ কনভার্সন
"""

import os
import logging
from dotenv import load_dotenv
from pathlib import Path

# ============================================
# 🔧 Load Environment Variables
# ============================================
load_dotenv()

# ============================================
# 📊 Logger Setup
# ============================================
logger = logging.getLogger(__name__)

# ============================================
# 🗂️ Base Directory
# ============================================
BASE_DIR = Path(__file__).resolve().parent.parent

# ============================================
# 🤖 BOT CONFIGURATION
# ============================================
BOT_TOKEN = os.getenv("BOT_TOKEN")
BOT_USERNAME = os.getenv("BOT_USERNAME", "Infinity_X_Number_Bot")
OWNER_ID = int(os.getenv("OWNER_ID", 0))

# ============================================
# 🗄️ DATABASE CONFIGURATION
# ============================================
MONGO_URI = os.getenv("MONGO_URI")
DB_NAME = os.getenv("DB_NAME", "number_bot")

# ============================================
# 🌐 PROVIDER CONFIGURATION
# ============================================
VOLTX_TOKEN = os.getenv("VOLTX_TOKEN")
IVSMS_URL = os.getenv("IVSMS_URL", "https://api.ivsms.net/v1")
VOLTX_API_URL = os.getenv("VOLTX_API_URL", "https://api.voltxsms.com/v1")
VOLTX_DEFAULT_RANGE = os.getenv("VOLTX_DEFAULT_RANGE", "27274XXX")

# ============================================
# 📊 LOGGING
# ============================================
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
LOG_FILE = os.getenv("LOG_FILE", "logs/bot.log")
LOG_FORMAT = os.getenv("LOG_FORMAT", "%(asctime)s - %(name)s - %(levelname)s - %(message)s")

# ============================================
# 💰 CURRENCY SETTINGS
# ============================================
USD_TO_BDT = int(os.getenv("USD_TO_BDT", 120))
USER_COMMISSION = float(os.getenv("USER_COMMISSION", 0.40))
MIN_WITHDRAW = float(os.getenv("MIN_WITHDRAW", 0.50))
MAX_WITHDRAW = float(os.getenv("MAX_WITHDRAW", 10.00))

# ============================================
# 🎁 REFERRAL SETTINGS
# ============================================
REFERRAL_REWARD = float(os.getenv("REFERRAL_REWARD", 0.50))
REFERRAL_BONUS = float(os.getenv("REFERRAL_BONUS", 0.02))

# ============================================
# 📲 NUMBER SETTINGS
# ============================================
DEFAULT_QUANTITY = int(os.getenv("DEFAULT_QUANTITY", 3))
COOLDOWN = int(os.getenv("COOLDOWN", 2))
NUMBER_EXPIRY = int(os.getenv("NUMBER_EXPIRY", 30))  # minutes

# ============================================
# 📢 FORCE JOIN SETTINGS
# ============================================
FORCE_JOIN = os.getenv("FORCE_JOIN", "false").lower() == "true"

# ============================================
# 🛠 MAINTENANCE MODE
# ============================================
MAINTENANCE = os.getenv("MAINTENANCE", "false").lower() == "true"

# ============================================
# 🌍 COUNTRY MANAGEMENT
# ============================================
DEFAULT_COUNTRY = os.getenv("DEFAULT_COUNTRY", "BD")

# ============================================
# 📤 GROUP FORWARD SETTINGS
# ============================================
OTP_GROUP_ID = os.getenv("OTP_GROUP_ID")
MAIN_CHANNEL_LINK = os.getenv("MAIN_CHANNEL_LINK")
METHOD_GROUP_LINK = os.getenv("METHOD_GROUP_LINK")

# ============================================
# 📝 MESSAGE SETTINGS
# ============================================
MSG_WELCOME = os.getenv("MSG_WELCOME", "👋 Welcome {first_name}! 🎉 You got $0.02 bonus!")
MSG_FORCE_JOIN = os.getenv("MSG_FORCE_JOIN", "📢 Please join our channel first!")
MSG_MAINTENANCE = os.getenv("MSG_MAINTENANCE", "🛠 Bot is under maintenance. Please try again later.")
MSG_WITHDRAW_SUBMITTED = os.getenv("MSG_WITHDRAW_SUBMITTED", "✅ Withdraw request submitted successfully!")
MSG_WITHDRAW_APPROVED = os.getenv("MSG_WITHDRAW_APPROVED", "✅ Your withdrawal has been approved!")
MSG_WITHDRAW_REJECTED = os.getenv("MSG_WITHDRAW_REJECTED", "❌ Your withdrawal has been rejected. Balance refunded.")
MSG_NO_AVAILABILITY = os.getenv("MSG_NO_AVAILABILITY", "❌ No numbers available for this service/country.")

# ============================================
# ⚙️ ADMIN PANEL SETTINGS
# ============================================
ADMIN_IDS = os.getenv("ADMIN_IDS", "")
ADMIN_LIST = [int(x.strip()) for x in ADMIN_IDS.split(",") if x.strip()]

# ============================================
# 🔐 SECURITY SETTINGS
# ============================================
RATE_LIMIT = int(os.getenv("RATE_LIMIT", 30))
SESSION_TIMEOUT = int(os.getenv("SESSION_TIMEOUT", 300))

# ============================================
# 🧪 DEVELOPMENT SETTINGS
# ============================================
DEBUG = os.getenv("DEBUG", "false").lower() == "true"
TEST_MODE = os.getenv("TEST_MODE", "false").lower() == "true"

# ============================================
# ⏳ API TIMEOUTS
# ============================================
API_TIMEOUT = int(os.getenv("API_TIMEOUT", 30))
API_RETRY_COUNT = int(os.getenv("API_RETRY_COUNT", 3))

# ============================================
# 🚀 DEPLOYMENT SETTINGS
# ============================================
PORT = int(os.getenv("PORT", 8000))
HOST = os.getenv("HOST", "0.0.0.0")

# ============================================
# 📁 FILE PATHS
# ============================================
DATA_DIR = BASE_DIR / "data"
LOGS_DIR = BASE_DIR / "logs"
BACKUP_DIR = BASE_DIR / "backups"
UPLOAD_DIR = BASE_DIR / "uploads"

# ============================================
# 🏗️ CREATE DIRECTORIES
# ============================================
for dir_path in [DATA_DIR, LOGS_DIR, BACKUP_DIR, UPLOAD_DIR]:
    dir_path.mkdir(parents=True, exist_ok=True)

# ============================================
# ✅ CONFIGURATION CHECK
# ============================================
def check_config():
    """সব কনফিগ ভেরিয়েবল চেক করা"""
    errors = []
    
    if not BOT_TOKEN:
        errors.append("❌ BOT_TOKEN is not set in .env file!")
    if not MONGO_URI:
        errors.append("❌ MONGO_URI is not set in .env file!")
    if not OWNER_ID:
        errors.append("❌ OWNER_ID is not set in .env file!")
    
    if errors:
        for error in errors:
            logger.error(error)
        raise ValueError("\n".join(errors))
    
    logger.info("✅ All configuration variables are set correctly!")

# ============================================
# 📊 CONFIG SUMMARY
# ============================================
def get_config_summary():
    """কনফিগের সারাংশ"""
    return {
        "bot_username": BOT_USERNAME,
        "owner_id": OWNER_ID,
        "db_name": DB_NAME,
        "log_level": LOG_LEVEL,
        "usd_to_bdt": USD_TO_BDT,
        "user_commission": USER_COMMISSION,
        "min_withdraw": MIN_WITHDRAW,
        "default_quantity": DEFAULT_QUANTITY,
        "cooldown": COOLDOWN,
        "force_join": FORCE_JOIN,
        "maintenance": MAINTENANCE,
        "debug": DEBUG,
        "test_mode": TEST_MODE,
        "port": PORT
    }

# ============================================
# 🔧 CALL CHECK ON IMPORT
# ============================================
try:
    check_config()
except Exception as e:
    logger.error(f"❌ Configuration error: {e}")
    raise
