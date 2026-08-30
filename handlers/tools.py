import re
import pyotp
import random
import logging
from aiogram import types, Dispatcher
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from database import db
from config import BOT_USERNAME
from keyboards import kb

logger = logging.getLogger("ToolsEngine")

# ==============================================================================
# 🇺🇸 USA NAME GENERATOR DATASETS (MASSIVE COLLECTION)
# ==============================================================================
USA_MALE_FIRST_NAMES = [
    "James", "John", "Robert", "Michael", "William", "David", "Richard", "Joseph", "Thomas", "Charles",
    "Christopher", "Daniel", "Matthew", "Anthony", "Mark", "Donald", "Steven", "Paul", "Andrew", "Joshua",
    "Kenneth", "Kevin", "Brian", "George", "Timothy", "Ronald", "Edward", "Jason", "Jeffrey", "Ryan",
    "Jacob", "Gary", "Nicholas", "Eric", "Jonathan", "Stephen", "Larry", "Justin", "Scott", "Brandon",
    "Benjamin", "Samuel", "Gregory", "Alexander", "Frank", "Patrick", "Raymond", "Jack", "Dennis", "Jerry"
]

USA_FEMALE_FIRST_NAMES = [
    "Mary", "Patricia", "Jennifer", "Linda", "Elizabeth", "Barbara", "Susan", "Jessica", "Sarah", "Karen",
    "Lisa", "Nancy", "Betty", "Sandra", "Margaret", "Ashley", "Kimberly", "Emily", "Donna", "Michelle",
    "Carol", "Amanda", "Dorothy", "Melissa", "Deborah", "Stephanie", "Rebecca", "Sharon", "Laura", "Cynthia",
    "Kathleen", "Amy", "Angela", "Shirley", "Anna", "Brenda", "Pamela", "Emma", "Nicole", "Helen",
    "Samantha", "Katherine", "Christine", "Debra", "Rachel", "Carolyn", "Janet", "Catherine", "Maria", "Heather"
]

USA_LAST_NAMES = [
    "Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia", "Miller", "Davis", "Rodriguez", "Martinez",
    "Hernandez", "Lopez", "Gonzalez", "Wilson", "Anderson", "Thomas", "Taylor", "Moore", "Jackson", "Martin",
    "Lee", "Perez", "Thompson", "White", "Harris", "Sanchez", "Clark", "Ramirez", "Lewis", "Robinson",
    "Walker", "Young", "Allen", "King", "Wright", "Scott", "Torres", "Nguyen", "Hill", "Flores",
    "Green", "Adams", "Nelson", "Baker", "Hall", "Rivera", "Campbell", "Mitchell", "Carter", "Roberts"
]

# ==============================================================================
# 🔍 REGEX OTP EXTRACTION & PHONE VALIDATION ENGINES
# ==============================================================================
def extract_otp_code(text: str) -> str:
    """
    Extracts 4-8 digit numeric OTP codes from raw SMS bodies using advanced Regex.
    """
    if not text:
        return ""
    
    # Priority Match: Code prefixed with explicit labels
    match = re.search(r'(?:code|otp|is|pin|verification)\s*[:\-=\s]?\s*(\d{4,8})', text, re.IGNORECASE)
    if match:
        return match.group(1)

    # Fallback Match: Any standalone 4 to 8 digit sequence
    fallback = re.search(r'\b\d{4,8}\b', text)
    if fallback:
        return fallback.group(0)

    return ""

def mask_phone_number(phone: str) -> str:
    """
    Masks sensitive characters in a phone number for user privacy.
    Example: +8801712345678 -> +88017****5678
    """
    clean_phone = str(phone).strip()
    if len(clean_phone) <= 6:
        return clean_phone
    
    prefix = clean_phone[:6]
    suffix = clean_phone[-4:]
    masked_part = "*" * (len(clean_phone) - 10)
    return f"{prefix}{masked_part}{suffix}"

def validate_bd_phone(phone: str) -> bool:
    """
    Validates standard Bangladeshi phone number formats.
    Matches: 013-019 (11 digits) or +88013-+88019 (14 digits)
    """
    clean_phone = str(phone).strip().replace(" ", "").replace("-", "")
    pattern = r'^(?:\+?88)?01[3-9]\d{8}$'
    return bool(re.match(pattern, clean_phone))

# ==============================================================================
# 💳 1. BALANCE & WALLET DASHBOARD (BDT AUTO CONVERSION)
# ==============================================================================
async def cmd_my_balance(message: types.Message):
    """
    Displays user wallet balance with live BDT currency dashboard.
    """
    user_id = message.from_user.id
    user = db.get_user(user_id)
    
    if not user:
        db.add_user(user_id, message.from_user.username, message.from_user.full_name)
        user = db.get_user(user_id)

    balance_bdt = user.get("balance", 0.0)
    total_orders = user.get("total_orders", 0)

    balance_caption = (
        f"<b>💳 USER WALLET & BALANCE DASHBOARD 💵</b>\n\n"
        f"👤 <b>Account ID:</b> <code>{user_id}</code>\n"
        f"━━━━━━━━━━━━━━━━━━━\n"
        f"🇧🇩 <b>Current Balance:</b> <b>৳{balance_bdt:.2f} BDT</b> ৳\n"
        f"📊 <b>Total Orders Completed:</b> <code>{total_orders}</code> 📦\n"
        f"━━━━━━━━━━━━━━━━━━━\n\n"
        f"<i>💡 Need to add funds or topup your balance? Contact official admin support below!</i> 👇"
    )

    keyboard = InlineKeyboardMarkup(row_width=2)
    keyboard.add(
        InlineKeyboardButton("➕ Add Funds / Topup 💳", callback_data="topup_balance"),
        InlineKeyboardButton("🔄 Refresh Wallet ⚡", callback_data="refresh_wallet")
    )

    if message.chat.type == "private":
        await message.answer(balance_caption, reply_markup=keyboard, parse_mode="HTML")
    else:
        await message.reply(balance_caption, reply_markup=keyboard, parse_mode="HTML")

async def refresh_wallet_callback(query: types.CallbackQuery):
    """
    Refreshes wallet balance dynamically without error.
    """
    user_id = query.from_user.id
    user = db.get_user(user_id)

    balance_bdt = user.get("balance", 0.0) if user else 0.0
    total_orders = user.get("total_orders", 0) if user else 0

    updated_caption = (
        f"<b>💳 USER WALLET & BALANCE DASHBOARD 💵</b>\n\n"
        f"👤 <b>Account ID:</b> <code>{user_id}</code>\n"
        f"━━━━━━━━━━━━━━━━━━━\n"
        f"🇧🇩 <b>Current Balance:</b> <b>৳{balance_bdt:.2f} BDT</b> ৳\n"
        f"📊 <b>Total Orders Completed:</b> <code>{total_orders}</code> 📦\n"
        f"━━━━━━━━━━━━━━━━━━━\n\n"
        f"<i>✅ Wallet data successfully refreshed & synced! ⚡</i>"
    )
    
    keyboard = InlineKeyboardMarkup(row_width=2)
    keyboard.add(
        InlineKeyboardButton("➕ Add Funds / Topup 💳", callback_data="topup_balance"),
        InlineKeyboardButton("🔄 Refresh Wallet ⚡", callback_data="refresh_wallet")
    )

    try:
        await query.message.edit_text(updated_caption, reply_markup=keyboard, parse_mode="HTML")
    except Exception:
        pass
    await query.answer("⚡ Wallet data synced successfully!")

# ==============================================================================
# 🛠️ 2. TOOLS MENU & 2FA TOTP GENERATOR
# ==============================================================================
async def cmd_tools_menu(message: types.Message):
    """
    Presents the utility tools menu (2FA, USA Profile generator, BD Phone Checker, etc.).
    """
    tools_caption = (
        f"<b>🛠️ ADVANCED UTILITY TOOLS CENTER ⚡</b>\n\n"
        f"<i>Choose a tool below to assist with your online verification tasks:</i>\n\n"
        f"🔑 <b>2FA TOTP Generator:</b> Get 6-digit live codes from secret keys instantly.\n"
        f"👤 <b>USA Profile Generator:</b> Generate authentic American identities for signups.\n"
        f"🇧🇩 <b>BD Number Validator:</b> Verify valid Bangladeshi phone numbers."
    )
    
    keyboard = InlineKeyboardMarkup(row_width=1)
    keyboard.add(
        InlineKeyboardButton("🔑 2FA TOTP Code Generator ⚙️", callback_data="tool_2fa_prompt"),
        InlineKeyboardButton("👤 USA Name & Profile Generator 🇺🇸", callback_data="nav_usa_name_menu"),
        InlineKeyboardButton("❌ Close Tools", callback_data="close_tools")
    )

    if hasattr(message, "edit_text"):
        await message.edit_text(tools_caption, reply_markup=keyboard, parse_mode="HTML")
    else:
        await message.answer(tools_caption, reply_markup=keyboard, parse_mode="HTML")

async def tool_2fa_prompt_callback(query: types.CallbackQuery):
    """
    Prompts user to send their 2FA secret key.
    """
    text = (
        "<b>🔑 2FA TOTP CODE GENERATOR ⚙️</b>\n\n"
        "<i>Please send your Base32 2FA Secret Key as a text reply to this message, and I will instantly generate the live 6-digit OTP code for you!</i> 🚀\n\n"
        "<i>Example Secret Key:</i> <code>JBSWY3DPEHPK3PXP</code>"
    )
    keyboard = InlineKeyboardMarkup().add(
        InlineKeyboardButton("« Back to Tools", callback_data="back_to_tools")
    )
    await query.message.edit_text(text, reply_markup=keyboard, parse_mode="HTML")
    await query.answer()

async def handle_2fa_generation(message: types.Message):
    """
    Generates 6-digit live TOTP code from user provided secret key.
    """
    raw_text = message.text.strip().replace(" ", "")
    
    # Simple validation for Base32 strings
    if len(raw_text) < 8 or not raw_text.isalnum():
        return

    try:
        totp = pyotp.TOTP(raw_text)
        current_code = totp.now()
        
        response_text = (
            f"<b>✅ 2FA CODE GENERATED SUCCESSFULLY! 🔑</b>\n\n"
            f"🔐 <b>Secret Key:</b> <code>{raw_text}</code>\n"
            f"📱 <b>Live OTP Code:</b> <code>{current_code}</code> 🎯\n\n"
            f"<i>✨ Click the OTP code above to copy instantly! Valid for 30 seconds.</i>"
        )
        await message.reply(response_text, parse_mode="HTML")
    except Exception as e:
        await message.reply(
            f"<b>❌ Invalid 2FA Secret Key!</b>\n\n"
            f"<i>Please make sure your Base32 secret key contains valid alphanumeric characters. Error: {str(e)}</i>",
            parse_mode="HTML"
        )

# ==============================================================================
# 🇺🇸 3. USA NAME GENERATOR MENU & CALLBACKS
# ==============================================================================
async def cmd_usa_name_menu(message: types.Message):
    """
    Displays the Gender Selection Menu when USA Name is clicked.
    """
    caption = (
        "<b>🇺🇸 USA NAME GENERATOR 🎭</b>\n\n"
        "<i>Please select your desired gender below to generate realistic American identities:</i> 👇"
    )
    keyboard = kb.usa_name_generator_keyboard()
    
    if hasattr(message, "edit_text"):
        await message.edit_text(caption, reply_markup=keyboard, parse_mode="HTML")
    else:
        await message.answer(caption, reply_markup=keyboard, parse_mode="HTML")

async def generate_usa_name_callback(query: types.CallbackQuery):
    """
    Generates dynamic Male/Female USA names with 1-tap single click copy formatting.
    """
    data = query.data  # "usa_gen_male" or "usa_gen_female"
    gender = "male" if "male" in data else "female"
    
    if gender == "male":
        first_name = random.choice(USA_MALE_FIRST_NAMES)
        gender_icon = "👨"
        gender_title = "Male"
    else:
        first_name = random.choice(USA_FEMALE_FIRST_NAMES)
        gender_icon = "👩"
        gender_title = "Female"

    last_name = random.choice(USA_LAST_NAMES)
    full_name = f"{first_name} {last_name}"

    response_text = (
        f"<b>🇺🇸 USA IDENTITY GENERATED {gender_icon}</b>\n\n"
        f"<b>Selected Gender:</b> {gender_title} {gender_icon}\n"
        f"━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
        f"🔹 <b>First Name:</b> <code>{first_name}</code>\n"
        f"🔹 <b>Last Name:</b> <code>{last_name}</code>\n"
        f"━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
        f"👤 <b>Full Name:</b> <code>{full_name}</code>\n"
        f"━━━━━━━━━━━━━━━━━━━━━━━━━━\n\n"
        f"<i>💡 Tap on any name above to copy instantly! ⚡</i>"
    )

    keyboard = kb.usa_name_action_keyboard(gender)

    try:
        await query.message.edit_text(response_text, reply_markup=keyboard, parse_mode="HTML")
    except Exception:
        pass
    await query.answer("✨ New USA Name Generated!")

# ==============================================================================
# 🎁 4. REFERRAL & SUPPORT SYSTEM
# ==============================================================================
async def cmd_free_bonus(message: types.Message):
    """
    Provides personal referral link for earning bonuses.
    """
    user_id = message.from_user.id
    clean_bot_name = BOT_USERNAME.replace('@', '')
    ref_link = f"https://t.me/{clean_bot_name}?start=ref_{user_id}"
    
    text = (
        f"<b>🎁 FREE BONUS & REFERRAL PROGRAM 🚀</b>\n\n"
        f"<i>Invite your friends and earn instant cash bonuses directly to your wallet!</i>\n\n"
        f"🔗 <b>Your Personal Referral Link:</b>\n"
        f"<code>{ref_link}</code>\n\n"
        f"<i>💰 Earn bonus funds for every active user who joins using your link! Share now!</i> ⚡"
    )
    if message.chat.type == "private":
        await message.answer(text, parse_mode="HTML")
    else:
        await message.reply(text, parse_mode="HTML")

async def cmd_support_center(message: types.Message):
    """
    Displays support center and admin contact information.
    """
    support_username = db.get_setting("support_bot_username", "@Infinity_X_Support_Bot")
    
    text = (
        f"<b>📞 24/7 CUSTOMER SUPPORT CENTER 🛡️</b>\n\n"
        f"<i>Facing any issues with OTP delivery, wallet top-up, or number generation?</i>\n"
        f"<i>We are here to help you around the clock, Boss!</i> 🙏\n\n"
        f"👨‍💻 <b>Official Support Admin:</b> {support_username}\n"
        f"📢 <b>Updates Channel:</b> @Infinity_X_Number_Bot\n\n"
        f"<i>⚡ Drop a message to our support handle with your User ID for instant assistance!</i>"
    )
    if message.chat.type == "private":
        await message.answer(text, parse_mode="HTML")
    else:
        await message.reply(text, parse_mode="HTML")

# ==============================================================================
# 🔌 HANDLER REGISTRATION FUNCTION
# ==============================================================================
def register_tools_handlers(dp: Dispatcher):
    dp.register_message_handler(cmd_my_balance, lambda m: m.text in ["💳 My Balance", "👤 My Account"])
    dp.register_callback_query_handler(refresh_wallet_callback, lambda c: c.data == "refresh_wallet")
    
    dp.register_message_handler(cmd_tools_menu, lambda m: m.text in ["🛠️ Tools & 2FA", "🛡️ 2FA", "🛡️ 2FA Engine"])
    dp.register_callback_query_handler(tool_2fa_prompt_callback, lambda c: c.data == "tool_2fa_prompt")
    
    # USA Name Generator Handlers
    dp.register_message_handler(cmd_usa_name_menu, lambda m: m.text in ["🇺🇸 USA Name", "🇺🇸 USA Name Generator"])
    dp.register_callback_query_handler(lambda c: cmd_usa_name_menu(c.message), lambda c: c.data == "nav_usa_name_menu")
    dp.register_callback_query_handler(generate_usa_name_callback, lambda c: c.data in ["usa_gen_male", "usa_gen_female"])
    
    dp.register_message_handler(handle_2fa_generation, lambda m: m.text and len(m.text.strip()) >= 8 and not m.text.startswith("/"))
    
    dp.register_message_handler(cmd_free_bonus, lambda m: m.text == "🎁 Free Bonus")
    dp.register_message_handler(cmd_support_center, lambda m: m.text in ["📞 Support Center", "⚡ Support", "☎️ Support"])
    
    dp.register_callback_query_handler(lambda q: q.message.edit_text("<i>Tools menu closed.</i> ❌", reply_markup=None, parse_mode="HTML"), lambda c: c.data == "close_tools")
    dp.register_callback_query_handler(lambda c: cmd_tools_menu(c.message), lambda c: c.data == "back_to_tools")
