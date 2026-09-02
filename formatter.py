from datetime import datetime, timezone
from config import (
    UNICORN_EMOJI,
    SOUND_BELL,
    DIVIDER_LINE,
    SMALL_DIVIDER,
    get_country_flag
)

# ====================================================
# NUMBER MASKING ENGINE
# ====================================================
def mask_phone_number(raw_number: str) -> str:
    """Masks raw phone numbers into professional style e.g., +3826 ∆ 3652"""
    if not raw_number:
        return "+88017 ∆ 0000"
    
    clean_num = str(raw_number).strip().replace(" ", "")
    if len(clean_num) > 7:
        prefix = clean_num[:-4]
        suffix = clean_num[-4:]
        if not prefix.startswith("+"):
            prefix = "+" + prefix
        return f"{prefix} ∆ {suffix}"
    return clean_num


# ====================================================
# USER DASHBOARD WELCOME TEXT FORMATTER
# ====================================================
def format_user_dashboard(user_name: str, user_id: int, balance: float, total_otp: int) -> str:
    """Formats the aesthetic main menu text for the user dashboard with unicorn touch."""
    return (
        f"{UNICORN_EMOJI} —͟͟͞͞𖣘 **INFINITY X NUMBER BOT** {SOUND_BELL}\n"
        f"{DIVIDER_LINE}\n"
        f"👋 Welcome, **{user_name}**!\n\n"
        f"🆔 User ID: `{user_id}`\n"
        f"💰 Balance: `{balance:.2f} TK`\n"
        f"📊 Total OTP Received: `{total_otp}`\n\n"
        f"✨ Select an option from the bottom menu below to start earning or receiving OTPs instantly.\n"
        f"{DIVIDER_LINE}"
    )


# ====================================================
# ACTIVE NUMBER ISSUED TEXT FORMATTER
# ====================================================
def format_number_issued_text(service_name: str, country_name: str, country_code: str, raw_number: str) -> str:
    """Formats the active number output when a user requests a number."""
    flag = get_country_flag(country_code)
    masked = mask_phone_number(raw_number)
    
    return (
        f"{UNICORN_EMOJI} **NUMBER GENERATED SUCCESSFULLY** {SOUND_BELL}\n"
        f"{DIVIDER_LINE}\n"
        f"📌 Service: `⚡ {service_name.upper()}`\n"
        f"🌍 Country: `{flag} {country_name.upper()}`\n"
        f"{SMALL_DIVIDER}\n"
        f"📱 Phone Number: `{raw_number}`\n"
        f"🔒 Masked Format: `{masked}`\n"
        f"{SMALL_DIVIDER}\n"
        f"⏳ Waiting for incoming OTP... (Auto refreshing every 3s)\n"
        f"{DIVIDER_LINE}"
    )


# ====================================================
# OTP SUCCESS & EARNING NOTIFICATION FORMATTER
# ====================================================
def format_otp_success_text(service_name: str, country_name: str, country_code: str, raw_number: str, otp_code: str, earned_amount: float = 0.40) -> str:
    """Formats the success message when an OTP arrives for the user."""
    flag = get_country_flag(country_code)
    masked = mask_phone_number(raw_number)
    current_time = datetime.now(timezone.utc).strftime("%I:%M %p")
    
    return (
        f"{UNICORN_EMOJI} **OTP RECEIVED SUCCESSFULLY!** {SOUND_BELL}\n"
        f"{DIVIDER_LINE}\n"
        f"✅ {flag} **{country_name.upper()} | {service_name.upper()}**\n"
        f"{SMALL_DIVIDER}\n"
        f"📱 Phone: `{masked}`\n"
        f"🔑 OTP Code: `{otp_code}`\n"
        f"💰 Earned: `+{earned_amount:.2f} TK` 🕐 {current_time}\n"
        f"{DIVIDER_LINE}\n"
        f"🎉 Balance updated in your account!"
    )


# ====================================================
# GLOBAL CONSOLE STREAM GROUP MESSAGE FORMATTER
# ====================================================
def format_global_group_otp_message(country_code: str, country_name: str, service_name: str, raw_number: str, otp_code: str) -> str:
    """Formats the live broadcast message sent to the Telegram OTP Group."""
    flag = get_country_flag(country_code)
    masked = mask_phone_number(raw_number)
    current_time = datetime.now(timezone.utc).strftime("%I:%M %p")
    
    return (
        f"{UNICORN_EMOJI} **GLOBAL LIVE OTP FEED** {SOUND_BELL}\n"
        f"{DIVIDER_LINE}\n"
        f"✅ {flag} **{country_name.upper()} | {service_name.upper()}**\n"
        f"{SMALL_DIVIDER}\n"
        f"📱 Phone: `{masked}`\n"
        f"🔑 Code: `{otp_code}` 🕐 {current_time}\n"
        f"💰 User Earned: `+0.40 TK`\n"
        f"{DIVIDER_LINE}\n"
        f"[ 📋 COPY CODE: {otp_code} ]\n"
        f"[ 🤖 @Infinity_X_Number_Bot ]"
    )

# ====================================================
# END OF FORMATTER.PY FILE
# 🦄 Infinity X Number Bot Formatter Engine Loaded
# ====================================================
                                    
