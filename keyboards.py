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
    MASTER KEYBOARD ENGINE
    Provides Clean Reply Keyboards, Dynamic Inline Keyboards, Universal Back
    Buttons, Country/Range Selectors, 2FA Timer Controls, and Admin Panel UI.
    =============================================================================
    """

    # ---------------------------------------------------------------------------
    # 📱 MAIN MENU REPLY KEYBOARD (High Contrast Layout)
    # ---------------------------------------------------------------------------
    @staticmethod
    def main_menu_reply_keyboard() -> ReplyKeyboardMarkup:
        """
        Generates clean main menu reply keyboard with fixed requirements:
        - USA Number added
        - Tools 2FA renamed to 🛡️ 2FA
        - Bonus and Topup buttons removed
        """
        keyboard = [
            [
                KeyboardButton("📱 Get Number"),
                KeyboardButton("🇺🇸 USA Number")
            ],
            [
                KeyboardButton("👤 My Account"),
                KeyboardButton("💰 Withdrawal")
            ],
            [
                KeyboardButton("🛡️ 2FA"),
                KeyboardButton("☎️ Support")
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
        """
        buttons = []
        for idx, channel in enumerate(channels, start=1):
            btn_text = f"📢 Join Channel #{idx}"
            buttons.append([InlineKeyboardButton(btn_text, url=channel["url"])])

        buttons.append([
            InlineKeyboardButton("✅ Verify & Join Complete", callback_data="check_force_join")
        ])
        return InlineKeyboardMarkup(buttons)

    # ---------------------------------------------------------------------------
    # 🌍 COUNTRY SELECTION INLINE KEYBOARD
    # ---------------------------------------------------------------------------
    @staticmethod
    def country_selection_keyboard(countries: List[Dict[str, Any]]) -> InlineKeyboardMarkup:
        """
        Generates dynamic grid of available countries displaying Flag, Name (Code), and Rate.
        """
        buttons = []
        row = []
        for country in countries:
            flag = country.get("flag", "🌐")
            name = country.get("country_name", "Country")
            code = country.get("country_code", "XX")
            rate = country.get("reward_rate", 0.0)

            btn_text = f"{flag} {name} ({code}) - ৳{rate:.3f}"
            callback_data = f"select_country_{code}"

            row.append(InlineKeyboardButton(btn_text, callback_data=callback_data))

            if len(row) == 1:  # Clean full-width row per country for readability
                buttons.append(row)
                row = []

        if row:
            buttons.append(row)

        # Universal Back Button
        buttons.append([InlineKeyboardButton("🔙 Back to Main Menu", callback_data="nav_main_menu")])
        return InlineKeyboardMarkup(buttons)

    # ---------------------------------------------------------------------------
    # 📶 SERVICE SELECTION INLINE KEYBOARD
    # ---------------------------------------------------------------------------
    @staticmethod
    def service_selection_keyboard(services: List[Dict[str, Any]], country_code: str) -> InlineKeyboardMarkup:
        """
        Generates service buttons for the selected country.
        """
        buttons = []
        row = []
        for service in services:
            icon = service.get("icon", "📱")
            name = service.get("service_name", "Service")
            s_key = service.get("service_key", "srv")

            btn_text = f"{icon} {name}"
            callback_data = f"get_num_{country_code}_{s_key}"

            row.append(InlineKeyboardButton(btn_text, callback_data=callback_data))

            if len(row) == 2:  # 2 columns layout
                buttons.append(row)
                row = []

        if row:
            buttons.append(row)

        buttons.append([
            InlineKeyboardButton("🔙 Back to Countries", callback_data="nav_get_number")
        ])
        return InlineKeyboardMarkup(buttons)

    # ---------------------------------------------------------------------------
    # 📞 ACTIVE NUMBER ACTIONS & OTP CONTROL
    # ---------------------------------------------------------------------------
    @staticmethod
    def active_number_keyboard(order_id: str, country_code: str) -> InlineKeyboardMarkup:
        """
        Generates control buttons for active reserved phone number.
        """
        buttons = [
            [
                InlineKeyboardButton("🔄 Refresh OTP Status", callback_data=f"check_otp_{order_id}")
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
        Generates dynamic 2FA countdown timer button (e.g. 30s -> 25s -> 20s).
        """
        buttons = [
            [
                InlineKeyboardButton(f"⏳ Dynamic Expires in: {remaining_seconds}s", callback_data="noop")
            ],
            [
                InlineKeyboardButton("📋 Copy 2FA Code", callback_data=f"copy_2fa_{token}"),
                InlineKeyboardButton("🔄 Refresh Code", callback_data=f"refresh_2fa_{token}")
            ],
            [
                InlineKeyboardButton("🔙 Back", callback_data="nav_main_menu")
            ]
        ]
        return InlineKeyboardMarkup(buttons)

    # ---------------------------------------------------------------------------
    # ☎️ SUPPORT & LINKS INLINE KEYBOARD
    # ---------------------------------------------------------------------------
    @staticmethod
    def support_keyboard(support_bot: str = DEFAULT_SUPPORT_BOT, otp_group: str = DEFAULT_OTP_GROUP_LINK) -> InlineKeyboardMarkup:
        """
        Generates direct contact and OTP group link buttons.
        """
        bot_username = support_bot.replace("@", "")
        buttons = [
            [
                InlineKeyboardButton("👨‍💻 Admin Direct Support", url=f"https://t.me/{bot_username}")
            ],
            [
                InlineKeyboardButton("📢 Live OTP Group", url=otp_group)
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
        Generates main dashboard controls for Bot Administrators.
        """
        buttons = [
            [
                InlineKeyboardButton("👤 Manage User Balance", callback_data="admin_manage_balance"),
                InlineKeyboardButton("📢 Mass Broadcast", callback_data="admin_broadcast")
            ],
            [
                InlineKeyboardButton("🌍 Country Rates & Ranges", callback_data="admin_country_mgmt"),
                InlineKeyboardButton("⚙️ System Toggles (ON/OFF)", callback_data="admin_system_toggles")
            ],
            [
                InlineKeyboardButton("🔗 Update Support / Channel Links", callback_data="admin_update_links"),
                InlineKeyboardButton("📊 System Analytics", callback_data="admin_analytics")
            ],
            # 🟢 নতুন VoltxSMS API Key সেট করার বাটন যোগ করা হলো:
            [
                InlineKeyboardButton("🔑 Set VoltxSMS API Key", callback_data="admin_set_voltx_key")
            ],
            [
                InlineKeyboardButton("❌ Close Admin Panel", callback_data="admin_close")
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
        for key, status in toggles_state.items():
            icon = "🟢 ON" if status else "🔴 OFF"
            btn_text = f"{key.replace('_', ' ').title()}: {icon}"
            callback_data = f"toggle_switch_{key}"
            buttons.append([InlineKeyboardButton(btn_text, callback_data=callback_data)])

        buttons.append([
            InlineKeyboardButton("🔙 Back to Admin Panel", callback_data="nav_admin_panel")
        ])
        return InlineKeyboardMarkup(buttons)

    # ---------------------------------------------------------------------------
    # 💸 ADMIN BALANCE MANAGEMENT SUB-KEYBOARD
    # ---------------------------------------------------------------------------
    @staticmethod
    def admin_balance_action_keyboard(target_user_id: int) -> InlineKeyboardMarkup:
        """
        Generates Add (+) and Cut (-) balance action buttons for target user.
        """
        buttons = [
            [
                InlineKeyboardButton("➕ Add Balance (+)", callback_data=f"bal_add_{target_user_id}"),
                InlineKeyboardButton("➖ Cut Balance (-)", callback_data=f"bal_cut_{target_user_id}")
            ],
            [
                InlineKeyboardButton("🔙 Cancel Action", callback_data="nav_admin_panel")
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
