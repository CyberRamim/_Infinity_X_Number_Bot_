import pyotp
import random
import logging
from aiogram import types, Dispatcher
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from database import db
from config import BOT_USERNAME

logger = logging.getLogger("ToolsEngine")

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
    Presents the utility tools menu (2FA, USA Profile generator, etc.).
    """
    tools_caption = (
        f"<b>🛠️ ADVANCED UTILITY TOOLS CENTER ⚡</b>\n\n"
        f"<i>Choose a tool below to assist with your online verification tasks:</i>\n\n"
        f"🔑 <b>2FA TOTP Generator:</b> Get 6-digit live codes from secret keys instantly.\n"
        f"👤 <b>USA Profile Generator:</b> Generate authentic American identities for signups."
    )
    
    keyboard = InlineKeyboardMarkup(row_width=1)
    keyboard.add(
        InlineKeyboardButton("🔑 2FA TOTP Code Generator ⚙️", callback_data="tool_2fa_prompt"),
        InlineKeyboardButton("👤 USA Name & Profile Generator 🇺🇸", callback_data="tool_name_gen"),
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
# 🇺🇸 3. USA NAME & PROFILE GENERATOR
# ==============================================================================
async def tool_name_generator_callback(query: types.CallbackQuery):
    """
    Generates realistic American names and profile data for signups.
    """
    first_names = ["James", "John", "Robert", "Michael", "William", "David", "Richard", "Joseph", "Thomas", "Charles", "Mary", "Patricia", "Jennifer", "Linda", "Elizabeth", "Barbara", "Susan", "Jessica", "Sarah", "Karen"]
    last_names = ["Smith", "Johnson", "Williams", "Brown", "Jones", "Miller", "Davis", "Garcia", "Rodriguez", "Wilson", "Martinez", "Anderson", "Taylor", "Thomas", "Hernandez", "Moore", "Martin", "Jackson", "Thompson", "White"]
    
    fname = random.choice(first_names)
    lname = random.choice(last_names)
    age = random.randint(21, 48)
    city = random.choice(["New York, NY", "Los Angeles, CA", "Chicago, IL", "Houston, TX", "Phoenix, AZ", "Philadelphia, PA"])
    
    name_text = (
        f"<b>🇺🇸 USA PROFILE & NAME GENERATOR 📋</b>\n\n"
        f"👤 <b>Full Name:</b> <code>{fname} {lname}</code>\n"
        f"🎂 <b>Age:</b> <code>{age} Years Old</code>\n"
        f"📍 <b>Location:</b> <code>{city}</code>\n"
        f"📧 <b>Dummy Email:</b> <code>{fname.lower()}.{lname.lower()}{random.randint(100,999)}@gmail.com</code>\n\n"
        f"<i>✨ Click any detail above to copy directly for your verifications! 🚀</i>"
    )

    keyboard = InlineKeyboardMarkup(row_width=2)
    keyboard.add(
        InlineKeyboardButton("🔄 Generate Another ⚡", callback_data="tool_name_gen"),
        InlineKeyboardButton("« Back to Tools", callback_data="back_to_tools")
    )

    await query.message.edit_text(name_text, reply_markup=keyboard, parse_mode="HTML")
    await query.answer()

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
    dp.register_message_handler(cmd_my_balance, lambda m: m.text == "💳 My Balance")
    dp.register_callback_query_handler(refresh_wallet_callback, lambda c: c.data == "refresh_wallet")
    
    dp.register_message_handler(cmd_tools_menu, lambda m: m.text == "🛠️ Tools & 2FA")
    dp.register_callback_query_handler(tool_2fa_prompt_callback, lambda c: c.data == "tool_2fa_prompt")
    dp.register_callback_query_handler(tool_name_generator_callback, lambda c: c.data == "tool_name_gen")
    
    dp.register_message_handler(handle_2fa_generation, lambda m: m.text and len(m.text.strip()) >= 8 and not m.text.startswith("/"))
    
    dp.register_message_handler(cmd_free_bonus, lambda m: m.text == "🎁 Free Bonus")
    dp.register_message_handler(cmd_support_center, lambda m: m.text == "📞 Support Center")
    
    dp.register_callback_query_handler(lambda q: q.message.edit_text("<i>Tools menu closed.</i> ❌", reply_markup=None, parse_mode="HTML"), lambda c: c.data == "close_tools")
    dp.register_callback_query_handler(lambda c: cmd_tools_menu(c.message), lambda c: c.data == "back_to_tools")
    
