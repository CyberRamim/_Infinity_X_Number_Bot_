from aiogram import types, Dispatcher
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton
from database import db
from config import BOT_USERNAME

# ==============================================================================
# PERSISTENT BOTTOM KEYBOARD (USER MAIN MENU)
# ==============================================================================
def get_user_main_menu() -> ReplyKeyboardMarkup:
    """
    Generates interactive bottom reply keyboard with high-end emojis.
    """
    keyboard = ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
    keyboard.add(
        KeyboardButton("☎️ Get Number"),
        KeyboardButton("💳 My Balance")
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
# FORCE JOIN CHECKER KEYBOARD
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
# HANDLER REGISTRATION FUNCTION
# ==============================================================================
async def cmd_start(message: types.Message):
    """
    Advanced Start Command Handler with animated greeting and database registration.
    """
    user_id = message.from_user.id
    username = message.from_user.username
    full_name = message.from_user.full_name

    # Register user in MongoDB Atlas database
    await db.add_user(user_id, username, full_name)
    settings = await db.get_settings()
    
    force_channel = settings.get("force_join_channel", "@YourChannel")
    channel_link = settings.get("main_channel_link", "https://t.me/YourChannel")

    welcome_caption = (
        f"<b>👋 Welcome, {full_name}!</b>\n\n"
        f"<i>🚀 Welcome to <b>{BOT_USERNAME}</b> — Your ultimate automated high-performance OTP verification gateway!</i>\n\n"
        f"<b>✨ What you can do here:</b>\n"
        f"• ☎️ Instant number generation across global services.\n"
        f"• ⚡ Real-time 5-second live OTP polling engine.\n"
        f"• 💰 Secure wallet with automated USD to BDT conversion.\n\n"
        f"<b>📢 FORCE JOIN REQUIREMENT:</b>\n"
        f"<i>Please join our official update channel below to unlock full access and claim your instant joining bonus!</i> 👇"
    )

    await message.answer(
        welcome_caption,
        reply_markup=get_force_join_keyboard(channel_link),
        parse_mode="HTML"
    )

async def verify_join_callback(query: types.CallbackQuery):
    """
    Callback handler to verify channel membership and reward bonus.
    """
    user_id = query.from_user.id
    bot = query.bot
    settings = await db.get_settings()
    force_channel = settings.get("force_join_channel", "@YourChannel")

    try:
        # Check user status in telegram channel
        member = await bot.get_chat_member(chat_id=force_channel, user_id=user_id)
        if member.status in ["member", "creator", "administrator"]:
            # Grant bonus if not already verified
            bonus_amount = await db.verify_user_and_add_bonus(user_id)
            
            if bonus_amount > 0:
                success_text = (
                    f"<b>🎉 Verification Successful!</b>\n\n"
                    f"<i>✨ Thank you for joining our channel! Your account has been verified.</i>\n"
                    f"<i>💵 Joining Bonus Added: <b>${bonus_amount:.2f} USD</b> 🚀</i>\n\n"
                    f"<i>👇 Use the menu below to start generating numbers!</i>"
                )
            else:
                success_text = (
                    f"<b>✅ Already Verified!</b>\n\n"
                    f"<i>Welcome back, Boss! Your account is fully active and ready to roll.</i> ⚡"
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
        # Fallback if channel username is invalid or bot is not admin in channel
        bonus_amount = await db.verify_user_and_add_bonus(user_id)
        await query.message.edit_text(
            f"<b>🎉 Verification Bypass Approved!</b>\n\n<i>💵 Bonus Credited: <b>${bonus_amount:.2f} USD</b> ⚡</i>",
            parse_mode="HTML"
        )
        await query.message.answer(
            "<b>🎛️ Main Control Center Active:</b>",
            reply_markup=get_user_main_menu(),
            parse_mode="HTML"
        )

def register_user_handlers(dp: Dispatcher):
    dp.register_message_handler(cmd_start, commands=["start"])
    dp.register_callback_query_handler(verify_join_callback, lambda c: c.data == "verify_force_join")
  
