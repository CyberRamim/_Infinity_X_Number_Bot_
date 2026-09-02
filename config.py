import os
import sys
import logging
from dotenv import load_dotenv

# ====================================================
# LOAD ENVIRONMENT VARIABLES
# ====================================================
load_dotenv()

# ====================================================
# LOGGING CONFIGURATION ENGINE
# ====================================================
LOG_LEVEL_STR = os.getenv("LOG_LEVEL", "INFO").upper()
LOG_LEVEL_MAP = {
    "DEBUG": logging.DEBUG,
    "INFO": logging.INFO,
    "WARNING": logging.WARNING,
    "ERROR": logging.ERROR,
    "CRITICAL": logging.CRITICAL
}
LOG_LEVEL = LOG_LEVEL_MAP.get(LOG_LEVEL_STR, logging.INFO)

logging.basicConfig(
    format="%(asctime)s - [%(levelname)s] - %(name)s - %(message)s",
    level=LOG_LEVEL
)
logger = logging.getLogger("InfinityXBotConfig")

# ====================================================
# BOT BASIC IDENTITY CONFIGURATION
# ====================================================
BOT_TOKEN = os.getenv("BOT_TOKEN", "8845004776:AAE-_3d-CPeCV20lvzuiAnOYAeYclBVZhlg")
BOT_NAME = os.getenv("BOT_NAME", "Infinity X Number Bot")
BOT_USERNAME = os.getenv("BOT_USERNAME", "@Infinity_X_Number_Bot")

if not BOT_TOKEN:
    logger.critical("CRITICAL: BOT_TOKEN is missing from environment variables!")
    sys.exit(1)

# ====================================================
# WEB SERVER & RENDER HOSTING CONFIGURATION
# ====================================================
PORT = int(os.getenv("PORT", 8080))
WEBHOOK_URL = os.getenv("WEBHOOK_URL", "https://your-bot.onrender.com")

# ====================================================
# ADMINS CONFIGURATION
# ====================================================
RAW_ADMIN_IDS = os.getenv("ADMIN_IDS", "5124171378")
ADMIN_IDS = []
for aid in RAW_ADMIN_IDS.split(","):
    aid_clean = aid.strip()
    if aid_clean.isdigit():
        ADMIN_IDS.append(int(aid_clean))

# ====================================================
# CHANNELS & GROUPS CONFIGURATION
# ====================================================
CHANNEL_ID = os.getenv("CHANNEL_ID", "-1004333910557")
CHANNEL_LINK = os.getenv("CHANNEL_LINK", "https://t.me/infinity_x_earning")
CHANNEL_NAME = os.getenv("CHANNEL_NAME", "𝐈𝐧𝐟𝐢𝐧𝐢𝐭𝐲 ✘ 𝐄𝐚𝐫𝐧𝐢𝐧𝐠")

OTP_GROUP_ID = os.getenv("OTP_GROUP_ID", "-1004368890356")
OTP_GROUP_LINK = os.getenv("OTP_GROUP_LINK", "https://t.me/your_otp_group")

# ====================================================
# MONGO DATABASE CONFIGURATION
# ====================================================
MONGODB_URI = os.getenv("MONGODB_URI", "mongodb+srv://ramimislam2006_db_user:7JTBey7qesc87pRT@cluster0.c9gi4hm.mongodb.net/")
DATABASE_NAME = os.getenv("DATABASE_NAME", "telegram_otp_bot")

# Database Collection Names
USERS_COLLECTION = "users"
WITHDRAWS_COLLECTION = "withdraws"
SETTINGS_COLLECTION = "settings"
SERVICES_COLLECTION = "services"
COUNTRIES_COLLECTION = "countries"
RANGES_COLLECTION = "ranges"
OTP_LOGS_COLLECTION = "otp_logs"

# ====================================================
# VOLTXSMS API CONFIGURATION
# ====================================================
API_KEY = os.getenv("API_KEY", "M70RDB9196H")
API_URL = os.getenv("API_URL", "https://api.2oo9.cloud/MXS47FLFX0U/tnevs/@public/api")
API_TIMEOUT = int(os.getenv("API_TIMEOUT", 30))

# API Endpoints Map
ENDPOINT_GET_SERVICES = f"{API_URL}/getServices"
ENDPOINT_GET_COUNTRIES = f"{API_URL}/getCountries"
ENDPOINT_GET_NUMBER = f"{API_URL}/getNumber"
ENDPOINT_GET_OTP = f"{API_URL}/getOtp"
ENDPOINT_CANCEL_NUMBER = f"{API_URL}/cancelNumber"
ENDPOINT_LIVE_STREAM = f"{API_URL}/liveConsole"

# ====================================================
# ECONOMICS & LIMITS CONFIGURATION
# ====================================================
OTP_RATE = float(os.getenv("OTP_RATE", 0.40))
MIN_WITHDRAW = float(os.getenv("MIN_WITHDRAW", 50.00))
COOLDOWN_SECONDS = int(os.getenv("COOLDOWN_SECONDS", 3))

# Security Limits
MAX_OTP_PER_USER = int(os.getenv("MAX_OTP_PER_USER", 1000))
MAX_WITHDRAW_PER_DAY = int(os.getenv("MAX_WITHDRAW_PER_DAY", 3))

# ====================================================
# AUTOMATION TIMERS & INTERVALS
# ====================================================
AUTO_UPDATE_INTERVAL = int(os.getenv("AUTO_UPDATE_INTERVAL", 300))
OTP_CHECK_INTERVAL = int(os.getenv("OTP_CHECK_INTERVAL", 3))
CLEANUP_INTERVAL = int(os.getenv("CLEANUP_INTERVAL", 3600))
GLOBAL_STREAM_INTERVAL = 5  # Seconds for checking live console OTP

# ====================================================
# DYNAMIC SYSTEM FEATURE FLAGS
# ====================================================
MAINTENANCE_MODE = os.getenv("MAINTENANCE_MODE", "false").lower() == "true"
AUTO_ADD_COUNTRIES = os.getenv("AUTO_ADD_COUNTRIES", "true").lower() == "true"
AUTO_ADD_SERVICES = os.getenv("AUTO_ADD_SERVICES", "true").lower() == "true"
AUTO_ADD_RANGES = os.getenv("AUTO_ADD_RANGES", "true").lower() == "true"

# ====================================================
# EMOJI DICTIONARY & BRANDING STYLES
# ====================================================
UNICORN_EMOJI = os.getenv("UNICORN_EMOJI", "🦄")
MAIN_EMOJI = os.getenv("MAIN_EMOJI", "🔥")
SUCCESS_EMOJI = os.getenv("SUCCESS_EMOJI", "✅")
ERROR_EMOJI = os.getenv("ERROR_EMOJI", "❌")
WARNING_EMOJI = os.getenv("WARNING_EMOJI", "⚠️")
MONEY_EMOJI = os.getenv("MONEY_EMOJI", "💰")
PHONE_EMOJI = os.getenv("PHONE_EMOJI", "📱")
KEY_EMOJI = os.getenv("KEY_EMOJI", "🔑")
BACK_EMOJI = os.getenv("BACK_EMOJI", "🔙")
MENU_EMOJI = os.getenv("MENU_EMOJI", "📋")
ADMIN_EMOJI = os.getenv("ADMIN_EMOJI", "🔐")
USER_EMOJI = os.getenv("USER_EMOJI", "👤")
TIME_EMOJI = os.getenv("TIME_EMOJI", "🕐")
SETTINGS_EMOJI = os.getenv("SETTINGS_EMOJI", "⚙️")
BROADCAST_EMOJI = os.getenv("BROADCAST_EMOJI", "📢")
MAINTENANCE_EMOJI = os.getenv("MAINTENANCE_EMOJI", "🔧")
WITHDRAW_EMOJI = os.getenv("WITHDRAW_EMOJI", "💳")
SUPPORT_EMOJI = os.getenv("SUPPORT_EMOJI", "🆘")
STATUS_EMOJI = os.getenv("STATUS_EMOJI", "📊")
SERVICE_EMOJI = os.getenv("SERVICE_EMOJI", "📋")
COUNTRY_EMOJI = os.getenv("COUNTRY_EMOJI", "🌍")
RANGE_EMOJI = os.getenv("RANGE_EMOJI", "📎")
LOADING_EMOJI = os.getenv("LOADING_EMOJI", "⏳")
REFRESH_EMOJI = os.getenv("REFRESH_EMOJI", "🔄")
LOCK_EMOJI = os.getenv("LOCK_EMOJI", "🔒")
UNLOCK_EMOJI = os.getenv("UNLOCK_EMOJI", "🔓")
STAR_EMOJI = os.getenv("STAR_EMOJI", "⭐")
CROWN_EMOJI = os.getenv("CROWN_EMOJI", "👑")
ROCKET_EMOJI = os.getenv("ROCKET_EMOJI", "🚀")
BELL_EMOJI = os.getenv("BELL_EMOJI", "🔔")
GIFT_EMOJI = os.getenv("GIFT_EMOJI", "🎁")
TROPHY_EMOJI = os.getenv("TROPHY_EMOJI", "🏆")
MEDAL_EMOJI = os.getenv("MEDAL_EMOJI", "🏅")

# Special Sounds & Animations Text Helpers
SOUND_BELL = "🔔"
UNICORN_PREFIX = f"{UNICORN_EMOJI} —͟͟͞͞𖣘"
DIVIDER_LINE = "━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
SMALL_DIVIDER = "━━━━━━━━━━━━━━━━━━━━"

# Dynamic Flag Emoji Mapper Dictionary (Fallback Support)
FLAG_MAP = {
    "BD": "🇧🇩", "BANGLADESH": "🇧🇩",
    "MN": "🇲🇳", "MONGOLIA": "🇲🇳",
    "MG": "🇲🇬", "MADAGASCAR": "🇲🇬",
    "NP": "🇳🇵", "NEPAL": "🇳🇵",
    "LK": "🇱🇰", "SRI LANKA": "🇱🇰",
    "IN": "🇮🇳", "INDIA": "🇮🇳",
    "PK": "🇵🇰", "PAKISTAN": "🇵🇰",
    "ID": "🇮🇩", "INDONESIA": "🇮🇩",
    "PH": "🇵🇭", "PHILIPPINES": "🇵🇭",
    "VN": "🇻🇳", "VIETNAM": "🇻🇳",
    "MY": "🇲🇾", "MALAYSIA": "🇲🇾",
    "TH": "🇹🇭", "THAILAND": "🇹🇭",
    "RU": "🇷🇺", "RUSSIA": "🇷🇺",
    "US": "🇺🇸", "USA": "🇺🇸",
    "UK": "🇬🇧", "UNITED KINGDOM": "🇬🇧",
    "CA": "🇨🇦", "CANADA": "🇨🇦",
    "BR": "🇧🇷", "BRAZIL": "🇧🇷",
    "NG": "🇳🇬", "NIGERIA": "🇳🇬",
    "ZA": "🇿🇦", "SOUTH AFRICA": "🇿🇦",
    "EG": "🇪🇬", "EGYPT": "🇪🇬",
    "KE": "🇰🇪", "KENYA": "🇰🇪",
    "GH": "🇬🇭", "GHANA": "🇬🇭",
    "TZ": "🇹🇿", "TANZANIA": "🇹🇿",
    "UG": "🇺🇬", "UGANDA": "🇺🇬",
    "MA": "🇲🇦", "MOROCCO": "🇲🇦",
    "DZ": "🇩🇿", "ALGERIA": "🇩🇿",
    "TN": "🇹🇳", "TUNISIA": "🇹🇳",
    "SD": "🇸🇩", "SUDAN": "🇸🇩",
    "ET": "🇪🇹", "ETHIOPIA": "🇪🇹",
    "CN": "🇨🇳", "CHINA": "🇨🇳",
    "JP": "🇯🇵", "JAPAN": "🇯🇵",
    "KR": "🇰🇷", "KOREA": "🇰🇷",
    "TW": "🇹🇼", "TAIWAN": "🇹🇼",
    "HK": "🇭🇰", "HONG KONG": "🇭🇰",
    "SG": "🇸🇬", "SINGAPORE": "🇸🇬",
    "AE": "🇦🇪", "UAE": "🇦🇪",
    "SA": "🇸🇦", "SAUDI ARABIA": "🇸🇦",
    "KW": "🇰🇼", "KUWAIT": "🇰🇼",
    "QA": "🇶🇦", "QATAR": "🇶🇦",
    "OM": "🇴🇲", "OMAN": "🇴🇲",
    "BH": "🇧🇭", "BAHRAIN": "🇧🇭",
    "JO": "🇯🇴", "JORDAN": "🇯🇴",
    "LB": "🇱🇧", "LEBANON": "🇱🇧",
    "IQ": "🇮🇶", "IRAQ": "🇮🇶",
    "TR": "🇹🇷", "TURKEY": "🇹🇷",
    "IL": "🇮🇱", "ISRAEL": "🇮🇱",
    "GE": "🇬🇪", "GEORGIA": "🇬🇪",
    "AM": "🇦🇲", "ARMENIA": "🇦🇲",
    "AZ": "🇦🇿", "AZERBAIJAN": "🇦🇿",
    "KZ": "🇰🇿", "KAZAKHSTAN": "🇰🇿",
    "UZ": "🇺🇿", "UZBEKISTAN": "🇺🇿",
    "KG": "🇰🇬", "KYRGYZSTAN": "🇰🇬",
    "TJ": "🇹🇯", "TAJIKISTAN": "🇹🇯",
    "TM": "🇹🇲", "TURKMENISTAN": "🇹🇲",
    "UA": "🇺🇦", "UKRAINE": "🇺🇦",
    "BY": "🇧🇾", "BELARUS": "🇧🇾",
    "MD": "🇲🇩", "MOLDOVA": "🇲🇩",
    "RO": "🇷🇴", "ROMANIA": "🇷🇴",
    "BG": "🇧🇬", "BULGARIA": "🇧🇬",
    "GR": "🇬🇷", "GREECE": "🇬🇷",
    "PL": "🇵🇱", "POLAND": "🇵🇱",
    "CZ": "🇨🇿", "CZECHIA": "🇨🇿",
    "SK": "🇸🇰", "SLOVAKIA": "🇸🇰",
    "HU": "🇭🇺", "HUNGARY": "🇭🇺",
    "AT": "🇦🇹", "AUSTRIA": "🇦🇹",
    "DE": "🇩🇪", "GERMANY": "🇩🇪",
    "FR": "🇫🇷", "FRANCE": "🇫🇷",
    "NL": "🇳🇱", "NETHERLANDS": "🇳🇱",
    "BE": "🇧🇪", "BELGIUM": "🇧🇪",
    "CH": "🇨🇭", "SWITZERLAND": "🇨🇭",
    "IT": "🇮🇹", "ITALY": "🇮🇹",
    "ES": "🇪🇸", "SPAIN": "🇪🇸",
    "PT": "🇵🇹", "PORTUGAL": "🇵🇹",
    "SE": "🇸🇪", "SWEDEN": "🇸🇪",
    "NO": "🇳🇴", "NORWAY": "🇳🇴",
    "FI": "🇫🇮", "FINLAND": "🇫🇮",
    "DK": "🇩🇰", "DENMARK": "🇩🇰",
    "IE": "🇮🇪", "IRELAND": "🇮🇪",
    "AU": "🇦🇺", "AUSTRALIA": "🇦🇺",
    "NZ": "🇳🇿", "NEW ZEALAND": "🇳🇿",
    "MX": "🇲🇽", "MEXICO": "🇲🇽",
    "AR": "🇦🇷", "ARGENTINA": "🇦🇷",
    "CL": "🇨🇱", "CHILE": "🇨🇱",
    "CO": "🇨🇴", "COLOMBIA": "🇨🇴",
    "PE": "🇵🇪", "PERU": "🇵🇪",
    "VE": "🇻🇪", "VENEZUELA": "🇻🇪",
    "EC": "🇪🇨", "ECUADOR": "🇪🇨",
    "BO": "🇧🇴", "BOLIVIA": "🇧🇴",
    "PY": "🇵🇾", "PARAGUAY": "🇵🇾",
    "UY": "🇺🇾", "URUGUAY": "🇺🇾"
}

# Helper function to get Flag Emoji by Code/Name
def get_country_flag(country_input: str) -> str:
    if not country_input:
        return "🌐"
    clean_input = str(country_input).strip().upper()
    return FLAG_MAP.get(clean_input, "🌐")

# ====================================================
# END OF CONFIG.PY FILE
# 🦄 Infinity X Number Bot Config Loaded Successfully
# ====================================================
