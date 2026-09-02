from telegram import InlineKeyboardButton, InlineKeyboardMarkup, ReplyKeyboardMarkup, KeyboardButton
from config import (
    UNICORN_EMOJI,
    SUCCESS_EMOJI,
    ERROR_EMOJI,
    PHONE_EMOJI,
    MONEY_EMOJI,
    STATUS_EMOJI,
    SUPPORT_EMOJI,
    BACK_EMOJI,
    ADMIN_EMOJI,
    REFRESH_EMOJI,
    SETTINGS_EMOJI,
    BROADCAST_EMOJI,
    MAINTENANCE_EMOJI,
    SOUND_BELL
)

# ====================================================
# 1. MAIN MENU BOTTOM REPLY KEYBOARD (As requested in SS)
# ====================================================
def get_main_menu_keyboard() -> ReplyKeyboardMarkup:
    """Returns the persistent bottom keyboard matching the user's screenshot layout."""
    keyboard = [
        [KeyboardButton(f"📱 Get Number"), KeyboardButton(f"📊 Status")],
        [KeyboardButton(f"💳 My Account"), KeyboardButton(f"💰 Withdraw")],
        [KeyboardButton(f"📞 Support")]
    ]
    return ReplyKeyboardMarkup(keyboard, resize_keyboard=True, persistent=True)


# ====================================================
# 2. FORCE JOIN CHANNEL INLINE KEYBOARD
# ====================================================
def get_force_join_keyboard(channel_link: str) -> InlineKeyboardMarkup:
    """Returns inline buttons for mandatory channel subscription verification."""
    keyboard = [
        [InlineKeyboardButton(f"📢 Join Channel {SOUND_BELL}", url=channel_link)],
        [InlineKeyboardButton(f"{SUCCESS_EMOJI} Verify Join", callback_data="verify_join")]
    ]
    return InlineKeyboardMarkup(keyboard)


# ====================================================
# 3. DYNAMIC SERVICES SELECTION KEYBOARD
# ====================================================
def get_services_keyboard(services_list: list) -> InlineKeyboardMarkup:
    """Builds dynamic grid layout for active services from API."""
    keyboard = []
    row = []
    
    for service in services_list:
        name = service.get("name", "SERVICE")
        # Highlight top services with a hot emoji
        display_name = f"🔥 {name}" if name in ["FACEBOOK", "INSTAGRAM", "WHATSAPP"] else f"⚡ {name}"
        
        row.append(InlineKeyboardButton(display_name, callback_data=f"srv_{name}"))
        if len(row) == 2:  # 2 buttons per row
            keyboard.append(row)
            row = []
            
    if row:
        keyboard.append(row)
        
    # Back button
    keyboard.append([InlineKeyboardButton(f"{BACK_EMOJI} Back to Main Menu", callback_data="back_home")])
    return InlineKeyboardMarkup(keyboard)


# ====================================================
# 4. DYNAMIC COUNTRY RANKING KEYBOARD (Traffic Sorted)
# ====================================================
def get_countries_keyboard(countries_list: list, service_name: str) -> InlineKeyboardMarkup:
    """Builds traffic-ranked country list with dynamic flags and hot tags."""
    keyboard = []
    
    for idx, country in enumerate(countries_list):
        code = country.get("country_code", "MN")
        name = country.get("country_name", "Mongolia")
        flag = country.get("flag", "🌍")
        
        # Put top traffic country as HOT
        prefix = "🔥" if idx == 0 else "⚡"
        button_text = f"{prefix} {flag} {name} ({code})"
        
        keyboard.append([InlineKeyboardButton(button_text, callback_data=f"cnt_{service_name}_{code}")])
        
    # Back button to services
    keyboard.append([InlineKeyboardButton(f"{BACK_EMOJI} Back to Services", callback_data="back_services")])
    return InlineKeyboardMarkup(keyboard)


# ====================================================
# 5. NUMBER OUTPUT ACTION KEYBOARD (Change & Group)
# ====================================================
def get_number_action_keyboard(otp_group_link: str) -> InlineKeyboardMarkup:
    """Keyboards shown right below the issued number output."""
    keyboard = [
        [
            InlineKeyboardButton(f"{REFRESH_EMOJI} Change Number", callback_data="change_number"),
            InlineKeyboardButton(f"🌐 Change Country", callback_data="back_services")
        ],
        [
            InlineKeyboardButton(f"📢 OTP Group {SOUND_BELL}", url=otp_group_link)
        ]
    ]
    return InlineKeyboardMarkup(keyboard)


# ====================================================
# 6. COPY CODE INLINE BUTTON (For Live Group & Bot)
# ====================================================
def get_copy_code_keyboard(otp_code: str) -> InlineKeyboardMarkup:
    """Click-to-copy inline button for OTP verification."""
    keyboard = [
        [InlineKeyboardButton(f"📋 COPY CODE: {otp_code}", callback_data=f"copy_{otp_code}")]
    ]
    return InlineKeyboardMarkup(keyboard)


# ====================================================
# 7. ADMIN CONTROL PANEL KEYBOARD
# ====================================================
def get_admin_panel_keyboard() -> InlineKeyboardMarkup:
    """Main dashboard controller for the bot administrator."""
    keyboard = [
        [
            InlineKeyboardButton(f"{BROADCAST_EMOJI} Broadcast", callback_data="adm_broadcast"),
            InlineKeyboardButton(f"{STATUS_EMOJI} Global Stats", callback_data="adm_stats")
        ],
        [
            InlineKeyboardButton(f"{MAINTENANCE_EMOJI} Maintenance Mode", callback_data="adm_maint"),
            InlineKeyboardButton(f"{SETTINGS_EMOJI} API Sync Control", callback_data="adm_sync")
        ],
        [
            InlineKeyboardButton(f"{BACK_EMOJI} Close Admin Panel", callback_data="back_home")
        ]
    ]
    return InlineKeyboardMarkup(keyboard)

# ====================================================
# END OF KEYBOARDS.PY FILE
# 🦄 Infinity X Number Bot Keyboards Loaded
# ====================================================
