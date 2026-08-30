import logging
from typing import List, Dict, Any, Optional
from telegram import InlineKeyboardButton, InlineKeyboardMarkup, ReplyKeyboardMarkup, KeyboardButton
from config import (
    DEFAULT_SUPPORT_BOT,
    DEFAULT_OTP_GROUP_LINK,
    SYSTEM_TOGGLES
)

logger = logging.getLogger("KeyboardsEngine")

class Keyboards:
    """
    =============================================================================
    🚀 MASTER ULTRA-PREMIUM KEYBOARD ENGINE (COMPLETE & UNCOMPROMISED)
    Provides Animated & Stylized Reply Keyboards, Dynamic Inline Keyboards, 
    USA Name Gender Selectors, Universal Back Buttons, Country/Range Selectors, 
    2FA Timer Controls, and Complete Admin Control Panel UI.
    Fully optimized for high-speed responsiveness and zero-exception stability.
    =============================================================================
    """

    # ---------------------------------------------------------------------------
    # 📱 MAIN MENU REPLY KEYBOARD (High-Contrast & Animated Vibe)
    # ---------------------------------------------------------------------------
    @staticmethod
    def main_menu_reply_keyboard() -> ReplyKeyboardMarkup:
        """
        Generates clean main menu reply keyboard:
        - ⚡ Get Virtual Number & 🇺🇸 USA Name Generator
        - 👤 User Account Dashboard & 💸 Withdrawal Portal
        - 🛡️ 2FA Fast Code & ⚡ Support Hub
        """
        keyboard = [
            [
                KeyboardButton("⚡ Get Number"),
                KeyboardButton("🇺🇸 USA Name")
            ],
            [
                KeyboardButton("👤 My Account"),
                KeyboardButton("💸 Withdrawal")
            ],
            [
                KeyboardButton("🛡️ 2FA Engine"),
                KeyboardButton("⚡ Support")
            ]
        ]
        return ReplyKeyboardMarkup(
            keyboard=keyboard,
            resize_keyboard=True,
            one_time_keyboard=False
        )

    # ---------------------------------------------------------------------------
    # 🛡️ FORCE JOIN MANDATORY INLINE KEYBOARD
    # ---------------------------------------------------------------------------
    @staticmethod
    def force_join_keyboard(channels: List[Dict[str, str]]) -> InlineKeyboardMarkup:
        """
        Generates dynamic force join buttons for required Telegram channels.
        Handles both 'url' and 'link' keys safely to avoid KeyError crashes.
        """
        buttons = []
        if isinstance(channels, list):
            for idx, channel in enumerate(channels, start=1):
                if not isinstance(channel, dict):
                    continue
                btn_text = channel.get("title") or f"📢 Join Official Channel #{idx}"
                target_url = channel.get("url") or channel.get("link") or "https://t.me"
                buttons.append([InlineKeyboardButton(btn_text, url=target_url)])

        buttons.append([
            InlineKeyboardButton("✨ Verify & Gain Access", callback_data="check_force_join")
        ])
        return InlineKeyboardMarkup(buttons)

    # ---------------------------------------------------------------------------
    # 🌍 COUNTRY SELECTION INLINE KEYBOARD
    # ---------------------------------------------------------------------------
    @staticmethod
    def country_selection_keyboard(countries: List[Dict[str, Any]]) -> InlineKeyboardMarkup:
        """
        Generates dynamic grid of available countries displaying Flag, Name (Code), and Rate.
        Includes built-in fallbacks if database returns empty or invalid lists.
        """
        buttons = []
        
        if not countries or not isinstance(countries, list):
            # Dynamic Fallback Grid
            default_countries = [
                {"flag": "🇺🇸", "country_name": "USA", "country_code": "US", "reward_rate": 0.500},
                {"flag": "🇬🇧", "country_name": "UK", "country_code": "GB", "reward_rate": 0.600},
                {"flag": "🇮🇳", "country_name": "India", "country_code": "IN", "reward_rate": 0.350},
                {"flag": "🇧🇩", "country_name": "Bangladesh", "country_code": "BD", "reward_rate": 0.400}
            ]
            for c in default_countries:
                btn_text = f"{c['flag']} {c['country_name']} ({c['country_code']}) — ৳{c['reward_rate']:.3f}"
                buttons.append([InlineKeyboardButton(btn_text, callback_data=f"select_country_{c['country_code']}")])
        else:
            for country in countries:
                if not isinstance(country, dict):
                    continue
                flag = country.get("flag", "🌐")
                name = country.get("country_name", "Country")
                code = country.get("country_code", "XX").upper()
                rate = country.get("reward_rate", 0.0)

                btn_text = f"{flag} {name} ({code}) — ৳{rate:.3f}"
                callback_data = f"select_country_{code}"
                buttons.append([InlineKeyboardButton(btn_text, callback_data=callback_data)])

        # Universal Navigation
        buttons.append([InlineKeyboardButton("🔙 Back to Main Menu", callback_data="nav_main_menu")])
        return InlineKeyboardMarkup(buttons)

    # ---------------------------------------------------------------------------
    # 📶 SERVICE SELECTION INLINE KEYBOARD
    # ---------------------------------------------------------------------------
    @staticmethod
    def service_selection_keyboard(services: List[Dict[str, Any]], country_code: str) -> InlineKeyboardMarkup:
        """
        Generates service buttons for the selected country code.
        Features a 2-column clean layout with automated safety fallbacks.
        """
        buttons = []
        row = []

        if not services or not isinstance(services, list):
            services = [
                {"icon": "✈️", "service_name": "Telegram", "service_key": "tg"},
                {"icon": "💬", "service_name": "WhatsApp", "service_key": "wa"},
                {"icon": "📘", "service_name": "Facebook", "service_key": "fb"},
                {"icon": "📸", "service_name": "Instagram", "service_key": "ig"},
                {"icon": "🎵", "service_name": "TikTok", "service_key": "lf"},
                {"icon": "🤖", "service_name": "OpenAI/ChatGPT", "service_key": "dr"}
            ]

        for service in services:
            if not isinstance(service, dict):
                continue
            icon = service.get("icon", "📱")
            name = service.get("service_name", "Service")
            s_key = service.get("service_key", "srv")

            btn_text = f"{icon} {name}"
            callback_data = f"get_num_{country_code}_{s_key}"

            row.append(InlineKeyboardButton(btn_text, callback_data=callback_data))

            if len(row) == 2:
                buttons.append(row)
                row = []

        if row:
            buttons.append(row)

        buttons.append([
            InlineKeyboardButton("🔙 Back to Country Grid", callback_data="nav_get_number")
        ])
        return InlineKeyboardMarkup(buttons)

    # ---------------------------------------------------------------------------
    # 🇺🇸 USA NAME GENDER SELECTION KEYBOARDS
    # ---------------------------------------------------------------------------
    @staticmethod
    def usa_name_generator_keyboard() -> InlineKeyboardMarkup:
        """
        Generates gender selection buttons for USA Name Generator.
        """
        buttons = [
            [
                InlineKeyboardButton("👨 Male Name", callback_data="usa_gen_male"),
                InlineKeyboardButton("👩 Female Name", callback_data="usa_gen_female")
            ],
            [
                InlineKeyboardButton("🔙 Back to Main Menu", callback_data="nav_main_menu")
            ]
        ]
        return InlineKeyboardMarkup(buttons)

    @staticmethod
    def usa_name_action_keyboard(gender: str) -> InlineKeyboardMarkup:
        """
        Generates action buttons (Change Name & Back) for USA Name output.
        """
        buttons = [
            [
                InlineKeyboardButton("🔄 Change Name", callback_data=f"usa_gen_{gender}"),
                InlineKeyboardButton("🔙 Back", callback_data="nav_usa_name_menu")
            ]
        ]
        return InlineKeyboardMarkup(buttons)

    # ---------------------------------------------------------------------------
    # 📞 ACTIVE NUMBER ACTIONS & OTP CONTROL
    # ---------------------------------------------------------------------------
    @staticmethod
    def active_number_keyboard(order_id: str, country_code: str) -> InlineKeyboardMarkup:
        """
        Generates control buttons for an active reserved phone number.
        """
        buttons = [
            [
                InlineKeyboardButton("📡 Check OTP Status (1.5s Speed)", callback_data=f"check_otp_{order_id}")
            ],
            [
                InlineKeyboardButton("❌ Cancel & Refund", callback_data=f"cancel_num_{order_id}"),
                InlineKeyboardButton("🔙 Main Menu", callback_data="nav_main_menu")
            ]
        ]
        return InlineKeyboardMarkup(buttons)

    # ---------------------------------------------------------------------------
    # 🛡️ 2FA LIVE COUNTDOWN INLINE KEYBOARD
    # ---------------------------------------------------------------------------
    @staticmethod
    def two_fa_countdown_keyboard(remaining_seconds: int, token: str) -> InlineKeyboardMarkup:
        """
        Generates dynamic 2FA countdown timer button with non-blocking callbacks.
        """
        buttons = [
            [
                InlineKeyboardButton(f"⏳ Live Expiry: {remaining_seconds}s", callback_data="noop_timer_click")
            ],
            [
                InlineKeyboardButton("📋 Copy 2FA Code", callback_data=f"copy_2fa_{token}"),
                InlineKeyboardButton("🔄 Refresh Secret Code", callback_data=f"refresh_2fa_{token}")
            ],
            [
                InlineKeyboardButton("🔙 Back", callback_data="nav_main_menu")
            ]
        ]
        return InlineKeyboardMarkup(buttons)

    # ---------------------------------------------------------------------------
    # ⚡ SUPPORT & LINKS INLINE KEYBOARD
    # ---------------------------------------------------------------------------
    @staticmethod
    def support_keyboard(support_bot: str = DEFAULT_SUPPORT_BOT, otp_group: str = DEFAULT_OTP_GROUP_LINK) -> InlineKeyboardMarkup:
        """
        Generates direct contact and OTP group link buttons.
        """
        clean_username = support_bot.replace("@", "").strip() if support_bot else "Support"
        admin_url = f"https://t.me/{clean_username}" if clean_username else "https://t.me"

        buttons = [
            [
                InlineKeyboardButton("👨‍💻 Admin Direct Desk", url=admin_url)
            ],
            [
                InlineKeyboardButton("📢 Live OTP Feed Group", url=otp_group if otp_group else "https://t.me")
            ],
            [
                InlineKeyboardButton("🔙 Main Menu", callback_data="nav_main_menu")
            ]
        ]
        return InlineKeyboardMarkup(buttons)

    # ---------------------------------------------------------------------------
    # 👑 ADMIN PANEL MAIN INLINE KEYBOARD
    # ---------------------------------------------------------------------------
    @staticmethod
    def admin_panel_keyboard() -> InlineKeyboardMarkup:
        """
        Generates full dashboard control matrix for Bot Administrators.
        """
        buttons = [
            [
                InlineKeyboardButton("💰 Balance Control Matrix", callback_data="admin_manage_balance"),
                InlineKeyboardButton("📢 Global Broadcast Engine", callback_data="admin_broadcast")
            ],
            [
                InlineKeyboardButton("🌐 Rates & Country Limits", callback_data="admin_country_mgmt"),
                InlineKeyboardButton("⚙️ System Toggles (ON/OFF)", callback_data="admin_system_toggles")
            ],
            [
                InlineKeyboardButton("🔗 System Links & Support Update", callback_data="admin_update_links"),
                InlineKeyboardButton("📊 Dynamic System Analytics", callback_data="admin_analytics")
            ],
            [
                InlineKeyboardButton("🔑 Update VoltxSMS API Key", callback_data="admin_set_voltx_key")
            ],
            [
                InlineKeyboardButton("❌ Terminate Admin Session", callback_data="admin_close")
            ]
        ]
        return InlineKeyboardMarkup(buttons)

    # ---------------------------------------------------------------------------
    # 🔘 ADMIN SYSTEM TOGGLES (ON / OFF SWITCHES)
    # ---------------------------------------------------------------------------
    @staticmethod
    def admin_toggles_keyboard(toggles_state: Dict[str, bool]) -> InlineKeyboardMarkup:
        """
        Generates dynamic ON/OFF buttons for global bot features.
        """
        buttons = []
        if isinstance(toggles_state, dict):
            for key, status in toggles_state.items():
                icon = "🟢 ACTIVE" if status else "🔴 DISABLED"
                btn_text = f"{key.replace('_', ' ').title()}: {icon}"
                callback_data = f"toggle_switch_{key}"
                buttons.append([InlineKeyboardButton(btn_text, callback_data=callback_data)])

        buttons.append([
            InlineKeyboardButton("🔙 Return to Admin Control Panel", callback_data="nav_admin_panel")
        ])
        return InlineKeyboardMarkup(buttons)

    # ---------------------------------------------------------------------------
    # 💸 ADMIN BALANCE MANAGEMENT SUB-KEYBOARD
    # ---------------------------------------------------------------------------
    @staticmethod
    def admin_balance_action_keyboard(target_user_id: int) -> InlineKeyboardMarkup:
        """
        Generates Add (+) and Cut (-) balance action buttons for target user ID.
        """
        buttons = [
            [
                InlineKeyboardButton("➕ Add Balance (+)", callback_data=f"bal_add_{target_user_id}"),
                InlineKeyboardButton("➖ Deduct Balance (-)", callback_data=f"bal_cut_{target_user_id}")
            ],
            [
                InlineKeyboardButton("🔙 Abort Action", callback_data="nav_admin_panel")
            ]
        ]
        return InlineKeyboardMarkup(buttons)

    # ---------------------------------------------------------------------------
    # 🔙 UNIVERSAL BACK BUTTON BUILDER
    # ---------------------------------------------------------------------------
    @staticmethod
    def back_button(target_callback: str = "nav_main_menu") -> InlineKeyboardMarkup:
        """
        Generates a standardized single inline Back button.
        """
        return InlineKeyboardMarkup([
            [InlineKeyboardButton("🔙 Back", callback_data=target_callback)]
        ])

# Export Keyboard Engine Instance
kb = Keyboards()
        
