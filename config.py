import os
import sys
import logging
from typing import Dict, Any, List, Optional

# Setup high-verbosity logging for configuration verification
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - [%(levelname)s] - %(name)s - %(message)s"
)
logger = logging.getLogger("ConfigEngine")

class Config:
    """
    =============================================================================
    🚀 MASTER CENTRAL CONFIGURATION ENGINE (VoltxSMS & Premium Engine Integrated)
    Telegram OTP Bot Engine Fully Optimized for Render, GitHub Actions & Docker.
    =============================================================================
    """

    # ---------------------------------------------------------------------------
    # 🤖 TELEGRAM BOT CORE API SETTINGS
    # ---------------------------------------------------------------------------
    BOT_TOKEN: str = os.getenv("BOT_TOKEN", "8845004776:AAGY1mKZaemQ2mzwYJRqm-jENpHBNwUfYMY")
    BOT_USERNAME: str = os.getenv("BOT_USERNAME", "@Infinity_X_Number_Bot")
    
    try:
        API_ID: int = int(os.getenv("API_ID", "1234567"))
    except ValueError:
        API_ID = 1234567

    API_HASH: str = os.getenv("API_HASH", "YOUR_API_HASH_HERE")
    
    # Primary Admin Telegram User ID(s)
    RAW_ADMIN_IDS: str = os.getenv("ADMIN_IDS", "5124171378")
    ADMIN_IDS: List[int] = []
    for uid in RAW_ADMIN_IDS.split(","):
        clean_uid = uid.strip()
        if clean_uid.isdigit():
            ADMIN_IDS.append(int(clean_uid))
            
    if not ADMIN_IDS:
        ADMIN_IDS = [5124171378]

    # Server Port for Render Health Check
    PORT: int = int(os.getenv("PORT", "8080"))

    # Default Handles & Channel Credentials
    DEFAULT_SUPPORT_BOT: str = os.getenv("SUPPORT_BOT", "@Infinity_X_Support_Bot")
    DEFAULT_OTP_GROUP_LINK: str = os.getenv("OTP_GROUP_LINK", "https://t.me/your_otp_group")
    DEFAULT_MAIN_CHANNEL: str = os.getenv("MAIN_CHANNEL", "https://t.me/your_main_channel")
    DEFAULT_FORCE_JOIN_CHANNEL: str = os.getenv("FORCE_JOIN_CHANNEL", "https://t.me/your_main_channel")

    # ---------------------------------------------------------------------------
    # 🗄️ DATABASE & JSON STORAGE ARCHITECTURE
    # ---------------------------------------------------------------------------
    PERSISTENT_DATA_PATH: str = os.getenv("PERSISTENT_PATH", "./")
    DB_NAME: str = os.getenv("DB_NAME", "bot_database.db")
    DB_PATH: str = os.path.join(PERSISTENT_DATA_PATH, DB_NAME)
    MONGO_URI: str = os.getenv("MONGO_URI", f"sqlite:///{DB_PATH}")
    USE_SQLITE: bool = True
    DB_POOL_SIZE: int = 50

    # JSON Database File Mapping
    USERS_JSON: str = os.path.join(PERSISTENT_DATA_PATH, "users.json")
    PAID_SMS_JSON: str = os.path.join(PERSISTENT_DATA_PATH, "paid_sms.json")
    WITHDRAW_JSON: str = os.path.join(PERSISTENT_DATA_PATH, "withdraw_requests.json")
    DATARANGE_JSON: str = os.path.join(PERSISTENT_DATA_PATH, "datarange.json")
    BANNED_JSON: str = os.path.join(PERSISTENT_DATA_PATH, "banned_users.json")
    STATS_JSON: str = os.path.join(PERSISTENT_DATA_PATH, "user_stats.json")

    # ---------------------------------------------------------------------------
    # 🌐 VOLTXSMS DUAL-TOKEN & BEARER AUTH INTEGRATION
    # ---------------------------------------------------------------------------
    VOLTXSMS_M_TOKEN: str = os.getenv("VOLTXSMS_M_TOKEN", "YOUR_VOLTXSMS_BEARER_TOKEN")
    DEFAULT_VOLTX_TOKEN: str = VOLTXSMS_M_TOKEN
    VOLTXSMS_BASE_URL: str = os.getenv("VOLTXSMS_BASE_URL", "https://voltxsms.com/api")
    
    # VoltxSMS Standard Endpoints
    VOLTXSMS_GET_NUM_URL: str = f"{VOLTXSMS_BASE_URL}/get_number"
    VOLTXSMS_GET_OTP_URL: str = f"{VOLTXSMS_BASE_URL}/get_otp"
    VOLTXSMS_CANCEL_URL: str = f"{VOLTXSMS_BASE_URL}/cancel_number"
    VOLTXSMS_BALANCE_URL: str = f"{VOLTXSMS_BASE_URL}/user/balance"
    VOLTXSMS_SERVICES_URL: str = f"{VOLTXSMS_BASE_URL}/services"

    @classmethod
    def get_voltx_headers(cls, token: Optional[str] = None) -> Dict[str, str]:
        """ Standard Bearer Token Header Generator for VoltxSMS API """
        auth_token = token if token else cls.VOLTXSMS_M_TOKEN
        return {
            "Authorization": f"Bearer {auth_token}",
            "Accept": "application/json",
            "Content-Type": "application/json"
        }

    # ---------------------------------------------------------------------------
    # ⚡ HIGH-PERFORMANCE WORKER & MONITORING ENGINE (premium.py Settings)
    # ---------------------------------------------------------------------------
    MONITOR_INTERVAL_SECONDS: float = 1.5  # 1.5s Ultra-Fast OTP Loop
    STOCK_REFRESH_INTERVAL_SECONDS: int = 25  # 25s Stock Sync Loop
    WORKER_CONCURRENCY_LIMIT: int = 20  # 20 Parallel Async Workers

    # ---------------------------------------------------------------------------
    # 💰 FINANCIAL, CURRENCY & REWARD SYSTEM (BDT ৳)
    # ---------------------------------------------------------------------------
    DEFAULT_USD_TO_BDT: float = float(os.getenv("USD_TO_BDT", "120.0"))
    DEFAULT_USER_OTP_REWARD: float = float(os.getenv("USER_OTP_REWARD", "0.200"))
    DEFAULT_JOINING_BONUS: float = float(os.getenv("JOINING_BONUS", "0.000"))
    REFERRAL_REWARD_AMOUNT: float = float(os.getenv("REFERRAL_REWARD", "5.00"))
    MIN_WITHDRAWAL_AMOUNT: float = float(os.getenv("MIN_WITHDRAW", "40.000"))
    MAX_RANGES_PER_COUNTRY: int = int(os.getenv("MAX_RANGES_PER_COUNTRY", "15"))

    # ---------------------------------------------------------------------------
    # ⏱️ 2FA TOTP & OTP TIMEOUT SETTINGS
    # ---------------------------------------------------------------------------
    DEFAULT_2FA_EXPIRY_SECONDS: int = 30
    COUNTDOWN_INTERVAL_SECONDS: int = 5
    OTP_WAIT_TIMEOUT: int = int(os.getenv("OTP_TIMEOUT", "300"))  # 5 Minutes

    # ---------------------------------------------------------------------------
    # 🔊 AUDIO & NOTIFICATION MEDIA URLs
    # ---------------------------------------------------------------------------
    SOUND_NOTIFICATIONS_ENABLED: bool = True
    SOUND_NUMBER_ASSIGNED: str = os.getenv("SOUND_NUM_ASSIGNED", "https://cdn.example.com/audio/assigned.mp3")
    SOUND_OTP_RECEIVED: str = os.getenv("SOUND_OTP_REC", "https://cdn.example.com/audio/otp_success.mp3")
    SOUND_WITHDRAW_SUCCESS: str = os.getenv("SOUND_WITHDRAW", "https://cdn.example.com/audio/withdraw.mp3")

    # ---------------------------------------------------------------------------
    # 🔘 SYSTEM TOGGLES & GLOBAL SWITCHES
    # ---------------------------------------------------------------------------
    SYSTEM_TOGGLES: Dict[str, bool] = {
        "FORCE_JOIN": True,             # Enforce mandatory channel verification
        "SOUND_EFFECTS": True,          # Event audio playback trigger
        "MAINTENANCE_MODE": False,      # Global emergency maintenance mode
        "FREE_NUMBERS_ACTIVE": True,    # Free number distribution toggle
        "WITHDRAWALS_ACTIVE": True,     # User withdrawal requests toggle
        "AUTO_REFUND_TIMEOUT": True     # Auto cancel & refund logic
    }

    # ---------------------------------------------------------------------------
    # 🌍 DEFAULT COUNTRIES & SUPPORTED SERVICES
    # ---------------------------------------------------------------------------
    DEFAULT_COUNTRIES: List[Dict[str, Any]] = [
        {"name": "Bangladesh", "code": "BD", "flag": "🇧🇩", "reward": 0.200, "status": True},
        {"name": "Cameroon", "code": "CM", "flag": "🇨🇲", "reward": 0.200, "status": True},
        {"name": "Zimbabwe", "code": "ZW", "flag": "🇿🇼", "reward": 0.200, "status": True},
        {"name": "Lebanon", "code": "LB", "flag": "🇱🇧", "reward": 0.200, "status": True},
        {"name": "Nepal", "code": "NP", "flag": "🇳🇵", "reward": 0.100, "status": True},
        {"name": "Uzbekistan", "code": "UZ", "flag": "🇺🇿", "reward": 0.250, "status": True},
        {"name": "United States", "code": "US", "flag": "🇺🇸", "reward": 0.300, "status": True},
    ]

    DEFAULT_SERVICES: List[Dict[str, Any]] = [
        {"name": "Facebook", "key": "fb", "icon": "📘", "status": True},
        {"name": "WhatsApp", "key": "wa", "icon": "🟢", "status": True},
        {"name": "Telegram", "key": "tg", "icon": "✈️", "status": True},
        {"name": "Instagram", "key": "ig", "icon": "📷", "status": True},
        {"name": "IMO", "key": "imo", "icon": "💬", "status": True},
    ]

    # Dynamic Force Join Channel Configuration
    DEFAULT_FORCE_JOIN_CHANNELS: List[Dict[str, Any]] = [
        {
            "channel_id": -1001234567890,
            "channel_url": DEFAULT_MAIN_CHANNEL,
            "channel_name": "Official Channel"
        }
    ]

    # ---------------------------------------------------------------------------
    # 🎨 UI & DYNAMIC ANIMATED TEXT TEMPLATES (Clean Normal Emojis)
    # ---------------------------------------------------------------------------
    WELCOME_TEXT_TEMPLATE: str = (
        "⚡ **Welcome to OTP Automation Engine** ⚡\n\n"
        "👋 Hello <b>{user_name}</b>!\n\n"
        "Use the dashboard below to request numbers, monitor OTPs, and manage your balance."
    )

    ACCOUNT_TEXT_TEMPLATE: str = (
        "💼 <b>My Wallet & Account Summary</b>\n\n"
        "🆔 <b>User ID:</b> <code>{user_id}</code>\n"
        "👤 <b>Name:</b> {user_name}\n"
        "🕐 <b>Joined:</b> {joined_date}\n\n"
        "💰 <b>Current Balance:</b> ৳ <code>{balance:.3f}</code>\n"
        "👥 <b>Total Referrals:</b> <code>{ref_count}</code>\n"
        "🎁 <b>Referral Earnings:</b> ৳ <code>{ref_earnings:.3f}</code>\n"
        "📈 <b>Today's Earnings:</b> ৳ <code>{todays_earning:.3f}</code>\n"
        "🏆 <b>Total Earnings:</b> ৳ <code>{total_earning:.3f}</code>\n\n"
        "<i>Earn BDT instantly for every completed OTP verification!</i>"
    )

    WITHDRAWAL_TEXT_TEMPLATE: str = (
        "💳 <b>Withdrawal Gateway</b>\n\n"
        "💰 <b>Your Balance:</b> ৳ <code>{balance:.3f}</code>\n"
        "⚡ <b>Minimum Withdrawal:</b> ৳ <code>{min_withdraw:.3f}</code>\n\n"
        "Supported Methods: <b>bKash | Nagad | Rocket | Binance (USDT)</b>\n"
        "Enter amount and payment details to process."
    )

    SUPPORT_TEXT_TEMPLATE: str = (
        "📞 <b>Support & Help Center</b>\n\n"
        "For any queries, technical support, or API integration assistance:\n\n"
        "👨‍💻 <b>Admin Direct Contact:</b> {support_bot}\n"
        "📢 <b>Official OTP Channel:</b> {main_channel}\n"
        "👥 <b>OTP Discussion Group:</b> {otp_group_link}"
    )

    OTP_CARD_TEMPLATE: str = (
        "🎉 <b>OTP RECEIVED SUCCESSFULLY!</b>\n\n"
        "{flag} 📱 <b>Number:</b> <code>{phone_number}</code>\n"
        "🔑 <b>OTP Code:</b> <code>{otp_code}</code>\n"
        "💰 <b>Earned:</b> +৳<code>{reward_amount:.4f}</code>\n\n"
        "💵 <b>New Balance:</b> ৳<code>{new_balance:.4f}</code>"
    )

    OTP_GROUP_FORWARD_TEMPLATE: str = (
        "✨ <b>NEW OTP DISPATCHED!</b>\n\n"
        "{icon} <b>Service:</b> {service_name}\n"
        "{flag} <b>Country:</b> {country_name}\n"
        "📱 <b>Number:</b> <code>{masked_number}</code>\n"
        "🔑 <b>OTP:</b> <code>{otp_code}</code>"
    )

# =============================================================================
# 🚀 GLOBAL DIRECT EXPORTS FOR STRICT IMPORTS & ABSOLUTE COMPATIBILITY
# =============================================================================
BOT_TOKEN = Config.BOT_TOKEN
BOT_USERNAME = Config.BOT_USERNAME
API_ID = Config.API_ID
API_HASH = Config.API_HASH
ADMIN_IDS = Config.ADMIN_IDS
PORT = Config.PORT

DEFAULT_SUPPORT_BOT = Config.DEFAULT_SUPPORT_BOT
DEFAULT_OTP_GROUP_LINK = Config.DEFAULT_OTP_GROUP_LINK
DEFAULT_MAIN_CHANNEL = Config.DEFAULT_MAIN_CHANNEL
DEFAULT_FORCE_JOIN_CHANNEL = Config.DEFAULT_FORCE_JOIN_CHANNEL

DB_NAME = Config.DB_NAME
DB_PATH = Config.DB_PATH
MONGO_URI = Config.MONGO_URI
USE_SQLITE = Config.USE_SQLITE
DB_POOL_SIZE = Config.DB_POOL_SIZE
PERSISTENT_DATA_PATH = Config.PERSISTENT_DATA_PATH

USERS_JSON = Config.USERS_JSON
PAID_SMS_JSON = Config.PAID_SMS_JSON
WITHDRAW_JSON = Config.WITHDRAW_JSON
DATARANGE_JSON = Config.DATARANGE_JSON
BANNED_JSON = Config.BANNED_JSON
STATS_JSON = Config.STATS_JSON

VOLTXSMS_M_TOKEN = Config.VOLTXSMS_M_TOKEN
DEFAULT_VOLTX_TOKEN = Config.DEFAULT_VOLTX_TOKEN
VOLTXSMS_BASE_URL = Config.VOLTXSMS_BASE_URL
VOLTXSMS_GET_NUM_URL = Config.VOLTXSMS_GET_NUM_URL
VOLTXSMS_GET_OTP_URL = Config.VOLTXSMS_GET_OTP_URL
VOLTXSMS_CANCEL_URL = Config.VOLTXSMS_CANCEL_URL
VOLTXSMS_BALANCE_URL = Config.VOLTXSMS_BALANCE_URL
VOLTXSMS_SERVICES_URL = Config.VOLTXSMS_SERVICES_URL
get_voltx_headers = Config.get_voltx_headers

MONITOR_INTERVAL_SECONDS = Config.MONITOR_INTERVAL_SECONDS
STOCK_REFRESH_INTERVAL_SECONDS = Config.STOCK_REFRESH_INTERVAL_SECONDS
WORKER_CONCURRENCY_LIMIT = Config.WORKER_CONCURRENCY_LIMIT

DEFAULT_USD_TO_BDT = Config.DEFAULT_USD_TO_BDT
DEFAULT_USER_OTP_REWARD = Config.DEFAULT_USER_OTP_REWARD
DEFAULT_JOINING_BONUS = Config.DEFAULT_JOINING_BONUS
REFERRAL_REWARD_AMOUNT = Config.REFERRAL_REWARD_AMOUNT
MIN_WITHDRAWAL_AMOUNT = Config.MIN_WITHDRAWAL_AMOUNT
MAX_RANGES_PER_COUNTRY = Config.MAX_RANGES_PER_COUNTRY

DEFAULT_FORCE_JOIN_CHANNELS = Config.DEFAULT_FORCE_JOIN_CHANNELS

DEFAULT_2FA_EXPIRY_SECONDS = Config.DEFAULT_2FA_EXPIRY_SECONDS
COUNTDOWN_INTERVAL_SECONDS = Config.COUNTDOWN_INTERVAL_SECONDS
OTP_WAIT_TIMEOUT = Config.OTP_WAIT_TIMEOUT

SOUND_NOTIFICATIONS_ENABLED = Config.SOUND_NOTIFICATIONS_ENABLED
SOUND_NUMBER_ASSIGNED = Config.SOUND_NUMBER_ASSIGNED
SOUND_OTP_RECEIVED = Config.SOUND_OTP_RECEIVED
SOUND_WITHDRAW_SUCCESS = Config.SOUND_WITHDRAW_SUCCESS

SYSTEM_TOGGLES = Config.SYSTEM_TOGGLES
DEFAULT_COUNTRIES = Config.DEFAULT_COUNTRIES
DEFAULT_SERVICES = Config.DEFAULT_SERVICES

WELCOME_TEXT_TEMPLATE = Config.WELCOME_TEXT_TEMPLATE
ACCOUNT_TEXT_TEMPLATE = Config.ACCOUNT_TEXT_TEMPLATE
WITHDRAWAL_TEXT_TEMPLATE = Config.WITHDRAWAL_TEXT_TEMPLATE
SUPPORT_TEXT_TEMPLATE = Config.SUPPORT_TEXT_TEMPLATE
OTP_CARD_TEMPLATE = Config.OTP_CARD_TEMPLATE
OTP_GROUP_FORWARD_TEMPLATE = Config.OTP_GROUP_FORWARD_TEMPLATE

logger.info("✅ Master Configuration Module (config.py) fully merged & loaded.")
            
