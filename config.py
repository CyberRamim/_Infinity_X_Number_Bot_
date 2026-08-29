import os
from typing import Dict, Any, List

class Config:
    """
    Central Dynamic Configuration Module for Telegram OTP Bot & VoltxSMS Integration.
    Features automated variable extraction for Render, Heroku, and Linux VPS environments.
    """

    # ==========================================
    # TELEGRAM BOT CORE CONFIGURATION
    # ==========================================
    BOT_TOKEN: str = os.getenv("BOT_TOKEN", "YOUR_TELEGRAM_BOT_TOKEN_HERE")
    API_ID: int = int(os.getenv("API_ID", "1234567"))
    API_HASH: str = os.getenv("API_HASH", "YOUR_API_HASH_HERE")
    
    # Primary Admin Telegram User ID(s)
    ADMIN_IDS: List[int] = [
        int(uid.strip()) 
        for uid in os.getenv("ADMIN_IDS", "5124171378").split(",") 
        if uid.strip().isdigit()
    ]
    
    # Default Support Handles & Links
    DEFAULT_SUPPORT_BOT: str = os.getenv("SUPPORT_BOT", "@Infinity_X_Support_Bot")
    DEFAULT_OTP_GROUP_LINK: str = os.getenv("OTP_GROUP_LINK", "https://t.me/your_otp_group")
    DEFAULT_MAIN_CHANNEL: str = os.getenv("MAIN_CHANNEL", "https://t.me/your_main_channel")
    DEFAULT_FORCE_JOIN_CHANNEL: str = os.getenv("FORCE_JOIN_CHANNEL", "https://t.me/your_main_channel")

    # ==========================================
    # DATABASE & STORAGE SETTINGS
    # ==========================================
    DB_NAME: str = os.getenv("DB_NAME", "bot_database.db")
    MONGO_URI: str = os.getenv("MONGO_URI", "sqlite://bot_database.db")
    USE_SQLITE: bool = True
    DB_POOL_SIZE: int = 20

    # ==========================================
    # VOLTXSMS API INTEGRATION SETTINGS
    # ==========================================
    VOLTXSMS_M_TOKEN: str = os.getenv("VOLTXSMS_M_TOKEN", "")
    DEFAULT_VOLTX_TOKEN: str = VOLTXSMS_M_TOKEN
    VOLTXSMS_BASE_URL: str = "https://voltxsms.com/api"
    VOLTXSMS_GET_NUM_URL: str = f"{VOLTXSMS_BASE_URL}/get_number"
    VOLTXSMS_GET_OTP_URL: str = f"{VOLTXSMS_BASE_URL}/get_otp"
    VOLTXSMS_CANCEL_URL: str = f"{VOLTXSMS_BASE_URL}/cancel_number"
    
    # Currency Rates & Rewards
    DEFAULT_USD_TO_BDT: float = 120.0
    DEFAULT_USER_OTP_REWARD: float = 0.200
    DEFAULT_JOINING_BONUS: float = 0.000
    
    # Minimum Withdrawal Threshold (in BDT ৳)
    MIN_WITHDRAWAL_AMOUNT: float = 40.000

    # ==========================================
    # 2FA / TOTP GENERATOR SETTINGS
    # ==========================================
    DEFAULT_2FA_EXPIRY_SECONDS: int = 30
    COUNTDOWN_INTERVAL_SECONDS: int = 5

    # ==========================================
    # AUDIO & SOUND NOTIFICATION SETTINGS
    # ==========================================
    SOUND_NOTIFICATIONS_ENABLED: bool = True
    SOUND_NUMBER_ASSIGNED: str = os.getenv("SOUND_NUM_ASSIGNED", "https://example.com/audio/assigned.mp3")
    SOUND_OTP_RECEIVED: str = os.getenv("SOUND_OTP_REC", "https://example.com/audio/otp_success.mp3")
    SOUND_WITHDRAW_SUCCESS: str = os.getenv("SOUND_WITHDRAW", "https://example.com/audio/withdraw.mp3")

    # ==========================================
    # DEFAULT SYSTEM FEATURE TOGGLES (ON/OFF)
    # ==========================================
    SYSTEM_TOGGLES: Dict[str, bool] = {
        "FORCE_JOIN": True,
        "SOUND_EFFECTS": True,
        "MAINTENANCE_MODE": False,
        "FREE_NUMBERS_ACTIVE": True,
        "WITHDRAWALS_ACTIVE": True,
        "AUTO_REFUND_TIMEOUT": True
    }

    OTP_WAIT_TIMEOUT: int = 300

    # ==========================================
    # DEFAULT COUNTRY & SERVICES DATA
    # ==========================================
    DEFAULT_COUNTRIES: List[Dict[str, Any]] = [
        {"name": "Bangladesh", "code": "BD", "flag": "🇧🇩", "reward": 0.200, "status": True},
        {"name": "Cameroon", "code": "CM", "flag": "🇨🇲", "reward": 0.200, "status": True},
        {"name": "Zimbabwe", "code": "ZW", "flag": "🇿🇼", "reward": 0.200, "status": True},
        {"name": "Lebanon", "code": "LB", "flag": "🇱🇧", "reward": 0.200, "status": True},
        {"name": "Nepal", "code": "NP", "flag": "🇳🇵", "reward": 0.100, "status": True},
        {"name": "Uzbekistan", "code": "UZ", "flag": "🇺🇿", "reward": 0.250, "status": True},
    ]

    DEFAULT_SERVICES: List[Dict[str, Any]] = [
        {"name": "Facebook", "key": "fb", "icon": "📘", "status": True},
        {"name": "WhatsApp", "key": "wa", "icon": "🟢", "status": True},
        {"name": "Telegram", "key": "tg", "icon": "✈️", "status": True},
        {"name": "Instagram", "key": "ig", "icon": "📷", "status": True},
        {"name": "IMO", "key": "imo", "icon": "💬", "status": True},
    ]

    # ==========================================
    # UI TEXT TEMPLATES
    # ==========================================
    WELCOME_TEXT_TEMPLATE: str = "👋 Welcome {user_name}!\n\nUse the menu below to get started:"
    ACCOUNT_TEXT_TEMPLATE: str = (
        "👤 <b>My Account</b>\n\n"
        "🆔 <b>User ID:</b> <code>{user_id}</code>\n"
        "👤 <b>Name:</b> {user_name}\n"
        "🕐 <b>Joined:</b> {joined_date}\n\n"
        "💰 <b>Current Balance:</b> ৳ {balance:.3f}\n"
        "📈 <b>Today's Earnings:</b> ৳ {todays_earning:.3f}\n"
        "🏆 <b>Total Earnings:</b> ৳ {total_earning:.3f}\n\n"
        "<i>Earn money by receiving OTPs from your reserved numbers!</i>"
    )

# =====================================================================
# GLOBAL DIRECT EXPORTS (PREVENTS ALL IMPORTERRORS ON RENDER)
# =====================================================================
BOT_TOKEN = Config.BOT_TOKEN
API_ID = Config.API_ID
API_HASH = Config.API_HASH
ADMIN_IDS = Config.ADMIN_IDS
MONGO_URI = Config.MONGO_URI
DB_NAME = Config.DB_NAME
DEFAULT_SUPPORT_BOT = Config.DEFAULT_SUPPORT_BOT
DEFAULT_OTP_GROUP_LINK = Config.DEFAULT_OTP_GROUP_LINK
DEFAULT_MAIN_CHANNEL = Config.DEFAULT_MAIN_CHANNEL
DEFAULT_FORCE_JOIN_CHANNEL = Config.DEFAULT_FORCE_JOIN_CHANNEL
VOLTXSMS_M_TOKEN = Config.VOLTXSMS_M_TOKEN
DEFAULT_VOLTX_TOKEN = Config.DEFAULT_VOLTX_TOKEN
VOLTXSMS_BASE_URL = Config.VOLTXSMS_BASE_URL
VOLTXSMS_GET_NUM_URL = Config.VOLTXSMS_GET_NUM_URL
VOLTXSMS_GET_OTP_URL = Config.VOLTXSMS_GET_OTP_URL
VOLTXSMS_CANCEL_URL = Config.VOLTXSMS_CANCEL_URL
DEFAULT_USD_TO_BDT = Config.DEFAULT_USD_TO_BDT
DEFAULT_USER_OTP_REWARD = Config.DEFAULT_USER_OTP_REWARD
DEFAULT_JOINING_BONUS = Config.DEFAULT_JOINING_BONUS
MIN_WITHDRAWAL_AMOUNT = Config.MIN_WITHDRAWAL_AMOUNT
DEFAULT_2FA_EXPIRY_SECONDS = Config.DEFAULT_2FA_EXPIRY_SECONDS
COUNTDOWN_INTERVAL_SECONDS = Config.COUNTDOWN_INTERVAL_SECONDS
SOUND_NOTIFICATIONS_ENABLED = Config.SOUND_NOTIFICATIONS_ENABLED
SYSTEM_TOGGLES = Config.SYSTEM_TOGGLES
    
