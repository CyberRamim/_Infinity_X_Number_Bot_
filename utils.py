"""
====================================================
🦄 INFINITY X NUMBER BOT - UTILS FILE
====================================================
All helper functions, formatting, and keyboard builders
====================================================
"""

import logging
import re
from datetime import datetime
from typing import Dict, List, Optional, Any
from telegram import InlineKeyboardButton, InlineKeyboardMarkup, ParseMode
from telegram.constants import ParseMode

# ====================================================
# LOGGING SETUP
# ====================================================
logger = logging.getLogger(__name__)

# ====================================================
# UTILS CLASS
# ====================================================
class Utils:
    """Helper utilities for Infinity X Number Bot"""
    
    def __init__(self):
        self.UNICORN = "🦄"
        self.FIRE = "🔥"
        self.SUCCESS = "✅"
        self.ERROR = "❌"
        self.WARNING = "⚠️"
        self.MONEY = "💰"
        self.PHONE = "📱"
        self.KEY = "🔑"
        self.BACK = "🔙"
        self.MENU = "📋"
        self.ADMIN = "🔐"
        self.USER = "👤"
        self.TIME = "🕐"
        self.SETTINGS = "⚙️"
        self.BROADCAST = "📢"
        self.MAINTENANCE = "🔧"
        self.WITHDRAW = "💳"
        self.SUPPORT = "🆘"
        self.STATUS = "📊"
        self.SERVICE = "📋"
        self.COUNTRY = "🌍"
        self.RANGE = "📎"
        self.LOADING = "⏳"
        self.REFRESH = "🔄"
        self.LOCK = "🔒"
        self.UNLOCK = "🔓"
        self.STAR = "⭐"
        self.CROWN = "👑"
        self.ROCKET = "🚀"
        self.BELL = "🔔"
        self.GIFT = "🎁"
        self.TROPHY = "🏆"
        self.MEDAL = "🏅"
        
        # Service emojis
        self.SERVICE_EMOJIS = {
            'facebook': '🔵',
            'whatsapp': '💚',
            'instagram': '💜',
            'telegram': '💙',
            'tiktok': '🎵',
            'snapchat': '👻',
            'twitter': '🐦',
            'linkedin': '💼',
            'pinterest': '📌',
            'reddit': '🤖',
            'discord': '🎮',
            'signal': '🔒',
            'viber': '💜',
            'wechat': '💬',
            'line': '💚',
            'kakaotalk': '🗨️',
        }
        
        # Country flags
        self.COUNTRY_FLAGS = {
    'AD': '🇦🇩',
    'AE': '🇦🇪',
    'AF': '🇦🇫',
    'AG': '🇦🇬',
    'AL': '🇦🇱',
    'AM': '🇦🇲',
    'AO': '🇦🇴',
    'AR': '🇦🇷',
    'AT': '🇦🇹',
    'AU': '🇦🇺',
    'AZ': '🇦🇿',
    'BA': '🇧🇦',
    'BB': '🇧🇧',
    'BD': '🇧🇩',
    'BE': '🇧🇪',
    'BF': '🇧🇫',
    'BG': '🇧🇬',
    'BH': '🇧🇭',
    'BI': '🇧🇮',
    'BJ': '🇧🇯',
    'BN': '🇧🇳',
    'BO': '🇧🇴',
    'BR': '🇧🇷',
    'BS': '🇧🇸',
    'BT': '🇧🇹',
    'BW': '🇧🇼',
    'BY': '🇧🇾',
    'BZ': '🇧🇿',
    'CA': '🇨🇦',
    'CD': '🇨🇩',
    'CF': '🇨🇫',
    'CG': '🇨🇬',
    'CH': '🇨🇭',
    'CI': '🇨🇮',
    'CL': '🇨🇱',
    'CM': '🇨🇲',
    'CN': '🇨🇳',
    'CO': '🇨🇴',
    'CR': '🇨🇷',
    'CU': '🇨🇺',
    'CV': '🇨🇻',
    'CY': '🇨🇾',
    'CZ': '🇨🇿',
    'DE': '🇩🇪',
    'DJ': '🇩🇯',
    'DK': '🇩🇰',
    'DM': '🇩🇲',
    'DO': '🇩🇴',
    'DZ': '🇩🇿',
    'EC': '🇪🇨',
    'EE': '🇪🇪',
    'EG': '🇪🇬',
    'ER': '🇪🇷',
    'ES': '🇪🇸',
    'ET': '🇪🇹',
    'FI': '🇫🇮',
    'FJ': '🇫🇯',
    'FM': '🇫🇲',
    'FR': '🇫🇷',
    'GA': '🇬🇦',
    'GB': '🇬🇧',
    'GD': '🇬🇩',
    'GE': '🇬🇪',
    'GH': '🇬🇭',
    'GM': '🇬🇲',
    'GN': '🇬🇳',
    'GQ': '🇬🇶',
    'GR': '🇬🇷',
    'GT': '🇬🇹',
    'GW': '🇬🇼',
    'GY': '🇬🇾',
    'HN': '🇭🇳',
    'HR': '🇭🇷',
    'HT': '🇭🇹',
    'HU': '🇭🇺',
    'ID': '🇮🇩',
    'IE': '🇮🇪',
    'IL': '🇮🇱',
    'IN': '🇮🇳',
    'IQ': '🇮🇶',
    'IR': '🇮🇷',
    'IS': '🇮🇸',
    'IT': '🇮🇹',
    'JM': '🇯🇲',
    'JO': '🇯🇴',
    'JP': '🇯🇵',
    'KE': '🇰🇪',
    'KG': '🇰🇬',
    'KH': '🇰🇭',
    'KI': '🇰🇮',
    'KM': '🇰🇲',
    'KN': '🇰🇳',
    'KP': '🇰🇵',
    'KR': '🇰🇷',
    'KW': '🇰🇼',
    'KZ': '🇰🇿',
    'LA': '🇱🇦',
    'LB': '🇱🇧',
    'LC': '🇱🇨',
    'LI': '🇱🇮',
    'LK': '🇱🇰',
    'LR': '🇱🇷',
    'LS': '🇱🇸',
    'LT': '🇱🇹',
    'LU': '🇱🇺',
    'LV': '🇱🇻',
    'LY': '🇱🇾',
    'MA': '🇲🇦',
    'MC': '🇲🇨',
    'MD': '🇲🇩',
    'ME': '🇲🇪',
    'MG': '🇲🇬',
    'MH': '🇲🇭',
    'MK': '🇲🇰',
    'ML': '🇲🇱',
    'MM': '🇲🇲',
    'MN': '🇲🇳',
    'MR': '🇲🇷',
    'MT': '🇲🇹',
    'MU': '🇲🇺',
    'MV': '🇲🇻',
    'MW': '🇲🇼',
    'MX': '🇲🇽',
    'MY': '🇲🇾',
    'MZ': '🇲🇿',
    'NA': '🇳🇦',
    'NE': '🇳🇪',
    'NG': '🇳🇬',
    'NI': '🇳🇮',
    'NL': '🇳🇱',
    'NO': '🇳🇴',
    'NP': '🇳🇵',
    'NR': '🇳🇷',
    'NZ': '🇳🇿',
    'OM': '🇴🇲',
    'PA': '🇵🇦',
    'PE': '🇵🇪',
    'PG': '🇵🇬',
    'PH': '🇵🇭',
    'PK': '🇵🇰',
    'PL': '🇵🇱',
    'PS': '🇵🇸',
    'PT': '🇵🇹',
    'PW': '🇵🇼',
    'PY': '🇵🇾',
    'QA': '🇶🇦',
    'RO': '🇷🇴',
    'RS': '🇷🇸',
    'RU': '🇷🇺',
    'RW': '🇷🇼',
    'SA': '🇸🇦',
    'SB': '🇸🇧',
    'SC': '🇸🇨',
    'SD': '🇸🇩',
    'SE': '🇸🇪',
    'SG': '🇸🇬',
    'SI': '🇸🇮',
    'SK': '🇸🇰',
    'SL': '🇸🇱',
    'SM': '🇸🇲',
    'SN': '🇸🇳',
    'SO': '🇸🇴',
    'SR': '🇸🇷',
    'SS': '🇸🇸',
    'ST': '🇸🇹',
    'SV': '🇸🇻',
    'SY': '🇸🇾',
    'SZ': '🇸🇿',
    'TD': '🇹🇩',
    'TG': '🇹🇬',
    'TH': '🇹🇭',
    'TJ': '🇹🇯',
    'TL': '🇹🇱',
    'TM': '🇹🇲',
    'TN': '🇹🇳',
    'TO': '🇹🇴',
    'TR': '🇹🇷',
    'TT': '🇹🇹',
    'TV': '🇹🇻',
    'TW': '🇹🇼',
    'TZ': '🇹🇿',
    'UA': '🇺🇦',
    'UG': '🇺🇬',
    'US': '🇺🇸',
    'UY': '🇺🇾',
    'UZ': '🇺🇿',
    'VA': '🇻🇦',
    'VC': '🇻🇨',
    'VE': '🇻🇪',
    'VN': '🇻🇳',
    'VU': '🇻🇺',
    'WS': '🇼🇸',
    'XK': '🇽🇰',
    'YE': '🇾🇪',
    'ZA': '🇿🇦',
    'ZM': '🇿🇲',
    'ZW': '🇿🇼',
}
    
    # ================================================
    # KEYBOARD BUILDERS
    # ================================================
    
    def get_main_menu_keyboard(self) -> InlineKeyboardMarkup:
        """Get main menu keyboard"""
        keyboard = [
            [
                InlineKeyboardButton(f"{self.PHONE} Get Number", callback_data="get_number"),
                InlineKeyboardButton(f"{self.MONEY} Balance", callback_data="balance")
            ],
            [
                InlineKeyboardButton(f"{self.WITHDRAW} Withdraw", callback_data="withdraw"),
                InlineKeyboardButton(f"{self.SUPPORT} Support", callback_data="support")
            ],
            [
                InlineKeyboardButton(f"{self.ADMIN} Admin Panel", callback_data="admin_panel")
            ]
        ]
        return InlineKeyboardMarkup(keyboard)
    
    def get_service_keyboard(self, services: List[Dict]) -> InlineKeyboardMarkup:
        """Get service selection keyboard"""
        keyboard = []
        row = []
        
        for service in services:
            name = service.get('name', '')
            traffic = service.get('traffic', 0)
            emoji = self.SERVICE_EMOJIS.get(name.lower(), '📱')
            
            button = InlineKeyboardButton(
                f"{emoji} {name.upper()} ({traffic}%)",
                callback_data=f"service_{name.lower()}"
            )
            row.append(button)
            
            if len(row) == 2:
                keyboard.append(row)
                row = []
        
        if row:
            keyboard.append(row)
        
        keyboard.append([
            InlineKeyboardButton(f"{self.BACK} Back", callback_data="main_menu")
        ])
        
        return InlineKeyboardMarkup(keyboard)
    
    def get_country_keyboard(self, countries: List[Dict], service: str) -> InlineKeyboardMarkup:
        """Get country selection keyboard"""
        keyboard = []
        row = []
        
        for country in countries:
            code = country.get('code', '').upper()
            name = country.get('name', 'Unknown')
            flag = self.COUNTRY_FLAGS.get(code, '🌍')
            
            button = InlineKeyboardButton(
                f"{flag} {name} ({code})",
                callback_data=f"country_{code}_{service}"
            )
            row.append(button)
            
            if len(row) == 2:
                keyboard.append(row)
                row = []
        
        if row:
            keyboard.append(row)
        
        keyboard.append([
            InlineKeyboardButton(f"{self.BACK} Back", callback_data="get_number")
        ])
        
        return InlineKeyboardMarkup(keyboard)
    
    def get_number_action_keyboard(self) -> InlineKeyboardMarkup:
        """Get number action keyboard"""
        keyboard = [
            [
                InlineKeyboardButton(f"{self.REFRESH} Change Number", callback_data="change_number"),
                InlineKeyboardButton(f"{self.COUNTRY} Change Country", callback_data="change_country")
            ],
            [
                InlineKeyboardButton(f"{self.GIFT} OTP Group", callback_data="otp_group"),
                InlineKeyboardButton(f"{self.BACK} Back", callback_data="main_menu")
            ]
        ]
        return InlineKeyboardMarkup(keyboard)
    
    def get_otp_received_keyboard(self) -> InlineKeyboardMarkup:
        """Get OTP received keyboard"""
        keyboard = [
            [
                InlineKeyboardButton(f"{self.PHONE} New Number", callback_data="get_number"),
                InlineKeyboardButton(f"{self.MONEY} Balance", callback_data="balance")
            ],
            [
                InlineKeyboardButton(f"{self.WITHDRAW} Withdraw", callback_data="withdraw"),
                InlineKeyboardButton(f"{self.BACK} Back", callback_data="main_menu")
            ]
        ]
        return InlineKeyboardMarkup(keyboard)
    
    def get_balance_keyboard(self) -> InlineKeyboardMarkup:
        """Get balance keyboard"""
        keyboard = [
            [
                InlineKeyboardButton(f"{self.WITHDRAW} Withdraw", callback_data="withdraw"),
                InlineKeyboardButton(f"{self.BACK} Back", callback_data="main_menu")
            ]
        ]
        return InlineKeyboardMarkup(keyboard)
    
    def get_withdraw_method_keyboard(self) -> InlineKeyboardMarkup:
        """Get withdraw method keyboard"""
        keyboard = [
            [
                InlineKeyboardButton("💳 Bkash", callback_data="withdraw_method_bkash"),
                InlineKeyboardButton("💳 Nagad", callback_data="withdraw_method_nagad")
            ],
            [
                InlineKeyboardButton(f"{self.SUPPORT} Support", callback_data="support"),
                InlineKeyboardButton(f"{self.BACK} Back", callback_data="main_menu")
            ]
        ]
        return InlineKeyboardMarkup(keyboard)
    
    def get_support_keyboard(self) -> InlineKeyboardMarkup:
        """Get support keyboard"""
        keyboard = [
            [
                InlineKeyboardButton(f"{self.BACK} Back", callback_data="main_menu")
            ]
        ]
        return InlineKeyboardMarkup(keyboard)
    
    def get_force_join_keyboard(self, channel_link: str) -> InlineKeyboardMarkup:
        """Get force join keyboard"""
        keyboard = [
            [
                InlineKeyboardButton(f"{self.LOCK} Join Channel", url=channel_link)
            ],
            [
                InlineKeyboardButton(f"{self.REFRESH} Check Again", callback_data="main_menu")
            ]
        ]
        return InlineKeyboardMarkup(keyboard)
    
    def get_otp_group_keyboard(self) -> InlineKeyboardMarkup:
        """Get OTP group keyboard"""
        keyboard = [
            [
                InlineKeyboardButton(f"{self.GIFT} Join OTP Group", callback_data="otp_group_join")
            ],
            [
                InlineKeyboardButton(f"{self.BACK} Back", callback_data="main_menu")
            ]
        ]
        return InlineKeyboardMarkup(keyboard)
    
    def get_back_keyboard(self) -> InlineKeyboardMarkup:
        """Get simple back keyboard"""
        keyboard = [
            [
                InlineKeyboardButton(f"{self.BACK} Back", callback_data="main_menu")
            ]
        ]
        return InlineKeyboardMarkup(keyboard)
    
    def get_help_keyboard(self) -> InlineKeyboardMarkup:
        """Get help keyboard"""
        keyboard = [
            [
                InlineKeyboardButton(f"{self.BACK} Back", callback_data="main_menu")
            ]
        ]
        return InlineKeyboardMarkup(keyboard)
    
    # ================================================
    # ADMIN KEYBOARDS
    # ================================================
    
    def get_admin_main_menu_keyboard(self) -> InlineKeyboardMarkup:
        """Get admin main menu keyboard"""
        keyboard = [
            [
                InlineKeyboardButton(f"{self.USER} User Management", callback_data="user_management"),
                InlineKeyboardButton(f"{self.SETTINGS} System Config", callback_data="system_config")
            ],
            [
                InlineKeyboardButton(f"{self.BACK} Back", callback_data="main_menu")
            ]
        ]
        return InlineKeyboardMarkup(keyboard)
    
    def get_user_management_keyboard(self) -> InlineKeyboardMarkup:
        """Get user management keyboard"""
        keyboard = [
            [
                InlineKeyboardButton(f"{self.BROADCAST} Broadcast", callback_data="broadcast"),
                InlineKeyboardButton(f"{self.MAINTENANCE} Maintenance", callback_data="maintenance")
            ],
            [
                InlineKeyboardButton(f"{self.WITHDRAW} Withdraw A/R", callback_data="withdraw_ar"),
                InlineKeyboardButton(f"{self.BACK} Back", callback_data="admin_panel")
            ]
        ]
        return InlineKeyboardMarkup(keyboard)
    
    def get_system_config_keyboard(self) -> InlineKeyboardMarkup:
        """Get system config keyboard"""
        keyboard = [
            [
                InlineKeyboardButton("📢 Force Join", callback_data="force_join"),
                InlineKeyboardButton("📢 OTP Group", callback_data="otp_group_config")
            ],
            [
                InlineKeyboardButton(f"{self.COUNTRY} Country Manager", callback_data="country_manager"),
                InlineKeyboardButton(f"{self.SERVICE} Service Manager", callback_data="service_manager")
            ],
            [
                InlineKeyboardButton(f"{self.KEY} API Key", callback_data="api_key"),
                InlineKeyboardButton(f"{self.MONEY} Rate Fix", callback_data="rate_fix")
            ],
            [
                InlineKeyboardButton(f"{self.BACK} Back", callback_data="admin_panel")
            ]
        ]
        return InlineKeyboardMarkup(keyboard)
    
    def get_admin_back_keyboard(self) -> InlineKeyboardMarkup:
        """Get admin back keyboard"""
        keyboard = [
            [
                InlineKeyboardButton(f"{self.BACK} Back", callback_data="admin_panel")
            ]
        ]
        return InlineKeyboardMarkup(keyboard)
    
    def get_maintenance_keyboard(self, is_enabled: bool) -> InlineKeyboardMarkup:
        """Get maintenance keyboard"""
        status = f"{self.SUCCESS} ON" if is_enabled else f"{self.ERROR} OFF"
        color = "🟢" if is_enabled else "🔴"
        
        keyboard = [
            [
                InlineKeyboardButton(
                    f"{color} Toggle Maintenance",
                    callback_data="toggle_maintenance"
                )
            ],
            [
                InlineKeyboardButton(f"{self.BACK} Back", callback_data="user_management")
            ]
        ]
        return InlineKeyboardMarkup(keyboard)
    
    def get_withdraw_action_keyboard(self, request_id: str) -> InlineKeyboardMarkup:
        """Get withdraw action keyboard"""
        keyboard = [
            [
                InlineKeyboardButton(
                    f"{self.SUCCESS} Approve",
                    callback_data=f"approve_withdraw_{request_id}"
                ),
                InlineKeyboardButton(
                    f"{self.ERROR} Reject",
                    callback_data=f"reject_withdraw_{request_id}"
                )
            ],
            [
                InlineKeyboardButton(f"{self.BACK} Back", callback_data="withdraw_ar")
            ]
        ]
        return InlineKeyboardMarkup(keyboard)
    
    def get_force_join_config_keyboard(self) -> InlineKeyboardMarkup:
        """Get force join config keyboard"""
        keyboard = [
            [
                InlineKeyboardButton("📝 Set Channel ID", callback_data="set_force_join_id"),
                InlineKeyboardButton("🔗 Set Channel Link", callback_data="set_force_join_link")
            ],
            [
                InlineKeyboardButton(f"{self.BACK} Back", callback_data="system_config")
            ]
        ]
        return InlineKeyboardMarkup(keyboard)
    
    def get_otp_group_config_keyboard(self) -> InlineKeyboardMarkup:
        """Get OTP group config keyboard"""
        keyboard = [
            [
                InlineKeyboardButton("📝 Set Group ID", callback_data="set_otp_group_id")
            ],
            [
                InlineKeyboardButton(f"{self.BACK} Back", callback_data="system_config")
            ]
        ]
        return InlineKeyboardMarkup(keyboard)
    
    def get_api_key_config_keyboard(self) -> InlineKeyboardMarkup:
        """Get API key config keyboard"""
        keyboard = [
            [
                InlineKeyboardButton("📝 Update API Key", callback_data="set_api_key")
            ],
            [
                InlineKeyboardButton(f"{self.BACK} Back", callback_data="system_config")
            ]
        ]
        return InlineKeyboardMarkup(keyboard)
    
    def get_rate_config_keyboard(self) -> InlineKeyboardMarkup:
        """Get rate config keyboard"""
        keyboard = [
            [
                InlineKeyboardButton("📝 Update OTP Rate", callback_data="set_otp_rate")
            ],
            [
                InlineKeyboardButton(f"{self.BACK} Back", callback_data="system_config")
            ]
        ]
        return InlineKeyboardMarkup(keyboard)
    
    def get_country_manager_keyboard(self) -> InlineKeyboardMarkup:
        """Get country manager keyboard"""
        keyboard = [
            [
                InlineKeyboardButton("➕ Add Country", callback_data="add_country"),
                InlineKeyboardButton("🗑️ Remove Country", callback_data="remove_country")
            ],
            [
                InlineKeyboardButton(f"{self.BACK} Back", callback_data="system_config")
            ]
        ]
        return InlineKeyboardMarkup(keyboard)
    
    def get_service_manager_keyboard(self) -> InlineKeyboardMarkup:
        """Get service manager keyboard"""
        keyboard = [
            [
                InlineKeyboardButton("➕ Add Service", callback_data="add_service"),
                InlineKeyboardButton("🗑️ Remove Service", callback_data="remove_service")
            ],
            [
                InlineKeyboardButton(f"{self.BACK} Back", callback_data="system_config")
            ]
        ]
        return InlineKeyboardMarkup(keyboard)
    
    def get_range_manager_keyboard(self, service: str, ranges: List) -> InlineKeyboardMarkup:
        """Get range manager keyboard"""
        keyboard = []
        
        # Show existing ranges
        for range_data in ranges:
            range_str = range_data.get('range', '')
            keyboard.append([
                InlineKeyboardButton(
                    f"🗑️ {range_str}",
                    callback_data=f"remove_range_{range_data.get('rid')}_{service}"
                )
            ])
        
        # Add range button
        keyboard.append([
            InlineKeyboardButton("➕ Add Range", callback_data="add_range")
        ])
        
        keyboard.append([
            InlineKeyboardButton(f"{self.BACK} Back", callback_data="service_manager")
        ])
        
        return InlineKeyboardMarkup(keyboard)
    
    def get_broadcast_confirm_keyboard(self) -> InlineKeyboardMarkup:
        """Get broadcast confirm keyboard"""
        keyboard = [
            [
                InlineKeyboardButton(f"{self.SUCCESS} Send", callback_data="confirm_broadcast"),
                InlineKeyboardButton(f"{self.ERROR} Cancel", callback_data="cancel_broadcast")
            ]
        ]
        return InlineKeyboardMarkup(keyboard)
    
    # ================================================
    # FORMATTING FUNCTIONS
    # ================================================
    
    def format_welcome_message(self, first_name: str, user_id: int, balance: float) -> str:
        """Format welcome message"""
        return f"""
👋 **𝐖𝐄𝐋𝐂𝐎𝐌𝐄** {self.UNICORN} **{first_name.upper()}**!

━━━━━━━━━━━━━━━━━━━━━━━━━━━
{self.ROCKET} **𝐈𝐧𝐟𝐢𝐧𝐢𝐭𝐲 𝐗 𝐍𝐮𝐦𝐛𝐞𝐫 𝐁𝐨𝐭**
📱 **𝐘𝐨𝐮𝐫 𝐏𝐫𝐞𝐦𝐢𝐮𝐦 𝐎𝐓𝐏 𝐏𝐚𝐫𝐭𝐧𝐞𝐫**
━━━━━━━━━━━━━━━━━━━━━━━━━━━

{self.STAR} **Get Free Numbers For Verification**
{self.MONEY} **Earn 0.40 TK Per OTP**
{self.WITHDRAW} **Instant Withdraw (Min 50 TK)**

━━━━━━━━━━━━━━━━━━━━━━━━━━━
📋 **𝐔𝐬𝐞 𝐓𝐡𝐞 𝐌𝐞𝐧𝐮 𝐁𝐞𝐥𝐨𝐰:**
━━━━━━━━━━━━━━━━━━━━━━━━━━━
{self.UNICORN} @Infinity_X_Number_Bot
"""
    
    def format_service_selection(self, services: List[Dict]) -> str:
        """Format service selection message"""
        text = f"""
📋 **𝐒𝐄𝐋𝐄𝐂𝐓 𝐒𝐄𝐑𝐕𝐈𝐂𝐄**
━━━━━━━━━━━━━━━━━━━━━━━━━━━
"""
        for service in services:
            name = service.get('name', '')
            traffic = service.get('traffic', 0)
            emoji = self.SERVICE_EMOJIS.get(name.lower(), '📱')
            text += f"{emoji} **{name.upper()}** ({traffic}%)\n"
        
        text += f"""
━━━━━━━━━━━━━━━━━━━━━━━━━━━
{self.UNICORN} @Infinity_X_Number_Bot
"""
        return text
    
    def format_country_selection(self, service: str, countries: List[Dict]) -> str:
        """Format country selection message"""
        text = f"""
🌍 **𝐒𝐄𝐋𝐄𝐂𝐓 𝐂𝐎𝐔𝐍𝐓𝐑𝐘**
━━━━━━━━━━━━━━━━━━━━━━━━━━━
📋 **Service:** {service.upper()}
━━━━━━━━━━━━━━━━━━━━━━━━━━━
"""
        return text
    
    def format_numbers_display(self, service: str, country_code: str, numbers: List[Dict]) -> str:
        """Format numbers display message"""
        flag = self.COUNTRY_FLAGS.get(country_code.upper(), '🌍')
        
        text = f"""
✅ **{service.upper()} NUMBERS**
━━━━━━━━━━━━━━━━━━━━━━━━━━━
{flag} **{country_code.upper()}**
━━━━━━━━━━━━━━━━━━━━━━━━━━━
"""
        
        for i, number_data in enumerate(numbers, 1):
            number = number_data.get('number', '')
            operator = number_data.get('operator', 'Unknown')
            text += f"{self.PHONE} `{number}`\n"
            text += f"  📡 {operator}\n\n"
        
        text += f"""
━━━━━━━━━━━━━━━━━━━━━━━━━━━
⏳ **Waiting For OTP...**
🔄 Checking every 3 seconds
━━━━━━━━━━━━━━━━━━━━━━━━━━━
{self.UNICORN} @Infinity_X_Number_Bot
"""
        return text
    
    def format_otp_received(self, number: str, code: str, rate: float, balance: float) -> str:
        """Format OTP received message"""
        return f"""
🔑 **𝐎𝐓𝐏 𝐑𝐄𝐂𝐄𝐈𝐕𝐄𝐃!** {self.UNICORN}
━━━━━━━━━━━━━━━━━━━━━━━━━━━
📱 **Number:** `{number}`

🔑 **Code:** `{code}`
💰 **Earned:** +{rate:.2f} TK
💵 **Total:** {balance:.2f} TK
━━━━━━━━━━━━━━━━━━━━━━━━━━━
📌 **Tap to Copy:** `{code}`
━━━━━━━━━━━━━━━━━━━━━━━━━━━
{self.UNICORN} @Infinity_X_Number_Bot
"""
    
    def format_otp_group_forward(self, number: str, code: str, username: str, service: str, country: str) -> str:
        """Format OTP group forward message"""
        flag = self.COUNTRY_FLAGS.get(country.upper(), '🌍')
        
        return f"""
✅ {flag} **{country}** | **{service.upper()}**
━━━━━━━━━━━━━━━━━━━━━━━━━━━
📱 `{number}`
━━━━━━━━━━━━━━━━━━━━━━━━━━━
🔑 **Code:** `{code}` 🕐 {datetime.now().strftime('%I:%M %p')}
━━━━━━━━━━━━━━━━━━━━━━━━━━━
👤 **User:** {username}
💰 **Earned:** +0.40 TK
━━━━━━━━━━━━━━━━━━━━━━━━━━━
{self.UNICORN} @Infinity_X_Number_Bot
"""
    
    def format_balance_display(self, name: str, joined: str, otp_count: int, balance: float, earned: float, withdrawn: float) -> str:
        """Format balance display message"""
        return f"""
👤 **𝐌𝐘 𝐁𝐀𝐋𝐀𝐍𝐂𝐄**
━━━━━━━━━━━━━━━━━━━━━━━━━━━
👤 **Name:** {name}
🕐 **Joined:** {joined}
📱 **Total OTP:** {otp_count}
━━━━━━━━━━━━━━━━━━━━━━━━━━━
💰 **Total:** {balance:.2f} TK
💹 **Earned:** {earned:.2f} TK
💸 **Withdrawn:** {withdrawn:.2f} TK
━━━━━━━━━━━━━━━━━━━━━━━━━━━
{self.UNICORN} @Infinity_X_Number_Bot
"""
    
    def format_withdraw_menu(self, balance: float, min_withdraw: float) -> str:
        """Format withdraw menu message"""
        return f"""
💳 **𝐖𝐈𝐓𝐇𝐃𝐑𝐀𝐖 𝐌𝐄𝐍𝐔**
━━━━━━━━━━━━━━━━━━━━━━━━━━━
**Minimum:** {min_withdraw:.0f} TK
**Your Balance:** {balance:.2f} TK
━━━━━━━━━━━━━━━━━━━━━━━━━━━
{self.UNICORN} @Infinity_X_Number_Bot
"""
    
    def format_withdraw_amount_input(self, method: str, balance: float, min_withdraw: float) -> str:
        """Format withdraw amount input message"""
        return f"""
💳 **{method.upper()} WITHDRAW**
━━━━━━━━━━━━━━━━━━━━━━━━━━━
**Method:** {method.upper()}
**Minimum:** {min_withdraw:.0f} TK
**Your Balance:** {balance:.2f} TK
━━━━━━━━━━━━━━━━━━━━━━━━━━━
📝 **Please Enter Amount:**
━━━━━━━━━━━━━━━━━━━━━━━━━━━
{self.UNICORN} @Infinity_X_Number_Bot
"""
    
    def format_withdraw_success(self, amount: float, method: str) -> str:
        """Format withdraw success message"""
        return f"""
✅ **𝐖𝐈𝐓𝐇𝐃𝐑𝐀𝐖 𝐑𝐄𝐐𝐔𝐄𝐒𝐓 𝐒𝐔𝐁𝐌𝐈𝐓𝐓𝐄𝐃!**
━━━━━━━━━━━━━━━━━━━━━━━━━━━
💰 **Amount:** {amount:.2f} TK
📱 **Method:** {method.upper()}
🕐 **Time:** {datetime.now().strftime('%I:%M %p')}
━━━━━━━━━━━━━━━━━━━━━━━━━━━
📌 **Wait For Admin Approval**
━━━━━━━━━━━━━━━━━━━━━━━━━━━
{self.UNICORN} @Infinity_X_Number_Bot
"""
    
    def format_insufficient_balance(self, balance: float, min_withdraw: float) -> str:
        """Format insufficient balance message"""
        return f"""
❌ **𝐈𝐍𝐒𝐔𝐅𝐅𝐈𝐂𝐈𝐄𝐍𝐓 𝐁𝐀𝐋𝐀𝐍𝐂𝐄!**
━━━━━━━━━━━━━━━━━━━━━━━━━━━
💰 **Your Balance:** {balance:.2f} TK
💳 **Minimum Withdraw:** {min_withdraw:.0f} TK
━━━━━━━━━━━━━━━━━━━━━━━━━━━
📌 **Earn more by getting OTPs!**
━━━━━━━━━━━━━━━━━━━━━━━━━━━
{self.UNICORN} @Infinity_X_Number_Bot
"""
    
    def format_maintenance_mode(self) -> str:
        """Format maintenance mode message"""
        return f"""
🔧 **𝐌𝐀𝐈𝐍𝐓𝐄𝐍𝐀𝐍𝐂𝐄 𝐌𝐎𝐃𝐄**
━━━━━━━━━━━━━━━━━━━━━━━━━━━
{self.WARNING} The bot is currently under maintenance.

🕐 Please try again later.

━━━━━━━━━━━━━━━━━━━━━━━━━━━
{self.UNICORN} @Infinity_X_Number_Bot
"""
    
    def format_broadcast_input(self) -> str:
        """Format broadcast input message"""
        return f"""
📢 **𝐀𝐃𝐌𝐈𝐍 𝐁𝐑𝐎𝐀𝐃𝐂𝐀𝐒𝐓 𝐒𝐘𝐒𝐓𝐄𝐌 (PRO)**
━━━━━━━━━━━━━━━━━━━━━━━━━━━
💬 **আপনি এখন যা পাঠাবেন –**
তা সকল ইউজারের কাছে প্রফেশনাল ক্যাপশনসহ চলে যাবে।

━━━━━━━━━━━━━━━━━━━━━━━━━━━
📝 **Type your message below:**
━━━━━━━━━━━━━━━━━━━━━━━━━━━
{self.UNICORN} @Infinity_X_Number_Bot
"""
    
    def format_broadcast_preview(self, message: str) -> str:
        """Format broadcast preview message"""
        return f"""
📢 **𝐁𝐑𝐎𝐀𝐃𝐂𝐀𝐒𝐓 𝐏𝐑𝐄𝐕𝐈𝐄𝐖**
━━━━━━━━━━━━━━━━━━━━━━━━━━━
{self.format_broadcast_message(message)}
━━━━━━━━━━━━━━━━━━━━━━━━━━━
👥 **Total Users:** 
━━━━━━━━━━━━━━━━━━━━━━━━━━━
"""
    
    def format_broadcast_message(self, text: str) -> str:
        """Format broadcast message"""
        return f"""
📢 **𝐀𝐃𝐌𝐈𝐍 𝐍𝐎𝐓𝐈𝐂𝐄:**

━━━━━━━━━━━━━━━━━━━━━━━━━━━
{text}
━━━━━━━━━━━━━━━━━━━━━━━━━━━

📌 **Click To Copy:** {self._extract_range(text)}
━━━━━━━━━━━━━━━━━━━━━━━━━━━
{self.UNICORN} @Infinity_X_Number_Bot
"""
    
    def _extract_range(self, text: str) -> str:
        """Extract range from text"""
        match = re.search(r'\b\d{3,6}XXX?\b', text)
        return match.group() if match else "N/A"
    
    def format_broadcast_report(self, sent: int, failed: int) -> str:
        """Format broadcast report"""
        return f"""
✅ **𝐁𝐑𝐎𝐀𝐃𝐂𝐀𝐒𝐓 𝐂𝐎𝐌𝐏𝐋𝐄𝐓𝐄𝐃!**
━━━━━━━━━━━━━━━━━━━━━━━━━━━
📤 **Total Sent:** {sent}
❌ **Failed:** {failed}
━━━━━━━━━━━━━━━━━━━━━━━━━━━
{self.UNICORN} @Infinity_X_Number_Bot
"""
    
    def format_force_join_required(self, channel_link: str) -> str:
        """Format force join required message"""
        return f"""
🔒 **𝐀𝐂𝐂𝐄𝐒𝐒 𝐑𝐄𝐒𝐓𝐑𝐈𝐂𝐓𝐄𝐃!**

━━━━━━━━━━━━━━━━━━━━━━━━━━━
📌 **Please Join Our Channel First!**

📢 **𝐈𝐧𝐟𝐢𝐧𝐢𝐭𝐲 ✘ 𝐄𝐚𝐫𝐧𝐢𝐧𝐠**
🔗 {channel_link}

✅ **After Joining, Click /start Again**
━━━━━━━━━━━━━━━━━━━━━━━━━━━
{self.UNICORN} @Infinity_X_Number_Bot
"""
    
    def format_admin_welcome(self) -> str:
        """Format admin welcome message"""
        return f"""
⌬━━━━━━━━━━━━━━━━━━━━━━⌬
   **𝐖𝐄𝐋𝐂𝐎𝐌𝐄 𝐀𝐃𝐌𝐈𝐍 𝐒𝐘𝐒𝐓𝐄𝐌 𝐂𝐄𝐍𝐓𝐑𝐀𝐋**
⌬━━━━━━━━━━━━━━━━━━━━━━⌬
{self.UNICORN} @Infinity_X_Number_Bot
"""
    
    def format_user_management_menu(self, total: int, active: int) -> str:
        """Format user management menu"""
        return f"""
👥 **𝐔𝐒𝐄𝐑 𝐌𝐀𝐍𝐀𝐆𝐄𝐌𝐄𝐍𝐓**
━━━━━━━━━━━━━━━━━━━━━━━━━━━
👤 **Total Users:** {total}
🟢 **Active Users:** {active}
━━━━━━━━━━━━━━━━━━━━━━━━━━━
{self.UNICORN} @Infinity_X_Number_Bot
"""
    
    def format_system_config_menu(self) -> str:
        """Format system config menu"""
        return f"""
⚙️ **𝐒𝐘𝐒𝐓𝐄𝐌 𝐂𝐎𝐍𝐅𝐈𝐆𝐔𝐑𝐀𝐓𝐈𝐎𝐍**
━━━━━━━━━━━━━━━━━━━━━━━━━━━
{self.UNICORN} @Infinity_X_Number_Bot
"""
    
    def format_force_join_config(self, channel_id: str, channel_link: str) -> str:
        """Format force join config"""
        status = f"{self.SUCCESS} Set" if channel_id else f"{self.ERROR} Not Set"
        
        return f"""
📢 **𝐅𝐎𝐑𝐂𝐄 𝐉𝐎𝐈𝐍 𝐂𝐎𝐍𝐅𝐈𝐆**
━━━━━━━━━━━━━━━━━━━━━━━━━━━
📎 **Channel ID:** {channel_id or 'Not Set'} {status}
🔗 **Channel Link:** {channel_link or 'Not Set'}
━━━━━━━━━━━━━━━━━━━━━━━━━━━
{self.UNICORN} @Infinity_X_Number_Bot
"""
    
    def format_force_join_configured(self) -> str:
        """Format force join configured message"""
        return f"""
✅ **𝐅𝐎𝐑𝐂𝐄 𝐉𝐎𝐈𝐍 𝐂𝐎𝐍𝐅𝐈𝐆𝐔𝐑𝐄𝐃!**
━━━━━━━━━━━━━━━━━━━━━━━━━━━
📢 Channel/Group ID And Link Set Successfully!
━━━━━━━━━━━━━━━━━━━━━━━━━━━
{self.UNICORN} @Infinity_X_Number_Bot
"""
    
    def format_otp_group_config(self, group_id: str) -> str:
        """Format OTP group config"""
        status = f"{self.SUCCESS} Set" if group_id else f"{self.ERROR} Not Set"
        
        return f"""
📢 **𝐎𝐓𝐏 𝐆𝐑𝐎𝐔𝐏 𝐂𝐎𝐍𝐅𝐈𝐆**
━━━━━━━━━━━━━━━━━━━━━━━━━━━
📎 **Group ID:** {group_id or 'Not Set'} {status}
━━━━━━━━━━━━━━━━━━━━━━━━━━━
{self.UNICORN} @Infinity_X_Number_Bot
"""
    
    def format_api_key_config(self, api_key: str) -> str:
        """Format API key config"""
        status = f"{self.SUCCESS} Set" if api_key else f"{self.ERROR} Not Set"
        hidden_key = f"{api_key[:6]}...{api_key[-4:]}" if api_key else 'Not Set'
        
        return f"""
🔑 **𝐀𝐏𝐈 𝐊𝐄𝐘 𝐂𝐎𝐍𝐅𝐈𝐆**
━━━━━━━━━━━━━━━━━━━━━━━━━━━
📎 **API Key:** {hidden_key} {status}
━━━━━━━━━━━━━━━━━━━━━━━━━━━
{self.UNICORN} @Infinity_X_Number_Bot
"""
    
    def format_rate_config(self, rate: float, min_withdraw: float, cooldown: int) -> str:
        """Format rate config"""
        return f"""
💰 **𝐑𝐀𝐓𝐄 𝐂𝐎𝐍𝐅𝐈𝐆𝐔𝐑𝐀𝐓𝐈𝐎𝐍**
━━━━━━━━━━━━━━━━━━━━━━━━━━━
🔑 **OTP Rate:** {rate:.2f} TK
💳 **Min Withdraw:** {min_withdraw:.0f} TK
⏱️ **Cooldown:** {cooldown}s
━━━━━━━━━━━━━━━━━━━━━━━━━━━
{self.UNICORN} @Infinity_X_Number_Bot
"""
    
    def format_country_manager(self, countries: List, active: List) -> str:
        """Format country manager"""
        return f"""
🌍 **𝐂𝐎𝐔𝐍𝐓𝐑𝐘 𝐌𝐀𝐍𝐀𝐆𝐄𝐑**
━━━━━━━━━━━━━━━━━━━━━━━━━━━
📊 **Total Countries:** {len(countries)}
🟢 **Active:** {len(active)}
━━━━━━━━━━━━━━━━━━━━━━━━━━━
{self.UNICORN} @Infinity_X_Number_Bot
"""
    
    def format_service_manager(self, services: List, active: List) -> str:
        """Format service manager"""
        return f"""
📋 **𝐒𝐄𝐑𝐕𝐈𝐂𝐄 𝐌𝐀𝐍𝐀𝐆𝐄𝐑**
━━━━━━━━━━━━━━━━━━━━━━━━━━━
📊 **Total Services:** {len(services)}
🟢 **Active:** {len(active)}
━━━━━━━━━━━━━━━━━━━━━━━━━━━
{self.UNICORN} @Infinity_X_Number_Bot
"""
    
    def format_range_manager(self, service: str, ranges: List) -> str:
        """Format range manager"""
        text = f"""
📎 **{service.upper()} RANGE MANAGER**
━━━━━━━━━━━━━━━━━━━━━━━━━━━
"""
        for r in ranges:
            text += f"  {self.RANGE} {r.get('range', '')}\n"
        
        text += f"""
━━━━━━━━━━━━━━━━━━━━━━━━━━━
{self.UNICORN} @Infinity_X_Number_Bot
"""
        return text
    
    def format_range_added(self, service: str, range_str: str) -> str:
        """Format range added message"""
        return f"""
✅ **𝐑𝐀𝐍𝐆𝐄 𝐀𝐃𝐃𝐄𝐃!**
━━━━━━━━━━━━━━━━━━━━━━━━━━━
📋 **Service:** {service.upper()}
📎 **Range:** {range_str}
━━━━━━━━━━━━━━━━━━━━━━━━━━━
{self.UNICORN} @Infinity_X_Number_Bot
"""
    
    def format_support_info(self) -> str:
        """Format support info"""
        return f"""
🆘 **𝐒𝐔𝐏𝐏𝐎𝐑𝐓 𝐈𝐍𝐅𝐎**
━━━━━━━━━━━━━━━━━━━━━━━━━━━
📌 **For any issues, contact:**

👤 **Admin:** @YourAdminUsername
📱 **Support Group:** t.me/YourSupportGroup
━━━━━━━━━━━━━━━━━━━━━━━━━━━
{self.UNICORN} @Infinity_X_Number_Bot
"""
    
    def format_withdraw_request_display(self, request: Dict) -> str:
        """Format withdraw request display"""
        user_id = request.get('user_id')
        username = request.get('username', 'Unknown')
        amount = request.get('amount', 0)
        method = request.get('method', 'Unknown')
        account = request.get('account', 'N/A')
        time_str = request.get('created_at', datetime.now()).strftime('%I:%M %p')
        
        return f"""
💳 **𝐖𝐈𝐓𝐇𝐃𝐑𝐀𝐖 𝐑𝐄𝐐𝐔𝐄𝐒𝐓**
━━━━━━━━━━━━━━━━━━━━━━━━━━━
👤 {username} (ID: {user_id})
💰 {amount:.2f} TK
📱 {method.upper()}
📝 {account}
🕐 {time_str}
━━━━━━━━━━━━━━━━━━━━━━━━━━━
"""
    
    def format_withdraw_approved(self, amount: float, method: str) -> str:
        """Format withdraw approved message for user"""
        return f"""
✅ **𝐖𝐈𝐓𝐇𝐃𝐑𝐀𝐖 𝐂𝐎𝐍𝐅𝐈𝐑𝐌𝐄𝐃!**
━━━━━━━━━━━━━━━━━━━━━━━━━━━
💰 {amount:.2f} TK Successfully Paid
📱 Method: {method.upper()}
━━━━━━━━━━━━━━━━━━━━━━━━━━━
{self.UNICORN} @Infinity_X_Number_Bot
"""
    
    def format_withdraw_rejected(self, amount: float, method: str) -> str:
        """Format withdraw rejected message for user"""
        return f"""
❌ **𝐖𝐈𝐓𝐇𝐃𝐑𝐀𝐖 𝐑𝐄𝐐𝐔𝐄𝐒𝐓 𝐑𝐄𝐉𝐄𝐂𝐓𝐄𝐃!**
━━━━━━━━━━━━━━━━━━━━━━━━━━━
💰 {amount:.2f} TK
📱 Method: {method.upper()}
━━━━━━━━━━━━━━━━━━━━━━━━━━━
📌 Please contact support for more info.
━━━━━━━━━━━━━━━━━━━━━━━━━━━
{self.UNICORN} @Infinity_X_Number_Bot
"""
    
    def format_bot_status(self, stats: Dict) -> str:
        """Format bot status message"""
        return f"""
📊 **𝐁𝐎𝐓 𝐒𝐓𝐀𝐓𝐔𝐒**
━━━━━━━━━━━━━━━━━━━━━━━━━━━
👥 **Total Users:** {stats.get('total_users', 0)}
🟢 **Active Users:** {stats.get('active_users', 0)}
💰 **Total Balance:** {stats.get('total_balance', 0):.2f} TK
📱 **Today's OTP:** {stats.get('today_otp', 0)}
💳 **Pending Withdraws:** {stats.get('pending_withdraws', 0)}
━━━━━━━━━━━━━━━━━━━━━━━━━━━
{self.UNICORN} @Infinity_X_Number_Bot
"""
    
    def format_maintenance_menu(self, is_enabled: bool) -> str:
        """Format maintenance menu"""
        status = f"{self.SUCCESS} ON" if is_enabled else f"{self.ERROR} OFF"
        color = "🟢" if is_enabled else "🔴"
        
        return f"""
🔧 **𝐌𝐀𝐈𝐍𝐓𝐄𝐍𝐀𝐍𝐂𝐄 𝐌𝐎𝐃𝐄**
━━━━━━━━━━━━━━━━━━━━━━━━━━━
Status: {color} {status}
━━━━━━━━━━━━━━━━━━━━━━━━━━━
{self.UNICORN} @Infinity_X_Number_Bot
"""
    
    def format_maintenance_toggled(self, is_enabled: bool) -> str:
        """Format maintenance toggled message"""
        status = "ENABLED" if is_enabled else "DISABLED"
        emoji = self.SUCCESS if is_enabled else self.ERROR
        
        return f"""
{emoji} **𝐌𝐀𝐈𝐍𝐓𝐄𝐍𝐀𝐍𝐂𝐄 𝐌𝐎𝐃𝐄 {status}!**
━━━━━━━━━━━━━━━━━━━━━━━━━━━
📌 Maintenance mode has been {status}.
━━━━━━━━━━━━━━━━━━━━━━━━━━━
{self.UNICORN} @Infinity_X_Number_Bot
"""
    
    def format_withdraw_account_input(self, method: str, amount: float) -> str:
        """Format withdraw account input message"""
        return f"""
📝 **𝐄𝐍𝐓𝐄𝐑 {method.upper()} 𝐀𝐂𝐂𝐎𝐔𝐍𝐓**
━━━━━━━━━━━━━━━━━━━━━━━━━━━
💰 Amount: {amount:.2f} TK
📱 Method: {method.upper()}

Please send your {method.upper()} account number:
━━━━━━━━━━━━━━━━━━━━━━━━━━━
{self.UNICORN} @Infinity_X_Number_Bot
"""
    
    def format_admin_withdraw_notification(self, user_id: int, username: str, amount: float, method: str, account: str) -> str:
        """Format admin withdraw notification"""
        return f"""
{self.BELL} **𝐍𝐄𝐖 𝐖𝐈𝐓𝐇𝐃𝐑𝐀𝐖 𝐑𝐄𝐐𝐔𝐄𝐒𝐓!**
━━━━━━━━━━━━━━━━━━━━━━━━━━━
👤 User: {username} (ID: {user_id})
💰 Amount: {amount:.2f} TK
📱 Method: {method.upper()}
📝 Account: {account}
━━━━━━━━━━━━━━━━━━━━━━━━━━━
📌 Go to Admin Panel to approve/reject.
━━━━━━━━━━━━━━━━━━━━━━━━━━━
"""
    
    def format_help_text(self) -> str:
        """Format help text"""
        return f"""
🆘 **𝐇𝐄𝐋𝐏 𝐂𝐄𝐍𝐓𝐄𝐑**
━━━━━━━━━━━━━━━━━━━━━━━━━━━
📌 **Available Commands:**

/start - Start the bot
/help - Show this help
/balance - Check your balance
/withdraw - Withdraw money
/admin - Admin panel (Admins only)
/status - Bot status

━━━━━━━━━━━━━━━━━━━━━━━━━━━
📌 **How to earn:**
1. Click "Get Number"
2. Select Service
3. Select Country
4. Get Numbers
5. Wait for OTP
6. Earn 0.40 TK per OTP

━━━━━━━━━━━━━━━━━━━━━━━━━━━
📌 **Minimum Withdraw:** 50 TK

━━━━━━━━━━━━━━━━━━━━━━━━━━━
{self.UNICORN} @Infinity_X_Number_Bot
"""
    
    def get_country_name(self, code: str) -> str:
        """Get country name from code"""
        country_map = {
    'AD': 'Andorra',
    'AE': 'United Arab Emirates',
    'AF': 'Afghanistan',
    'AG': 'Antigua and Barbuda',
    'AL': 'Albania',
    'AM': 'Armenia',
    'AO': 'Angola',
    'AR': 'Argentina',
    'AT': 'Austria',
    'AU': 'Australia',
    'AZ': 'Azerbaijan',
    'BA': 'Bosnia and Herzegovina',
    'BB': 'Barbados',
    'BD': 'Bangladesh',
    'BE': 'Belgium',
    'BF': 'Burkina Faso',
    'BG': 'Bulgaria',
    'BH': 'Bahrain',
    'BI': 'Burundi',
    'BJ': 'Benin',
    'BN': 'Brunei',
    'BO': 'Bolivia',
    'BR': 'Brazil',
    'BS': 'Bahamas',
    'BT': 'Bhutan',
    'BW': 'Botswana',
    'BY': 'Belarus',
    'BZ': 'Belize',
    'CA': 'Canada',
    'CD': 'Congo (Kinshasa)',
    'CF': 'Central African Republic',
    'CG': 'Congo (Brazzaville)',
    'CH': 'Switzerland',
    'CI': 'Ivory Coast',
    'CL': 'Chile',
    'CM': 'Cameroon',
    'CN': 'China',
    'CO': 'Colombia',
    'CR': 'Costa Rica',
    'CU': 'Cuba',
    'CV': 'Cape Verde',
    'CY': 'Cyprus',
    'CZ': 'Czech Republic',
    'DE': 'Germany',
    'DJ': 'Djibouti',
    'DK': 'Denmark',
    'DM': 'Dominica',
    'DO': 'Dominican Republic',
    'DZ': 'Algeria',
    'EC': 'Ecuador',
    'EE': 'Estonia',
    'EG': 'Egypt',
    'ER': 'Eritrea',
    'ES': 'Spain',
    'ET': 'Ethiopia',
    'FI': 'Finland',
    'FJ': 'Fiji',
    'FM': 'Micronesia',
    'FR': 'France',
    'GA': 'Gabon',
    'GB': 'United Kingdom',
    'GD': 'Grenada',
    'GE': 'Georgia',
    'GH': 'Ghana',
    'GM': 'Gambia',
    'GN': 'Guinea',
    'GQ': 'Equatorial Guinea',
    'GR': 'Greece',
    'GT': 'Guatemala',
    'GW': 'Guinea-Bissau',
    'GY': 'Guyana',
    'HN': 'Honduras',
    'HR': 'Croatia',
    'HT': 'Haiti',
    'HU': 'Hungary',
    'ID': 'Indonesia',
    'IE': 'Ireland',
    'IL': 'Israel',
    'IN': 'India',
    'IQ': 'Iraq',
    'IR': 'Iran',
    'IS': 'Iceland',
    'IT': 'Italy',
    'JM': 'Jamaica',
    'JO': 'Jordan',
    'JP': 'Japan',
    'KE': 'Kenya',
    'KG': 'Kyrgyzstan',
    'KH': 'Cambodia',
    'KI': 'Kiribati',
    'KM': 'Comoros',
    'KN': 'Saint Kitts and Nevis',
    'KP': 'North Korea',
    'KR': 'South Korea',
    'KW': 'Kuwait',
    'KZ': 'Kazakhstan',
    'LA': 'Laos',
    'LB': 'Lebanon',
    'LC': 'Saint Lucia',
    'LI': 'Liechtenstein',
    'LK': 'Sri Lanka',
    'LR': 'Liberia',
    'LS': 'Lesotho',
    'LT': 'Lithuania',
    'LU': 'Luxembourg',
    'LV': 'Latvia',
    'LY': 'Libya',
    'MA': 'Morocco',
    'MC': 'Monaco',
    'MD': 'Moldova',
    'ME': 'Montenegro',
    'MG': 'Madagascar',
    'MH': 'Marshall Islands',
    'MK': 'North Macedonia',
    'ML': 'Mali',
    'MM': 'Myanmar',
    'MN': 'Mongolia',
    'MR': 'Mauritania',
    'MT': 'Malta',
    'MU': 'Mauritius',
    'MV': 'Maldives',
    'MW': 'Malawi',
    'MX': 'Mexico',
    'MY': 'Malaysia',
    'MZ': 'Mozambique',
    'NA': 'Namibia',
    'NE': 'Niger',
    'NG': 'Nigeria',
    'NI': 'Nicaragua',
    'NL': 'Netherlands',
    'NO': 'Norway',
    'NP': 'Nepal',
    'NR': 'Nauru',
    'NZ': 'New Zealand',
    'OM': 'Oman',
    'PA': 'Panama',
    'PE': 'Peru',
    'PG': 'Papua New Guinea',
    'PH': 'Philippines',
    'PK': 'Pakistan',
    'PL': 'Poland',
    'PS': 'Palestine',
    'PT': 'Portugal',
    'PW': 'Palau',
    'PY': 'Paraguay',
    'QA': 'Qatar',
    'RO': 'Romania',
    'RS': 'Serbia',
    'RU': 'Russia',
    'RW': 'Rwanda',
    'SA': 'Saudi Arabia',
    'SB': 'Solomon Islands',
    'SC': 'Seychelles',
    'SD': 'Sudan',
    'SE': 'Sweden',
    'SG': 'Singapore',
    'SI': 'Slovenia',
    'SK': 'Slovakia',
    'SL': 'Sierra Leone',
    'SM': 'San Marino',
    'SN': 'Senegal',
    'SO': 'Somalia',
    'SR': 'Suriname',
    'SS': 'South Sudan',
    'ST': 'Sao Tome and Principe',
    'SV': 'El Salvador',
    'SY': 'Syria',
    'SZ': 'Eswatini',
    'TD': 'Chad',
    'TG': 'Togo',
    'TH': 'Thailand',
    'TJ': 'Tajikistan',
    'TL': 'East Timor',
    'TM': 'Turkmenistan',
    'TN': 'Tunisia',
    'TO': 'Tonga',
    'TR': 'Turkey',
    'TT': 'Trinidad and Tobago',
    'TV': 'Tuvalu',
    'TW': 'Taiwan',
    'TZ': 'Tanzania',
    'UA': 'Ukraine',
    'UG': 'Uganda',
    'US': 'United States',
    'UY': 'Uruguay',
    'UZ': 'Uzbekistan',
    'VA': 'Vatican City',
    'VC': 'Saint Vincent and the Grenadines',
    'VE': 'Venezuela',
    'VN': 'Vietnam',
    'VU': 'Vanuatu',
    'WS': 'Samoa',
    'XK': 'Kosovo',
    'YE': 'Yemen',
    'ZA': 'South Africa',
    'ZM': 'Zambia',
    'ZW': 'Zimbabwe',
}
        return country_map.get(code.upper(), 'Unknown')

# ====================================================
# END OF FILE
# 🦄 Infinity X Number Bot - utils.py
# ====================================================
