import os
from typing import Dict, Any, List

class Config:
    """
    Central Configuration Module for Telegram OTP Bot & VoltxSMS Integration.
    Handles environment variables, default database paths, system toggles,
    API endpoints, and audio/animation configurations.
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

    # ==========================================
    # DATABASE SETTINGS
    # ==========================================
    DB_NAME: str = os.getenv("DB_NAME", "bot_database.db")
    USE_SQLITE: bool = True
    
    # Maximum concurrent pool connections if using async SQL engine
    DB_POOL_SIZE: int = 20

    # ==========================================
    # VOLTXSMS API INTEGRATION SETTINGS
    # ==========================================
    # Default VoltxSMS Access / M-Token Key
    VOLTXSMS_M_TOKEN: str = os.getenv("VOLTXSMS_M_TOKEN", "")
    VOLTXSMS_BASE_URL: str = "https://voltxsms.com/api"  # Base endpoint for VoltxSMS
    VOLTXSMS_GET_NUM_URL: str = f"{VOLTXSMS_BASE_URL}/get_number"
    VOLTXSMS_GET_OTP_URL: str = f"{VOLTXSMS_BASE_URL}/get_otp"
    VOLTXSMS_CANCEL_URL: str = f"{VOLTXSMS_BASE_URL}/cancel_number"
    
    # Reward Paid to User per Successful OTP Received (in Local Currency / BDT ৳)
    # VoltxSMS pays vendor ~৳0.70; User gets configured reward rate
    DEFAULT_USER_OTP_REWARD: float = 0.200
    
    # Minimum Withdrawal Threshold (in BDT ৳)
    MIN_WITHDRAWAL_AMOUNT: float = 40.000

    # ==========================================
    # 2FA / TOTP GENERATOR SETTINGS
    # ==========================================
    DEFAULT_2FA_EXPIRY_SECONDS: int = 30
    COUNTDOWN_INTERVAL_SECONDS: int = 5  # Step timer reduction (30s -> 25s -> 20s...)

    # ==========================================
    # AUDIO & SOUND NOTIFICATION SETTINGS
    # ==========================================
    # Toggle sound effects on/off by default
    SOUND_NOTIFICATIONS_ENABLED: bool = True
    
    # Custom Telegram Audio File IDs or URLs for Actions
    SOUND_NUMBER_ASSIGNED: str = os.getenv("SOUND_NUM_ASSIGNED", "https://example.com/audio/assigned.mp3")
    SOUND_OTP_RECEIVED: str = os.getenv("SOUND_OTP_REC", "https://example.com/audio/otp_success.mp3")
    SOUND_WITHDRAW_SUCCESS: str = os.getenv("SOUND_WITHDRAW", "https://example.com/audio/withdraw.mp3")

    # ==========================================
    # DEFAULT SYSTEM FEATURE TOGGLES (ON/OFF)
    # ==========================================
    SYSTEM_TOGGLES: Dict[str, bool] = {
        "FORCE_JOIN": True,             # Require mandatory channel join
        "SOUND_EFFECTS": True,          # Play audio on events
        "MAINTENANCE_MODE": False,      # Global bot maintenance state
        "FREE_NUMBERS_ACTIVE": True,    # Allow users to fetch numbers
        "WITHDRAWALS_ACTIVE": True,     # Enable user payout requests
        "AUTO_REFUND_TIMEOUT": True     # Cancel numbers automatically after timeout
    }

    # Default OTP Waiting Timeout for Free Numbers (in Seconds)
    OTP_WAIT_TIMEOUT: int = 300  # 5 minutes

    # ==========================================
    # DEFAULT COUNTRY & SERVICES DATA
    # ==========================================
    # Pre-configured Countries with Codes, Flags and Default Reward Rates
    DEFAULT_COUNTRIES: List[Dict[str, Any]] = [
        {"name": "Bangladesh", "code": "BD", "flag": "🇧🇩", "reward": 0.200, "status": True},
        {"name": "Cameroon", "code": "CM", "flag": "🇨🇲", "reward": 0.200, "status": True},
        {"name": "Zimbabwe", "code": "ZW", "flag": "🇿🇼", "reward": 0.200, "status": True},
        {"name": "Lebanon", "code": "LB", "flag": "🇱🇧", "reward": 0.200, "status": True},
        {"name": "Nepal", "code": "NP", "flag": "🇳🇵", "reward": 0.100, "status": True},
        {"name": "Uzbekistan", "code": "UZ", "flag": "🇺🇿", "reward": 0.250, "status": True},
    ]

    # Pre-configured Services Supported
    DEFAULT_SERVICES: List[Dict[str, Any]] = [
        {"name": "Facebook", "key": "fb", "icon": "📘", "status": True},
        {"name": "WhatsApp", "key": "wa", "icon": "🟢", "status": True},
        {"name": "Telegram", "key": "tg", "icon": "✈️", "status": True},
        {"name": "Instagram", "key": "ig", "icon": "📷", "status": True},
        {"name": "IMO", "key": "imo", "icon": "💬", "status": True},
    ]

    # ==========================================
    # UI TEXT & ANIMATION TEMPLATES
    # ==========================================
    WELCOME_TEXT_TEMPLATE: str = (
        "👋 Welcome {user_name}!\n\n"
        "Use the menu below to get started:"
    )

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

    OTP_CARD_TEMPLATE: str = (
        "<b>{service_name}</b> | {flag} <b>{country_name}</b>\n\n"
        "📞 <code>{phone_number}</code>\n"
        "🔑 <b>OTP Code:</b> <code>{otp_code}</code>\n"
        "💰 <b>Earned:</b> +৳{reward_amount:.3f}\n"
        "💵 <b>Total Balance:</b> ৳{new_balance:.3f}"
    )

    OTP_GROUP_FORWARD_TEMPLATE: str = (
        "✨ <b>NEW OTP RECEIVED!</b>\n\n"
        "{icon} <b>Service:</b> {service_name}\n"
        "{flag} <b>Country:</b> {country_name}\n"
        "📱 <b>Number:</b> <code>{masked_number}</code>\n"
        "🔑 <b>OTP:</b> <code>{otp_code}</code>"
    )
    
BOT_TOKEN = Config.BOT_TOKEN
