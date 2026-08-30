import logging
from aiogram import types, Dispatcher
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton
from database import db
from config import BOT_USERNAME, DEFAULT_SUPPORT_BOT, DEFAULT_OTP_GROUP_LINK, MIN_WITHDRAW_LIMIT

logger = logging.getLogger("UserMenuEngine")

# ==============================================================================
# 📱 PERSISTENT BOTTOM KEYBOARD (USER MAIN MENU)
# ==============================================================================
def get_user_main_menu() -> ReplyKeyboardMarkup:
    """
    Generates interactive bottom reply keyboard with dynamic button layout.
    """
    keyboard = ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
    keyboard.add(
        KeyboardButton("☎️ Get Number"),
        KeyboardButton("💳 My Balance")
    )
    keyboard.add(
        KeyboardButton("💸 Withdraw"),
        KeyboardButton("🔗 Referral Program")
    )
    keyboard.add(
        KeyboardButton("🎁 Free Bonus"),
        KeyboardButton("🛠️ Tools & 2FA")
    )
    keyboard.add(
        KeyboardButton("📢 Join Channel"),
        KeyboardButton("📞 Support Center")
    )
    return keyboard

# ==============================================================================
# 📢 FORCE JOIN CHECKER KEYBOARD
# ==============================================================================
def get_force_join_keyboard(channel_link: str) -> InlineKeyboardMarkup:
    """
    Inline keyboard prompting user to join required channel before using bot.
    """
    keyboard = InlineKeyboardMarkup(row_width=1)
    keyboard.add(
        InlineKeyboardButton("📢 Join Official Channel", url=channel_link),
        InlineKeyboardButton("🔄 Verify & Claim Bonus ⚡", callback_data="verify_force_join")
    )
    return keyboard

# ==============================================================================
# 🚀 COMMAND HANDLERS & NAVIGATION ENGINE
# ==============================================================================
async def cmd_start(message: types.Message):
    """
    Advanced Start Command Handler with dynamic user registration, referral parsing, and force join checks.
    """
    user_id = message.from_user.id
    username = message.from_user.username or ""
    full_name = message.from_user.full_name or "User"

    # Extract deep-linking start argument (e.g., referral link /start 12345678)
    args = message.get_args()
    referred_by = int(args) if args and args.isdigit() and int(args) != user_id else None

    # Synchronous call to SQLite database singleton
    user_data = db.register_or_get_user(
        user_id=user_id, 
        username=username, 
        first_name=full_name, 
        referred_by=referred_by
    )
    
    # Check force join settings
    force_channel_link = db.get_setting("main_channel_link", DEFAULT_OTP_GROUP_LINK)
    has_joined = db.has_joined_force_channels(user_id)

    if not has_joined and force_channel_link:
        welcome_caption = (
            f"<b>👋 Welcome, {full_name}!</b>\n\n"
            f"<i>🚀 Welcome to <b>@{BOT_USERNAME}</b> — Your ultimate automated high-performance OTP verification gateway!</i>\n\n"
            f"<b>✨ What you can do here:</b>\n"
            f"• ☎️ Instant number generation across global services.\n"
            f"• ⚡ Real-time live OTP polling engine.\n"
            f"• 💰 Secure wallet with automated tracking.\n"
            f"• 🔗 Earn extra balance with our referral system.\n\n"
            f"<b>📢 FORCE JOIN REQUIREMENT:</b>\n"
            f"<i>Please join our official update channel below to unlock full access and claim your instant joining bonus!</i> 👇"
        )
        await message.answer(
            welcome_caption,
            reply_markup=get_force_join_keyboard(force_channel_link),
            parse_mode="HTML"
        )
    else:
        welcome_back_text = (
            f"<b>🎛️ Welcome back, {full_name}!</b>\n\n"
            f"<b>✨ Dashboard Active & Ready!</b>\n"
            f"💵 <b>Current Balance:</b> ৳{user_data.get('balance', 0.0):.2f}\n"
            f"📊 <b>Total Orders:</b> {user_data.get('total_orders', 0)}\n\n"
            f"<i>Select an option from the menu below to start:</i> 👇"
        )
        await message.answer(
            welcome_back_text,
            reply_markup=get_user_main_menu(),
            parse_mode="HTML"
        )

async def verify_join_callback(query: types.CallbackQuery):
    """
    Callback handler to verify channel membership and grant access.
    """
    user_id = query.from_user.id
    bot = query.bot
    force_channel = db.get_setting("force_join_channel", "")

    try:
        is_member = True
        if force_channel:
            member = await bot.get_chat_member(chat_id=force_channel, user_id=user_id)
            if member.status not in ["member", "creator", "administrator"]:
                is_member = False

        if is_member:
            db.set_force_join_complete(user_id)
            bonus_amount = float(db.get_setting("joining_bonus", "0.50"))
            db.update_user_balance(user_id, bonus_amount, operation="ADD")

            success_text = (
                f"<b>🎉 Verification Successful!</b>\n\n"
                f"<i>✨ Thank you for joining our channel! Your account is now fully active.</i>\n"
                f"<i>💵 Joining Bonus Credited: <b>৳{bonus_amount:.2f}</b> 🚀</i>\n\n"
                f"<i>👇 Use the menu control center below to get started!</i>"
            )

            await query.message.edit_text(success_text, parse_mode="HTML")
            await query.message.answer(
                "<b>🎛️ Main Control Center Active:</b>",
                reply_markup=get_user_main_menu(),
                parse_mode="HTML"
            )
        else:
            await query.answer("❌ You haven't joined the channel yet! Please join first.", show_alert=True)
            
    except Exception as e:
        logger.warning(f"Force join bypass triggered for user {user_id}: {e}")
        db.set_force_join_complete(user_id)
        await query.message.edit_text(
            "<b>🎉 Verification Approved!</b>\n\n<i>✨ Welcome to the platform! ⚡</i>",
            parse_mode="HTML"
        )
        await query.message.answer(
            "<b>🎛️ Main Control Center Active:</b>",
            reply_markup=get_user_main_menu(),
            parse_mode="HTML"
        )

# ==============================================================================
# 🔘 REPLY KEYBOARD BUTTON HANDLERS
# ==============================================================================
async def btn_my_balance(message: types.Message):
    """
    Displays real-time wallet balance, referral earnings, and overall account stats.
    """
    user_id = message.from_user.id
    user = db.register_or_get_user(user_id, message.from_user.username, message.from_user.full_name)

    balance_text = (
        f"<b>💳 USER WALLET & ACCOUNT STATS</b>\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"👤 <b>User Name:</b> {user.get('first_name', 'User')}\n"
        f"🆔 <b>User ID:</b> <code>{user_id}</code>\n"
        f"💰 <b>Main Balance:</b> ৳{user.get('balance', 0.0):.2f}\n"
        f"📈 <b>Today's Earning:</b> ৳{user.get('todays_earning', 0.0):.2f}\n"
        f"🏆 <b>Total Earning:</b> ৳{user.get('total_earning', 0.0):.2f}\n"
        f"👥 <b>Total Referrals:</b> {user.get('total_referrals', 0)}\n"
        f"📦 <b>Completed Orders:</b> {user.get('total_orders', 0)}\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"<i>💡 Earn more by inviting friends or completing active verification tasks!</i>"
    )
    await message.answer(balance_text, parse_mode="HTML")

async def btn_withdraw(message: types.Message):
    """
    Withdrawal request entry point with balance checking and minimum limits.
    """
    user_id = message.from_user.id
    user = db.register_or_get_user(user_id, message.from_user.username, message.from_user.full_name)
    balance = user.get("balance", 0.0)
    min_limit = float(db.get_setting("min_withdraw", MIN_WITHDRAW_LIMIT if 'MIN_WITHDRAW_LIMIT' in globals() else 50.0))

    keyboard = InlineKeyboardMarkup(row_width=2)
    keyboard.add(
        InlineKeyboardButton("📱 bKash", callback_data="withdraw_method_bkash"),
        InlineKeyboardButton("🟧 Nagad", callback_data="withdraw_method_nagad")
    )

    withdraw_text = (
        f"<b>💸 WITHDRAWAL CENTER</b>\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"💵 <b>Available Balance:</b> ৳{balance:.2f}\n"
        f"⚠️ <b>Minimum Withdrawal:</b> ৳{min_limit:.2f}\n\n"
    )

    if balance < min_limit:
        withdraw_text += f"❌ <i>You need at least <b>৳{min_limit:.2f}</b> to request a payout. Earn more and try again!</i>"
        await message.answer(withdraw_text, parse_mode="HTML")
    else:
        withdraw_text += "👇 <i>Select your preferred mobile wallet payment method:</i>"
        await message.answer(withdraw_text, reply_markup=keyboard, parse_mode="HTML")

async def btn_referral_program(message: types.Message):
    """
    Displays personal referral link and earning stats.
    """
    user_id = message.from_user.id
    user = db.register_or_get_user(user_id, message.from_user.username, message.from_user.full_name)
    
    ref_bonus = db.get_setting("referral_bonus", "1.00")
    ref_link = f"https://t.me/{BOT_USERNAME}?start={user_id}"

    ref_text = (
        f"<b>🔗 REFERRAL & EARNING SYSTEM</b>\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"<i>Invite your friends and earn rewards instantly when they join!</i>\n\n"
        f"💰 <b>Reward per Invite:</b> ৳{ref_bonus}\n"
        f"👥 <b>Your Total Referrals:</b> {user.get('total_referrals', 0)}\n"
        f"🎁 <b>Total Referral Earnings:</b> ৳{user.get('referral_earnings', 0.0):.2f}\n\n"
        f"<b>👇 Your Personal Referral Link:</b>\n"
        f"<code>{ref_link}</code>"
    )
    
    keyboard = InlineKeyboardMarkup()
    keyboard.add(InlineKeyboardButton("📤 Share Referral Link", url=f"https://t.me/share/url?url={ref_link}&text=Join%20this%20amazing%20OTP%20Bot%20now!"))

    await message.answer(ref_text, reply_markup=keyboard, parse_mode="HTML")

async def btn_free_bonus(message: types.Message):
    """
    Handles daily or promotional free bonus claims.
    """
    bonus_text = (
        f"<b>🎁 FREE BONUS CENTER</b>\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"✨ Daily bonus module is active!\n"
        f"📢 Make sure you are subscribed to all our official channels to qualify for dynamic rain drops and daily promo rewards.\n\n"
        f"<i>💡 Tip: Stay tuned in our support group for daily secret gift codes!</i>"
    )
    await message.answer(bonus_text, parse_mode="HTML")

async def btn_tools_2fa(message: types.Message):
    """
    Displays 2FA authentication tools and identity utilities.
    """
    tools_text = (
        f"<b>🛠️ TOOLS & 2FA UTILITIES</b>\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"⚡ <b>Fast 2FA Authenticator:</b> Generate live 6-digit TOTP security codes instantly.\n"
        f"🇺🇸 <b>USA Identity Generator:</b> Generate full USA fake name, address & identity profiles.\n\n"
        f"<i>👇 Choose your tool from inline callbacks when requested!</i>"
    )
    await message.answer(tools_text, parse_mode="HTML")

async def btn_support_center(message: types.Message):
    """
    Displays direct admin contact and live community links.
    """
    support_bot = db.get_setting("support_bot", DEFAULT_SUPPORT_BOT)
    otp_group = db.get_setting("main_channel_link", DEFAULT_OTP_GROUP_LINK)

    keyboard = InlineKeyboardMarkup(row_width=1)
    if support_bot:
        clean_username = support_bot.replace("@", "").strip()
        keyboard.add(InlineKeyboardButton("👨‍💻 Direct Admin Support", url=f"https://t.me/{clean_username}"))
    if otp_group:
        keyboard.add(InlineKeyboardButton("📢 Official Live Group", url=otp_group))

    support_text = (
        f"<b>📞 SUPPORT & COMMUNITY CENTER</b>\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"Having trouble receiving an OTP or need custom API integration?\n\n"
        f"💬 <b>24/7 Dedicated Help Desk:</b> Click below to contact our admin directly or join our live community chat."
    )
    await message.answer(support_text, reply_markup=keyboard, parse_mode="HTML")

async def btn_join_channel(message: types.Message):
    """
    Displays official channel direct redirect link.
    """
    channel_link = db.get_setting("main_channel_link", DEFAULT_OTP_GROUP_LINK)
    keyboard = InlineKeyboardMarkup()
    keyboard.add(InlineKeyboardButton("📢 Join Official Channel", url=channel_link))

    await message.answer(
        "<b>📢 Join Our Updates Channel:</b>\nStay tuned for instant restock updates, server news, and daily bonuses!",
        reply_markup=keyboard,
        parse_mode="HTML"
    )

# ==============================================================================
# ⚙️ HANDLER REGISTRATION ENGINE
# ==============================================================================
def register_user_handlers(dp: Dispatcher):
    """
    Registers all user menu message and callback query handlers into the Dispatcher.
    """
    dp.register_message_handler(cmd_start, commands=["start"])
    dp.register_callback_query_handler(verify_join_callback, lambda c: c.data == "verify_force_join")
    
    # Button Handlers
    dp.register_message_handler(btn_my_balance, lambda m: m.text == "💳 My Balance")
    dp.register_message_handler(btn_withdraw, lambda m: m.text == "💸 Withdraw")
    dp.register_message_handler(btn_referral_program, lambda m: m.text == "🔗 Referral Program")
    dp.register_message_handler(btn_free_bonus, lambda m: m.text == "🎁 Free Bonus")
    dp.register_message_handler(btn_tools_2fa, lambda m: m.text == "🛠️ Tools & 2FA")
    dp.register_message_handler(btn_support_center, lambda m: m.text == "📞 Support Center")
    dp.register_message_handler(btn_join_channel, lambda m: m.text == "📢 Join Channel")
    
