"""
====================================================
🦄 INFINITY X NUMBER BOT - CONFIGURATION FILE
====================================================
All configuration settings for the bot
====================================================
"""

import os
import logging
from typing import List, Optional
from dotenv import load_dotenv

# ====================================================
# LOAD ENVIRONMENT VARIABLES
# ====================================================
load_dotenv()

# ====================================================
# LOGGING CONFIGURATION
# ====================================================
LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=getattr(logging, LOG_LEVEL.upper(), logging.INFO)
)
logger = logging.getLogger(__name__)

# ====================================================
# BOT CONFIGURATION
# ====================================================
class BotConfig:
    """Bot configuration settings"""
    
    # Telegram Bot Token
    BOT_TOKEN: str = os.getenv('BOT_TOKEN', '')
    
    # Bot Name
    BOT_NAME: str = os.getenv('BOT_NAME', 'Infinity X Number Bot')
    BOT_USERNAME: str = os.getenv('BOT_USERNAME', '@Infinity_X_Number_Bot')
    
    # Webhook Settings
    PORT: int = int(os.getenv('PORT', 8080))
    WEBHOOK_URL: str = os.getenv('WEBHOOK_URL', '')
    WEBHOOK_PATH: str = f'/{BOT_TOKEN}' if BOT_TOKEN else '/webhook'
    
    # Admin Settings
    ADMIN_IDS: List[int] = [
        int(x.strip()) for x in os.getenv('ADMIN_IDS', '').split(',') 
        if x.strip()
    ]
    
    # Channel Settings
    CHANNEL_ID: str = os.getenv('CHANNEL_ID', '')
    CHANNEL_LINK: str = os.getenv('CHANNEL_LINK', '')
    CHANNEL_NAME: str = os.getenv('CHANNEL_NAME', '𝐈𝐧𝐟𝐢𝐧𝐢𝐭𝐲 ✘ 𝐄𝐚𝐫𝐧𝐢𝐧𝐠')
    
    # OTP Group Settings
    OTP_GROUP_ID: str = os.getenv('OTP_GROUP_ID', '')
    OTP_GROUP_LINK: str = os.getenv('OTP_GROUP_LINK', '')
    
    # Database Settings
    MONGODB_URI: str = os.getenv('MONGODB_URI', '')
    DATABASE_NAME: str = os.getenv('DATABASE_NAME', 'telegram_otp_bot')
    
    # API Settings
    API_KEY: str = os.getenv('API_KEY', '')
    API_URL: str = os.getenv('API_URL', '')
    API_TIMEOUT: int = int(os.getenv('API_TIMEOUT', 30))
    
    # Rate Settings
    OTP_RATE: float = float(os.getenv('OTP_RATE', 0.40))
    MIN_WITHDRAW: float = float(os.getenv('MIN_WITHDRAW', 50.00))
    COOLDOWN_SECONDS: int = int(os.getenv('COOLDOWN_SECONDS', 3))
    
    # Auto Update Settings
    AUTO_UPDATE_INTERVAL: int = int(os.getenv('AUTO_UPDATE_INTERVAL', 300))  # 5 minutes
    OTP_CHECK_INTERVAL: int = int(os.getenv('OTP_CHECK_INTERVAL', 3))  # 3 seconds
    CLEANUP_INTERVAL: int = int(os.getenv('CLEANUP_INTERVAL', 3600))  # 1 hour
    
    # Security Settings
    MAX_OTP_PER_USER: int = int(os.getenv('MAX_OTP_PER_USER', 1000))
    MAX_WITHDRAW_PER_DAY: int = int(os.getenv('MAX_WITHDRAW_PER_DAY', 3))
    
    # Feature Flags
    MAINTENANCE_MODE: bool = os.getenv('MAINTENANCE_MODE', 'false').lower() == 'true'
    AUTO_ADD_COUNTRIES: bool = os.getenv('AUTO_ADD_COUNTRIES', 'true').lower() == 'true'
    AUTO_ADD_SERVICES: bool = os.getenv('AUTO_ADD_SERVICES', 'true').lower() == 'true'
    AUTO_ADD_RANGES: bool = os.getenv('AUTO_ADD_RANGES', 'true').lower() == 'true'
    
    # Emoji Settings
    UNICORN_EMOJI: str = os.getenv('UNICORN_EMOJI', '🦄')
    MAIN_EMOJI: str = os.getenv('MAIN_EMOJI', '🔥')
    SUCCESS_EMOJI: str = os.getenv('SUCCESS_EMOJI', '✅')
    ERROR_EMOJI: str = os.getenv('ERROR_EMOJI', '❌')
    WARNING_EMOJI: str = os.getenv('WARNING_EMOJI', '⚠️')
    MONEY_EMOJI: str = os.getenv('MONEY_EMOJI', '💰')
    PHONE_EMOJI: str = os.getenv('PHONE_EMOJI', '📱')
    KEY_EMOJI: str = os.getenv('KEY_EMOJI', '🔑')
    BACK_EMOJI: str = os.getenv('BACK_EMOJI', '🔙')
    MENU_EMOJI: str = os.getenv('MENU_EMOJI', '📋')
    ADMIN_EMOJI: str = os.getenv('ADMIN_EMOJI', '🔐')
    USER_EMOJI: str = os.getenv('USER_EMOJI', '👤')
    TIME_EMOJI: str = os.getenv('TIME_EMOJI', '🕐')
    SETTINGS_EMOJI: str = os.getenv('SETTINGS_EMOJI', '⚙️')
    BROADCAST_EMOJI: str = os.getenv('BROADCAST_EMOJI', '📢')
    MAINTENANCE_EMOJI: str = os.getenv('MAINTENANCE_EMOJI', '🔧')
    WITHDRAW_EMOJI: str = os.getenv('WITHDRAW_EMOJI', '💳')
    SUPPORT_EMOJI: str = os.getenv('SUPPORT_EMOJI', '🆘')
    STATUS_EMOJI: str = os.getenv('STATUS_EMOJI', '📊')
    SERVICE_EMOJI: str = os.getenv('SERVICE_EMOJI', '📋')
    COUNTRY_EMOJI: str = os.getenv('COUNTRY_EMOJI', '🌍')
    RANGE_EMOJI: str = os.getenv('RANGE_EMOJI', '📎')
    
    # ================================================
    # VALIDATION
    # ================================================
    @classmethod
    def validate(cls) -> bool:
        """Validate all required configurations"""
        errors = []
        
        if not cls.BOT_TOKEN:
            errors.append("BOT_TOKEN is required")
        
        if not cls.MONGODB_URI:
            errors.append("MONGODB_URI is required")
        
        if not cls.API_KEY:
            errors.append("API_KEY is required")
        
        if not cls.CHANNEL_ID:
            errors.append("CHANNEL_ID is required")
        
        if not cls.CHANNEL_LINK:
            errors.append("CHANNEL_LINK is required")
        
        if not cls.ADMIN_IDS:
            errors.append("ADMIN_IDS is required (at least one admin)")
        
        if errors:
            for error in errors:
                logger.error(f"❌ Configuration error: {error}")
            return False
        
        logger.info("✅ All configurations validated successfully!")
        return True
    
    @classmethod
    def get_summary(cls) -> str:
        """Get configuration summary"""
        return f"""
====================================================
🦄 INFINITY X NUMBER BOT - CONFIGURATION SUMMARY
====================================================
📱 Bot Name: {cls.BOT_NAME}
📱 Bot Username: {cls.BOT_USERNAME}
👥 Admins: {', '.join(str(a) for a in cls.ADMIN_IDS)}
📢 Channel: {cls.CHANNEL_NAME}
🔗 Channel Link: {cls.CHANNEL_LINK}
💬 OTP Group: {'Set' if cls.OTP_GROUP_ID else 'Not Set'}
💰 OTP Rate: {cls.OTP_RATE} TK
💵 Min Withdraw: {cls.MIN_WITHDRAW} TK
⏱️ Cooldown: {cls.COOLDOWN_SECONDS}s
🔄 Auto Update: {cls.AUTO_UPDATE_INTERVAL}s
🔍 OTP Check: {cls.OTP_CHECK_INTERVAL}s
🧹 Cleanup: {cls.CLEANUP_INTERVAL}s
🔐 Maintenance: {'ON' if cls.MAINTENANCE_MODE else 'OFF'}
====================================================
"""

# ====================================================
# DEFAULT CONFIGURATION
# ====================================================
class DefaultConfig:
    """Default configuration values"""
    
    # Emojis
    EMOJIS = {
        'unicorn': '🦄',
        'fire': '🔥',
        'success': '✅',
        'error': '❌',
        'warning': '⚠️',
        'money': '💰',
        'phone': '📱',
        'key': '🔑',
        'back': '🔙',
        'menu': '📋',
        'admin': '🔐',
        'user': '👤',
        'time': '🕐',
        'settings': '⚙️',
        'broadcast': '📢',
        'maintenance': '🔧',
        'withdraw': '💳',
        'support': '🆘',
        'status': '📊',
        'service': '📋',
        'country': '🌍',
        'range': '📎',
        'loading': '⏳',
        'refresh': '🔄',
        'lock': '🔒',
        'unlock': '🔓',
        'star': '⭐',
        'crown': '👑',
        'rocket': '🚀',
        'bell': '🔔',
        'gift': '🎁',
        'trophy': '🏆',
        'medal': '🏅',
    }
    
    # Countries with flags
    COUNTRIES = {
        'BD': {'name': 'Bangladesh', 'flag': '🇧🇩', 'dial': '+880'},
        'IN': {'name': 'India', 'flag': '🇮🇳', 'dial': '+91'},
        'PK': {'name': 'Pakistan', 'flag': '🇵🇰', 'dial': '+92'},
        'NP': {'name': 'Nepal', 'flag': '🇳🇵', 'dial': '+977'},
        'LK': {'name': 'Sri Lanka', 'flag': '🇱🇰', 'dial': '+94'},
        'BD': {'name': 'Bangladesh', 'flag': '🇧🇩', 'dial': '+880'},
        'MN': {'name': 'Mongolia', 'flag': '🇲🇳', 'dial': '+976'},
        'CN': {'name': 'China', 'flag': '🇨🇳', 'dial': '+86'},
        'JP': {'name': 'Japan', 'flag': '🇯🇵', 'dial': '+81'},
        'US': {'name': 'United States', 'flag': '🇺🇸', 'dial': '+1'},
        'GB': {'name': 'United Kingdom', 'flag': '🇬🇧', 'dial': '+44'},
        'FR': {'name': 'France', 'flag': '🇫🇷', 'dial': '+33'},
        'DE': {'name': 'Germany', 'flag': '🇩🇪', 'dial': '+49'},
        'IT': {'name': 'Italy', 'flag': '🇮🇹', 'dial': '+39'},
        'ES': {'name': 'Spain', 'flag': '🇪🇸', 'dial': '+34'},
        'PT': {'name': 'Portugal', 'flag': '🇵🇹', 'dial': '+351'},
        'NL': {'name': 'Netherlands', 'flag': '🇳🇱', 'dial': '+31'},
        'BE': {'name': 'Belgium', 'flag': '🇧🇪', 'dial': '+32'},
        'CH': {'name': 'Switzerland', 'flag': '🇨🇭', 'dial': '+41'},
        'AT': {'name': 'Austria', 'flag': '🇦🇹', 'dial': '+43'},
        'SE': {'name': 'Sweden', 'flag': '🇸🇪', 'dial': '+46'},
        'NO': {'name': 'Norway', 'flag': '🇳🇴', 'dial': '+47'},
        'DK': {'name': 'Denmark', 'flag': '🇩🇰', 'dial': '+45'},
        'FI': {'name': 'Finland', 'flag': '🇫🇮', 'dial': '+358'},
        'RU': {'name': 'Russia', 'flag': '🇷🇺', 'dial': '+7'},
        'AU': {'name': 'Australia', 'flag': '🇦🇺', 'dial': '+61'},
        'NZ': {'name': 'New Zealand', 'flag': '🇳🇿', 'dial': '+64'},
        'CA': {'name': 'Canada', 'flag': '🇨🇦', 'dial': '+1'},
        'BR': {'name': 'Brazil', 'flag': '🇧🇷', 'dial': '+55'},
        'AR': {'name': 'Argentina', 'flag': '🇦🇷', 'dial': '+54'},
        'CL': {'name': 'Chile', 'flag': '🇨🇱', 'dial': '+56'},
        'CO': {'name': 'Colombia', 'flag': '🇨🇴', 'dial': '+57'},
        'PE': {'name': 'Peru', 'flag': '🇵🇪', 'dial': '+51'},
        'VE': {'name': 'Venezuela', 'flag': '🇻🇪', 'dial': '+58'},
        'MX': {'name': 'Mexico', 'flag': '🇲🇽', 'dial': '+52'},
        'NG': {'name': 'Nigeria', 'flag': '🇳🇬', 'dial': '+234'},
        'ZA': {'name': 'South Africa', 'flag': '🇿🇦', 'dial': '+27'},
        'EG': {'name': 'Egypt', 'flag': '🇪🇬', 'dial': '+20'},
        'MA': {'name': 'Morocco', 'flag': '🇲🇦', 'dial': '+212'},
        'DZ': {'name': 'Algeria', 'flag': '🇩🇿', 'dial': '+213'},
        'TN': {'name': 'Tunisia', 'flag': '🇹🇳', 'dial': '+216'},
        'LY': {'name': 'Libya', 'flag': '🇱🇾', 'dial': '+218'},
        'SD': {'name': 'Sudan', 'flag': '🇸🇩', 'dial': '+249'},
        'ET': {'name': 'Ethiopia', 'flag': '🇪🇹', 'dial': '+251'},
        'KE': {'name': 'Kenya', 'flag': '🇰🇪', 'dial': '+254'},
        'TZ': {'name': 'Tanzania', 'flag': '🇹🇿', 'dial': '+255'},
        'UG': {'name': 'Uganda', 'flag': '🇺🇬', 'dial': '+256'},
        'GH': {'name': 'Ghana', 'flag': '🇬🇭', 'dial': '+233'},
        'CI': {'name': 'Ivory Coast', 'flag': '🇨🇮', 'dial': '+225'},
        'SN': {'name': 'Senegal', 'flag': '🇸🇳', 'dial': '+221'},
        'CM': {'name': 'Cameroon', 'flag': '🇨🇲', 'dial': '+237'},
        'CD': {'name': 'Congo', 'flag': '🇨🇩', 'dial': '+243'},
        'AO': {'name': 'Angola', 'flag': '🇦🇴', 'dial': '+244'},
        'MZ': {'name': 'Mozambique', 'flag': '🇲🇿', 'dial': '+258'},
        'ZW': {'name': 'Zimbabwe', 'flag': '🇿🇼', 'dial': '+263'},
        'ZM': {'name': 'Zambia', 'flag': '🇿🇲', 'dial': '+260'},
        'MW': {'name': 'Malawi', 'flag': '🇲🇼', 'dial': '+265'},
        'MG': {'name': 'Madagascar', 'flag': '🇲🇬', 'dial': '+261'},
        'MU': {'name': 'Mauritius', 'flag': '🇲🇺', 'dial': '+230'},
        'SC': {'name': 'Seychelles', 'flag': '🇸🇨', 'dial': '+248'},
        'RE': {'name': 'Reunion', 'flag': '🇷🇪', 'dial': '+262'},
        'YT': {'name': 'Mayotte', 'flag': '🇾🇹', 'dial': '+269'},
        'KM': {'name': 'Comoros', 'flag': '🇰🇲', 'dial': '+269'},
        'DJ': {'name': 'Djibouti', 'flag': '🇩🇯', 'dial': '+253'},
        'SO': {'name': 'Somalia', 'flag': '🇸🇴', 'dial': '+252'},
        'ER': {'name': 'Eritrea', 'flag': '🇪🇷', 'dial': '+291'},
        'BI': {'name': 'Burundi', 'flag': '🇧🇮', 'dial': '+257'},
        'RW': {'name': 'Rwanda', 'flag': '🇷🇼', 'dial': '+250'},
        'SS': {'name': 'South Sudan', 'flag': '🇸🇸', 'dial': '+211'},
    }
    
    # Services
    SERVICES = [
        'Facebook',
        'WhatsApp',
        'Instagram',
        'Telegram',
        'TikTok',
        'Snapchat',
        'Twitter',
        'LinkedIn',
        'Pinterest',
        'Reddit',
        'Tumblr',
        'Discord',
        'Signal',
        'Viber',
        'WeChat',
        'Line',
        'KakaoTalk',
        'Zalo',
        'Imo',
        'Hike',
        'Badoo',
        'Tinder',
        'Bumble',
        'OkCupid',
        'Match',
        'Grindr',
        'Skout',
        'MeetMe',
        'Tagged',
        'Hi5',
        'MySpace',
        'Friendster',
        'Orkut',
        'Bebo',
        'Cyworld',
        'Mixi',
        'Renren',
        'VKontakte',
        'Odnoklassniki',
        'Mamba',
        'Badoo',
        'Tinder',
        'Bumble',
        'Hinge',
        'PlentyOfFish',
        'OkCupid',
        'Match',
        'eHarmony',
        'EliteSingles',
        'SilverSingles',
        'OurTime',
        'BlackPeopleMeet',
        'ChristianMingle',
        'JDate',
        'MuzMatch',
        'Shaadi',
        'BharatMatrimony',
        'Muslima',
        'ArabLounge',
        'AsianDating',
        'LatinAmericanCupid',
        'AfricanCupid',
        'CaribbeanCupid',
        'FilipinoCupid',
        'ThaiCupid',
        'VietnameseCupid',
        'ChineseCupid',
        'JapaneseCupid',
        'KoreanCupid',
        'IndianCupid',
        'BangladeshiCupid',
        'PakistaniCupid',
        'SriLankanCupid',
        'NepaliCupid',
        'AfghanCupid',
        'IranianCupid',
        'TurkishCupid',
        'EgyptianCupid',
        'MoroccanCupid',
        'TunisianCupid',
        'AlgerianCupid',
        'LibyanCupid',
        'SudaneseCupid',
        'EthiopianCupid',
        'KenyanCupid',
        'TanzanianCupid',
        'UgandanCupid',
        'GhanaianCupid',
        'NigerianCupid',
        'SouthAfricanCupid',
        'ZimbabweanCupid',
        'ZambianCupid',
        'MalawianCupid',
        'MozambicanCupid',
        'AngolanCupid',
        'CongoleseCupid',
        'CameroonianCupid',
        'SenegaleseCupid',
        'IvorianCupid',
    ]

# ====================================================
# CONFIG INSTANCE
# ====================================================
config = BotConfig()
defaults = DefaultConfig()

# ====================================================
# EXPORT
# ====================================================
__all__ = [
    'config',
    'defaults',
    'BotConfig',
    'DefaultConfig',
]

# ====================================================
# END OF FILE
# 🦄 Infinity X Number Bot - config.py
# ====================================================
