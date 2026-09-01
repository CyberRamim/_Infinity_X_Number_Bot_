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
    'AD': {'name': 'Andorra', 'flag': '🇦🇩', 'dial': '+376'},
    'AE': {'name': 'United Arab Emirates', 'flag': '🇦🇪', 'dial': '+971'},
    'AF': {'name': 'Afghanistan', 'flag': '🇦🇫', 'dial': '+93'},
    'AG': {'name': 'Antigua and Barbuda', 'flag': '🇦🇬', 'dial': '+1-268'},
    'AL': {'name': 'Albania', 'flag': '🇦🇱', 'dial': '+355'},
    'AM': {'name': 'Armenia', 'flag': '🇦🇲', 'dial': '+374'},
    'AO': {'name': 'Angola', 'flag': '🇦🇴', 'dial': '+244'},
    'AR': {'name': 'Argentina', 'flag': '🇦🇷', 'dial': '+54'},
    'AT': {'name': 'Austria', 'flag': '🇦🇹', 'dial': '+43'},
    'AU': {'name': 'Australia', 'flag': '🇦🇺', 'dial': '+61'},
    'AZ': {'name': 'Azerbaijan', 'flag': '🇦🇿', 'dial': '+994'},
    'BA': {'name': 'Bosnia and Herzegovina', 'flag': '🇧🇦', 'dial': '+387'},
    'BB': {'name': 'Barbados', 'flag': '🇧🇧', 'dial': '+1-246'},
    'BD': {'name': 'Bangladesh', 'flag': '🇧🇩', 'dial': '+880'},
    'BE': {'name': 'Belgium', 'flag': '🇧🇪', 'dial': '+32'},
    'BF': {'name': 'Burkina Faso', 'flag': '🇧🇫', 'dial': '+226'},
    'BG': {'name': 'Bulgaria', 'flag': '🇧🇬', 'dial': '+359'},
    'BH': {'name': 'Bahrain', 'flag': '🇧🇭', 'dial': '+973'},
    'BI': {'name': 'Burundi', 'flag': '🇧🇮', 'dial': '+257'},
    'BJ': {'name': 'Benin', 'flag': '🇧🇯', 'dial': '+229'},
    'BN': {'name': 'Brunei', 'flag': '🇧🇳', 'dial': '+673'},
    'BO': {'name': 'Bolivia', 'flag': '🇧🇴', 'dial': '+591'},
    'BR': {'name': 'Brazil', 'flag': '🇧🇷', 'dial': '+55'},
    'BS': {'name': 'Bahamas', 'flag': '🇧🇸', 'dial': '+1-242'},
    'BT': {'name': 'Bhutan', 'flag': '🇧🇹', 'dial': '+975'},
    'BW': {'name': 'Botswana', 'flag': '🇧🇼', 'dial': '+267'},
    'BY': {'name': 'Belarus', 'flag': '🇧🇾', 'dial': '+375'},
    'BZ': {'name': 'Belize', 'flag': '🇧🇿', 'dial': '+501'},
    'CA': {'name': 'Canada', 'flag': '🇨🇦', 'dial': '+1'},
    'CD': {'name': 'Congo (Kinshasa)', 'flag': '🇨🇩', 'dial': '+243'},
    'CF': {'name': 'Central African Republic', 'flag': '🇨🇫', 'dial': '+236'},
    'CG': {'name': 'Congo (Brazzaville)', 'flag': '🇨🇬', 'dial': '+242'},
    'CH': {'name': 'Switzerland', 'flag': '🇨🇭', 'dial': '+41'},
    'CI': {'name': 'Ivory Coast', 'flag': '🇨🇮', 'dial': '+225'},
    'CL': {'name': 'Chile', 'flag': '🇨🇱', 'dial': '+56'},
    'CM': {'name': 'Cameroon', 'flag': '🇨🇲', 'dial': '+237'},
    'CN': {'name': 'China', 'flag': '🇨🇳', 'dial': '+86'},
    'CO': {'name': 'Colombia', 'flag': '🇨🇴', 'dial': '+57'},
    'CR': {'name': 'Costa Rica', 'flag': '🇨🇷', 'dial': '+506'},
    'CU': {'name': 'Cuba', 'flag': '🇨🇺', 'dial': '+53'},
    'CV': {'name': 'Cape Verde', 'flag': '🇨🇻', 'dial': '+238'},
    'CY': {'name': 'Cyprus', 'flag': '🇨🇾', 'dial': '+357'},
    'CZ': {'name': 'Czech Republic', 'flag': '🇨🇿', 'dial': '+420'},
    'DE': {'name': 'Germany', 'flag': '🇩🇪', 'dial': '+49'},
    'DJ': {'name': 'Djibouti', 'flag': '🇩🇯', 'dial': '+253'},
    'DK': {'name': 'Denmark', 'flag': '🇩🇰', 'dial': '+45'},
    'DM': {'name': 'Dominica', 'flag': '🇩🇲', 'dial': '+1-767'},
    'DO': {'name': 'Dominican Republic', 'flag': '🇩🇴', 'dial': '+1-809'},
    'DZ': {'name': 'Algeria', 'flag': '🇩🇿', 'dial': '+213'},
    'EC': {'name': 'Ecuador', 'flag': '🇪🇨', 'dial': '+593'},
    'EE': {'name': 'Estonia', 'flag': '🇪🇪', 'dial': '+372'},
    'EG': {'name': 'Egypt', 'flag': '🇪🇬', 'dial': '+20'},
    'ER': {'name': 'Eritrea', 'flag': '🇪🇷', 'dial': '+291'},
    'ES': {'name': 'Spain', 'flag': '🇪🇸', 'dial': '+34'},
    'ET': {'name': 'Ethiopia', 'flag': '🇪🇹', 'dial': '+251'},
    'FI': {'name': 'Finland', 'flag': '🇫🇮', 'dial': '+358'},
    'FJ': {'name': 'Fiji', 'flag': '🇫🇯', 'dial': '+679'},
    'FM': {'name': 'Micronesia', 'flag': '🇫🇲', 'dial': '+691'},
    'FR': {'name': 'France', 'flag': '🇫🇷', 'dial': '+33'},
    'GA': {'name': 'Gabon', 'flag': '🇬🇦', 'dial': '+241'},
    'GB': {'name': 'United Kingdom', 'flag': '🇬🇧', 'dial': '+44'},
    'GD': {'name': 'Grenada', 'flag': '🇬🇩', 'dial': '+1-473'},
    'GE': {'name': 'Georgia', 'flag': '🇬🇪', 'dial': '+995'},
    'GH': {'name': 'Ghana', 'flag': '🇬🇭', 'dial': '+233'},
    'GM': {'name': 'Gambia', 'flag': '🇬🇲', 'dial': '+220'},
    'GN': {'name': 'Guinea', 'flag': '🇬🇳', 'dial': '+224'},
    'GQ': {'name': 'Equatorial Guinea', 'flag': '🇬🇶', 'dial': '+240'},
    'GR': {'name': 'Greece', 'flag': '🇬🇷', 'dial': '+30'},
    'GT': {'name': 'Guatemala', 'flag': '🇬🇹', 'dial': '+502'},
    'GW': {'name': 'Guinea-Bissau', 'flag': '🇬🇼', 'dial': '+245'},
    'GY': {'name': 'Guyana', 'flag': '🇬🇾', 'dial': '+592'},
    'HN': {'name': 'Honduras', 'flag': '🇭🇳', 'dial': '+504'},
    'HR': {'name': 'Croatia', 'flag': '🇭🇷', 'dial': '+385'},
    'HT': {'name': 'Haiti', 'flag': '🇭🇹', 'dial': '+509'},
    'HU': {'name': 'Hungary', 'flag': '🇭🇺', 'dial': '+36'},
    'ID': {'name': 'Indonesia', 'flag': '🇮🇩', 'dial': '+62'},
    'IE': {'name': 'Ireland', 'flag': '🇮🇪', 'dial': '+353'},
    'IL': {'name': 'Israel', 'flag': '🇮🇱', 'dial': '+972'},
    'IN': {'name': 'India', 'flag': '🇮🇳', 'dial': '+91'},
    'IQ': {'name': 'Iraq', 'flag': '🇮🇶', 'dial': '+964'},
    'IR': {'name': 'Iran', 'flag': '🇮🇷', 'dial': '+98'},
    'IS': {'name': 'Iceland', 'flag': '🇮🇸', 'dial': '+354'},
    'IT': {'name': 'Italy', 'flag': '🇮🇹', 'dial': '+39'},
    'JM': {'name': 'Jamaica', 'flag': '🇯🇲', 'dial': '+1-876'},
    'JO': {'name': 'Jordan', 'flag': '🇯🇴', 'dial': '+962'},
    'JP': {'name': 'Japan', 'flag': '🇯🇵', 'dial': '+81'},
    'KE': {'name': 'Kenya', 'flag': '🇰🇪', 'dial': '+254'},
    'KG': {'name': 'Kyrgyzstan', 'flag': '🇰🇬', 'dial': '+996'},
    'KH': {'name': 'Cambodia', 'flag': '🇰🇭', 'dial': '+855'},
    'KI': {'name': 'Kiribati', 'flag': '🇰🇮', 'dial': '+686'},
    'KM': {'name': 'Comoros', 'flag': '🇰🇲', 'dial': '+269'},
    'KN': {'name': 'Saint Kitts and Nevis', 'flag': '🇰🇳', 'dial': '+1-869'},
    'KP': {'name': 'North Korea', 'flag': '🇰🇵', 'dial': '+850'},
    'KR': {'name': 'South Korea', 'flag': '🇰🇷', 'dial': '+82'},
    'KW': {'name': 'Kuwait', 'flag': '🇰🇼', 'dial': '+965'},
    'KZ': {'name': 'Kazakhstan', 'flag': '🇰🇿', 'dial': '+7'},
    'LA': {'name': 'Laos', 'flag': '🇱🇦', 'dial': '+856'},
    'LB': {'name': 'Lebanon', 'flag': '🇱🇧', 'dial': '+961'},
    'LC': {'name': 'Saint Lucia', 'flag': '🇱🇨', 'dial': '+1-758'},
    'LI': {'name': 'Liechtenstein', 'flag': '🇱🇮', 'dial': '+423'},
    'LK': {'name': 'Sri Lanka', 'flag': '🇱🇰', 'dial': '+94'},
    'LR': {'name': 'Liberia', 'flag': '🇱🇷', 'dial': '+231'},
    'LS': {'name': 'Lesotho', 'flag': '🇱🇸', 'dial': '+266'},
    'LT': {'name': 'Lithuania', 'flag': '🇱🇹', 'dial': '+370'},
    'LU': {'name': 'Luxembourg', 'flag': '🇱🇺', 'dial': '+352'},
    'LV': {'name': 'Latvia', 'flag': '🇱🇻', 'dial': '+371'},
    'LY': {'name': 'Libya', 'flag': '🇱🇾', 'dial': '+218'},
    'MA': {'name': 'Morocco', 'flag': '🇲🇦', 'dial': '+212'},
    'MC': {'name': 'Monaco', 'flag': '🇲🇨', 'dial': '+377'},
    'MD': {'name': 'Moldova', 'flag': '🇲🇩', 'dial': '+373'},
    'ME': {'name': 'Montenegro', 'flag': '🇲🇪', 'dial': '+382'},
    'MG': {'name': 'Madagascar', 'flag': '🇲🇬', 'dial': '+261'},
    'MH': {'name': 'Marshall Islands', 'flag': '🇲🇭', 'dial': '+692'},
    'MK': {'name': 'North Macedonia', 'flag': '🇲🇰', 'dial': '+389'},
    'ML': {'name': 'Mali', 'flag': '🇲🇱', 'dial': '+223'},
    'MM': {'name': 'Myanmar', 'flag': '🇲🇲', 'dial': '+95'},
    'MN': {'name': 'Mongolia', 'flag': '🇲🇳', 'dial': '+976'},
    'MR': {'name': 'Mauritania', 'flag': '🇲🇷', 'dial': '+222'},
    'MT': {'name': 'Malta', 'flag': '🇲🇹', 'dial': '+356'},
    'MU': {'name': 'Mauritius', 'flag': '🇲🇺', 'dial': '+230'},
    'MV': {'name': 'Maldives', 'flag': '🇲🇻', 'dial': '+960'},
    'MW': {'name': 'Malawi', 'flag': '🇲🇼', 'dial': '+265'},
    'MX': {'name': 'Mexico', 'flag': '🇲🇽', 'dial': '+52'},
    'MY': {'name': 'Malaysia', 'flag': '🇲🇾', 'dial': '+60'},
    'MZ': {'name': 'Mozambique', 'flag': '🇲🇿', 'dial': '+258'},
    'NA': {'name': 'Namibia', 'flag': '🇳🇦', 'dial': '+264'},
    'NE': {'name': 'Niger', 'flag': '🇳🇪', 'dial': '+227'},
    'NG': {'name': 'Nigeria', 'flag': '🇳🇬', 'dial': '+234'},
    'NI': {'name': 'Nicaragua', 'flag': '🇳🇮', 'dial': '+505'},
    'NL': {'name': 'Netherlands', 'flag': '🇳🇱', 'dial': '+31'},
    'NO': {'name': 'Norway', 'flag': '🇳🇴', 'dial': '+47'},
    'NP': {'name': 'Nepal', 'flag': '🇳🇵', 'dial': '+977'},
    'NR': {'name': 'Nauru', 'flag': '🇳🇷', 'dial': '+674'},
    'NZ': {'name': 'New Zealand', 'flag': '🇳🇿', 'dial': '+64'},
    'OM': {'name': 'Oman', 'flag': '🇴🇲', 'dial': '+968'},
    'PA': {'name': 'Panama', 'flag': '🇵🇦', 'dial': '+507'},
    'PE': {'name': 'Peru', 'flag': '🇵🇪', 'dial': '+51'},
    'PG': {'name': 'Papua New Guinea', 'flag': '🇵🇬', 'dial': '+675'},
    'PH': {'name': 'Philippines', 'flag': '🇵🇭', 'dial': '+63'},
    'PK': {'name': 'Pakistan', 'flag': '🇵🇰', 'dial': '+92'},
    'PL': {'name': 'Poland', 'flag': '🇵🇱', 'dial': '+48'},
    'PS': {'name': 'Palestine', 'flag': '🇵🇸', 'dial': '+970'},
    'PT': {'name': 'Portugal', 'flag': '🇵🇹', 'dial': '+351'},
    'PW': {'name': 'Palau', 'flag': '🇵🇼', 'dial': '+680'},
    'PY': {'name': 'Paraguay', 'flag': '🇵🇾', 'dial': '+595'},
    'QA': {'name': 'Qatar', 'flag': '🇶🇦', 'dial': '+974'},
    'RO': {'name': 'Romania', 'flag': '🇷🇴', 'dial': '+40'},
    'RS': {'name': 'Serbia', 'flag': '🇷🇸', 'dial': '+381'},
    'RU': {'name': 'Russia', 'flag': '🇷🇺', 'dial': '+7'},
    'RW': {'name': 'Rwanda', 'flag': '🇷🇼', 'dial': '+250'},
    'SA': {'name': 'Saudi Arabia', 'flag': '🇸🇦', 'dial': '+966'},
    'SB': {'name': 'Solomon Islands', 'flag': '🇸🇧', 'dial': '+677'},
    'SC': {'name': 'Seychelles', 'flag': '🇸🇨', 'dial': '+248'},
    'SD': {'name': 'Sudan', 'flag': '🇸🇩', 'dial': '+249'},
    'SE': {'name': 'Sweden', 'flag': '🇸🇪', 'dial': '+46'},
    'SG': {'name': 'Singapore', 'flag': '🇸🇬', 'dial': '+65'},
    'SI': {'name': 'Slovenia', 'flag': '🇸🇮', 'dial': '+386'},
    'SK': {'name': 'Slovakia', 'flag': '🇸🇰', 'dial': '+421'},
    'SL': {'name': 'Sierra Leone', 'flag': '🇸🇱', 'dial': '+232'},
    'SM': {'name': 'San Marino', 'flag': '🇸🇲', 'dial': '+378'},
    'SN': {'name': 'Senegal', 'flag': '🇸🇳', 'dial': '+221'},
    'SO': {'name': 'Somalia', 'flag': '🇸🇴', 'dial': '+252'},
    'SR': {'name': 'Suriname', 'flag': '🇸🇷', 'dial': '+597'},
    'SS': {'name': 'South Sudan', 'flag': '🇸🇸', 'dial': '+211'},
    'ST': {'name': 'Sao Tome and Principe', 'flag': '🇸🇹', 'dial': '+239'},
    'SV': {'name': 'El Salvador', 'flag': '🇸🇻', 'dial': '+503'},
    'SY': {'name': 'Syria', 'flag': '🇸🇾', 'dial': '+963'},
    'SZ': {'name': 'Eswatini', 'flag': '🇸🇿', 'dial': '+268'},
    'TD': {'name': 'Chad', 'flag': '🇹🇩', 'dial': '+235'},
    'TG': {'name': 'Togo', 'flag': '🇹🇬', 'dial': '+228'},
    'TH': {'name': 'Thailand', 'flag': '🇹🇭', 'dial': '+66'},
    'TJ': {'name': 'Tajikistan', 'flag': '🇹🇯', 'dial': '+992'},
    'TL': {'name': 'East Timor', 'flag': '🇹🇱', 'dial': '+670'},
    'TM': {'name': 'Turkmenistan', 'flag': '🇹🇲', 'dial': '+993'},
    'TN': {'name': 'Tunisia', 'flag': '🇹🇳', 'dial': '+216'},
    'TO': {'name': 'Tonga', 'flag': '🇹🇴', 'dial': '+676'},
    'TR': {'name': 'Turkey', 'flag': '🇹🇷', 'dial': '+90'},
    'TT': {'name': 'Trinidad and Tobago', 'flag': '🇹🇹', 'dial': '+1-868'},
    'TV': {'name': 'Tuvalu', 'flag': '🇹🇻', 'dial': '+688'},
    'TW': {'name': 'Taiwan', 'flag': '🇹🇼', 'dial': '+886'},
    'TZ': {'name': 'Tanzania', 'flag': '🇹🇿', 'dial': '+255'},
    'UA': {'name': 'Ukraine', 'flag': '🇺🇦', 'dial': '+380'},
    'UG': {'name': 'Uganda', 'flag': '🇺🇬', 'dial': '+256'},
    'US': {'name': 'United States', 'flag': '🇺🇸', 'dial': '+1'},
    'UY': {'name': 'Uruguay', 'flag': '🇺🇾', 'dial': '+598'},
    'UZ': {'name': 'Uzbekistan', 'flag': '🇺🇿', 'dial': '+998'},
    'VA': {'name': 'Vatican City', 'flag': '🇻🇦', 'dial': '+379'},
    'VC': {'name': 'Saint Vincent and the Grenadines', 'flag': '🇻🇨', 'dial': '+1-784'},
    'VE': {'name': 'Venezuela', 'flag': '🇻🇪', 'dial': '+58'},
    'VN': {'name': 'Vietnam', 'flag': '🇻🇳', 'dial': '+84'},
    'VU': {'name': 'Vanuatu', 'flag': '🇻🇺', 'dial': '+678'},
    'WS': {'name': 'Samoa', 'flag': '🇼🇸', 'dial': '+685'},
    'XK': {'name': 'Kosovo', 'flag': '🇽🇰', 'dial': '+383'},
    'YE': {'name': 'Yemen', 'flag': '🇾🇪', 'dial': '+967'},
    'ZA': {'name': 'South Africa', 'flag': '🇿🇦', 'dial': '+27'},
    'ZM': {'name': 'Zambia', 'flag': '🇿🇲', 'dial': '+260'},
    'ZW': {'name': 'Zimbabwe', 'flag': '🇿🇼', 'dial': '+263'},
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
