import pyotp
import random
from aiogram import types, Dispatcher
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from database import db
from config import BOT_USERNAME

# ==============================================================================
# 1. BALANCE & WALLET DASHBOARD (USD TO BDT AUTO CONVERSION)
# ==============================================================================
async def cmd_my_balance(message: types.Message):
    """
    Displays user wallet balance with live USD to BDT automated currency conversion.
    """
    user_id = message.from_user.id
    user = await db.get_user(user_id)
    settings = await db.get_settings()

    if not user:
        user = await db.add_user(user_id, message.from_user.username, message.from_user.full_name)

    balance_usd = user.get("balance_usd", 0.0)
    usd_to_bdt_rate = settings.get("usd_to_bdt", 120.0)
    balance_bdt = balance_usd * usd_to_bdt_rate

    balance_caption = (
        f"<b>💳 USER WALLET & BALANCE DASHBOARD 💵</b>\n\n"
        f"👤 Account ID: <code>{user_id}</code>\n"
        f"━━━━━━━━━━━━━━━━━━━\n"
        f"💵 Balance (USD): <b>${balance_usd:.2f} USD</b> 🇺🇸\n"
        f"🇧🇩 Balance (BDT): <b>৳{balance_bdt:.2f} BDT</b> ৳\n"
        f"📈 Exchange Rate: <code>$1 USD = ৳{usd_to_bdt_rate} BDT</code> 🔄\n"
        f"━━━━━━━━━━━━━━━━━━━\n\n"
        f"<i>💡 Need to add funds or withdraw? Contact admin or use automated recharge options below!</i> 👇"
    )

    keyboard = InlineKeyboardMarkup(row_width=2)
    keyboard.add(
        InlineKeyboardButton("➕ Add Funds (Topup) 💳", callback_data="topup_balance"),
        InlineKeyboardButton("💸 Withdraw to Bkash/Nagad 🏦", callback_data="withdraw_funds")
    )
    keyboard.add(InlineKeyboardButton("🔄 Refresh Wallet ⚡", callback_data="refresh_wallet"))

    if message.chat.type == "private":
        await message.answer(balance_caption, reply_markup=keyboard, parse_mode="HTML")
    else:
        await message.reply(balance_caption, reply_markup=keyboard, parse_mode="HTML")

async def refresh_wallet_callback(query: types.CallbackQuery):
    """
    Refreshes wallet balance dynamically.
    """
    user_id = query.from_user.id
    user = await db.get_user(user_id)
    settings = await db.get_settings()

    balance_usd = user.get("balance_usd", 0.0)
    usd_to_bdt_rate = settings.get("usd_to_bdt", 120.0)
    balance_bdt = balance_usd * usd_to_bdt_rate

    updated_caption = (
        f"<b>💳 USER WALLET & BALANCE DASHBOARD 💵</b>\n\n"
        f"👤 Account ID: <code>{user_id}</code>\n"
        f"━━━━━━━━━━━━━━━━━━━\n"
        f"💵 Balance (USD): <b>${balance_usd:.2f} USD</b> 🇺🇸\n"
        f"🇧🇩 Balance (BDT): <b>৳{balance_bdt:.2f} BDT</b> ৳\n"
        f"📈 Exchange Rate: <code>$1 USD = ৳{usd_to_bdt_rate} BDT</code> 🔄\n"
        f"━━━━━━━━━━━━━━━━━━━\n\n"
        f"<i>✅ Wallet successfully refreshed! ⚡</i>"
    )
    
    keyboard = InlineKeyboardMarkup(row_width=2)
    keyboard.add(
        InlineKeyboardButton("➕ Add Funds (Topup) 💳", callback_data="topup_balance"),
        InlineKeyboardButton("💸 Withdraw to Bkash/Nagad 🏦", callback_data="withdraw_funds")
    )
    keyboard.add(InlineKeyboardButton("🔄 Refresh Wallet ⚡", callback_data="refresh_wallet"))

    await query.message.edit_text(updated_caption, reply_markup=keyboard, parse_mode="HTML")
    await query.answer("⚡ Wallet data synced successfully!")

# ==============================================================================
# 2. TOOLS MENU & 2FA TOTP GENERATOR
# ==============================================================================
async def cmd_tools_menu(message: types.Message):
    """
    Presents the utility tools menu (2FA, USA Name generator, etc.).
    """
    tools_caption = (
        f"<b>🛠️ ADVANCED UTILITY TOOLS CENTER ⚡</b>\n\n"
        f"<i>Choose a tool below to assist with your online verification tasks:</i>\n\n"
        f"• <b>2FA TOTP Generator:</b> Get 6-digit live codes from secret keys.\n"
        f"• <b>USA Name Generator:</b> Generate authentic American names for signups."
    )
    
    keyboard = InlineKeyboardMarkup(row_width=1)
    keyboard.add(
        InlineKeyboardButton("🔑 2FA TOTP Code Generator ⚙️", callback_data="tool_2fa_prompt"),
        InlineKeyboardButton("👤 USA Name & Profile Generator 🇺🇸", callback_data="tool_name_gen"),
        InlineKeyboardButton("❌ Close Tools", callback_data="close_tools")
    )

    await message.edit_text(tools_caption, reply_markup=keyboard, parse_mode="HTML")

async def tool_2fa_prompt_callback(query: types.CallbackQuery):
    """
    Prompts user to send their 2FA secret key.
    """
    text = (
        "<b>🔑 2FA TOTP CODE GENERATOR ⚙️</b>\n\n"
        "<i>Please send your Base32 2FA Secret Key as a text reply to this message, and I will instantly generate the live 6-digit OTP code for you!</i> 🚀\n\n"
        "<i>Example Secret Key:</i> <code>JBSWY3DPEHPK3PXP</code>"
    )
    await query.message.edit_text(text, reply_markup=InlineKeyboardMarkup().add(InlineKeyboardButton("« Back to Tools", callback_data="back_to_tools")), parse_mode="HTML")
    await query.answer()

async def handle_2fa_generation(message: types.Message):
    """
    Generates 6-digit live TOTP code from user provided secret key.
    """
    secret_key = message.text.strip().replace(" ", "")
    
    try:
        totp = pyotp.TOTP(secret_key)
        current_code = totp.now()
        
        response_text = (
            f"<b>✅ 2FA CODE GENERATED SUCCESSFULLY! 🔑</b>\n\n"
            f"🔐 Secret Key: <code>{secret_key}</code>\n"
            f"📱 Live OTP Code: <code>{current_code}</code> 🎯\n\n"
            f"<i>✨ Click the code above to copy instantly! Valid for 30 seconds.</i>"
        )
        await message.reply(response_text, parse_mode="HTML")
    except Exception as e:
        await message.reply(
            f"<b>❌ Invalid Secret Key!</b>\n\n"
            f"<i>Please make sure your Base32 secret key is correct. Error: {str(e)}</i>",
            parse_mode="HTML"
        )

# ==============================================================================
# 3. USA NAME & PROFILE GENERATOR
# ==============================================================================
async def tool_name_generator_callback(query: types.CallbackQuery):
    """
    Generates realistic American names for user profiles.
    """
    first_names = ["James", "John", "Robert", "Michael", "William", "David", "Richard", "Joseph", "Thomas", "Charles", "Mary", "Patricia", "Jennifer", "Linda", "Elizabeth", "Barbara", "Susan", "Jessica", "Sarah", "Karen"]
    last_names = ["Smith", "Johnson", "Williams", "Brown", "Jones", "Miller", "Davis", "Garcia", "Rodriguez", "Wilson", "Martinez", "Anderson", "Taylor", "Thomas", "Hernandez", "Moore", "Martin", "Jackson", "Thompson", "White"]
    
    fname = random.choice(first_names)
    lname = random.choice(last_names)
    age = random.randint(21, 48)
    city = random.choice(["New York, NY", "Los Angeles, CA", "Chicago, IL", "Houston, TX", "Phoenix, AZ", "Philadelphia, PA"])
    
    name_text = (
        f"<b>🇺🇸 USA PROFILE & NAME GENERATOR 📋</b>\n\n"
        f"👤 Full Name: <code>{fname} {lname}</code>\n"
        f"🎂 Age: <code>{age} Years Old</code>\n"
        f"📍 Location: <code>{city}</code>\n"
        f"📧 Dummy Email: <code>{fname.lower()}.{lname.lower()}{random.randint(100,999)}@gmail.com</code>\n\n"
        f"<i>✨ Click details to copy for your verifications! 🚀</i>"
    )

    keyboard = InlineKeyboardMarkup(row_width=2)
    keyboard.add(
        InlineKeyboardButton("🔄 Generate Another ⚡", callback_data="tool_name_gen"),
        InlineKeyboardButton("« Back to Tools", callback_data="back_to_tools")
    )

    await query.message.edit_text(name_text, reply_markup=keyboard, parse_mode="HTML")
    await query.answer()

# ==============================================================================
# 4. REFERRAL & SUPPORT SYSTEM
# ==============================================================================
async def cmd_free_bonus(message: types.Message):
    """
    Provides personal referral link for earning bonuses.
    """
    user_id = message.from_user.id
    ref_link = f"https://t.me/{BOT_USERNAME.replace('@','')}\?start=ref_{user_id}"
    
    text = (
        f"<b>🎁 FREE BONUS & REFERRAL PROGRAM 🚀</b>\n\n"
        f"<i>Invite your friends and earn instant cash bonuses directly to your wallet!</i>\n\n"
        f"🔗 <b>Your Personal Referral Link:</b>\n"
        f"<code>{ref_link}</code>\n\n"
        f"<i>💰 Earn bonus USD for every active user who joins through your link! Share now!</i> ⚡"
    )
    if message.chat.type == "private":
        await message.answer(text, parse_mode="HTML")
    else:
        await message.reply(text, parse_mode="HTML")

async def cmd_support_center(message: types.Message):
    """
    Displays support center and admin contact information.
    """
    text = (
        f"<b>📞 24/7 CUSTOMER SUPPORT CENTER 🛡️</b>\n\n"
        f"<i>Facing any issues with OTP delivery, wallet top-up, or API balance?</i>\n"
        f"<i>We are here to help you around the clock, Boss!</i> 🙏\n\n"
        f"👨‍💻 <b>Official Support Admin:</b> @OwnerAdmin\n"
        f"📢 <b>Updates Channel:</b> @Infinity_X_Number_Bot\n\n"
        f"<i>⚡ Drop a message to our support handle with your User ID for instant assistance!</i>"
    )
    if message.chat.type == "private":
        await message.answer(text, parse_mode="HTML")
    else:
        await message.reply(text, parse_mode="HTML")

# ==============================================================================
# HANDLER REGISTRATION FUNCTION
# ==============================================================================
def register_tools_handlers(dp: Dispatcher):
    dp.register_message_handler(cmd_my_balance, lambda m: m.text == "💳 My Balance")
    dp.register_callback_query_handler(refresh_wallet_callback, lambda c: c.data == "refresh_wallet")
    
    dp.register_message_handler(cmd_tools_menu, lambda m: m.text == "🛠️ Tools & 2FA")
    dp.register_callback_query_handler(tool_2fa_prompt_callback, lambda c: c.data == "tool_2fa_prompt")
    dp.register_callback_query_handler(tool_name_generator_callback, lambda c: c.data == "tool_name_gen")
    
    dp.register_message_handler(handle_2fa_generation, lambda m: len(m.text.strip()) > 10 and not m.text.startswith("/"))
    
    dp.register_message_handler(cmd_free_bonus, lambda m: m.text == "🎁 Free Bonus")
    dp.register_message_handler(cmd_support_center, lambda m: m.text == "📞 Support Center")
    
    dp.register_callback_query_handler(lambda q: q.message.edit_text("Tools closed.", reply_markup=None), lambda c: c.data == "close_tools")
    dp.register_callback_query_handler(cmd_tools_menu, lambda c: c.data == "back_to_tools")
  
