import asyncio
import pyotp
from datetime import datetime
from aiogram import Router, F, types
from aiogram.types import Message, CallbackQuery, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

router = Router()

# ============================================
# 🧠 FSM States
# ============================================
class TwoFAStates(StatesGroup):
    waiting_key = State()

# ============================================
# 🔐 2FA Main Menu
# ============================================
@router.message(F.text == "🔐 2FA Online")
async def twofa_menu(message: Message, state: FSMContext):
    """2FA মেইন মেনু"""
    await state.clear()

    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text="📤 Paste Secret Key", callback_data="2fa_paste_key")
    )
    builder.row(
        InlineKeyboardButton(text="⬅️ Back", callback_data="back_to_menu")
    )

    await message.answer(
        "🔐 **2FA OTP Generator**\n"
        "━━━━━━━━━━━━━━━━━━━━━\n"
        "📝 **Paste your 2FA Secret Key**\n\n"
        "💡 Example: `JBSWY3DPEHPK3PXP`\n\n"
        "━━━━━━━━━━━━━━━━━━━━━\n"
        "⏳ The key must be Base32 encoded.\n"
        "🔑 OTP will be generated instantly.\n"
        "━━━━━━━━━━━━━━━━━━━━━",
        reply_markup=builder.as_markup(),
        parse_mode="Markdown"
    )

# ============================================
# 📤 Paste Secret Key
# ============================================
@router.callback_query(F.data == "2fa_paste_key")
async def twofa_paste_key(call: CallbackQuery, state: FSMContext):
    """Secret Key পেস্ট করার জন্য প্রম্পট"""
    await state.set_state(TwoFAStates.waiting_key)

    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text="⬅️ Back", callback_data="2fa_online")
    )

    await call.message.edit_text(
        "🔐 **Enter Your 2FA Secret Key**\n"
        "━━━━━━━━━━━━━━━━━━━━━\n"
        "📝 Please paste your secret key below.\n\n"
        "💡 Example: `JBSWY3DPEHPK3PXP`\n\n"
        "━━━━━━━━━━━━━━━━━━━━━\n"
        "📌 **Send your secret key:**",
        reply_markup=builder.as_markup(),
        parse_mode="Markdown"
    )

# ============================================
# 🔑 Generate OTP
# ============================================
@router.message(TwoFAStates.waiting_key)
async def twofa_generate(message: Message, state: FSMContext):
    """Secret Key থেকে OTP জেনারেট করা"""
    secret = message.text.strip().replace(" ", "").upper()

    # 🔒 ভ্যালিডেশন
    if len(secret) < 16:
        await message.answer(
            "❌ **Invalid Secret Key!**\n"
            "━━━━━━━━━━━━━━━━━━━━━\n"
            "💡 The key must be at least 16 characters long.\n"
            "💡 Example: `JBSWY3DPEHPK3PXP`"
        )
        return

    try:
        totp = pyotp.TOTP(secret)
        otp = totp.now()
        remaining = totp.interval - (datetime.now().timestamp() % totp.interval)

        # 📋 বাটন তৈরি
        builder = InlineKeyboardBuilder()
        builder.row(
            InlineKeyboardButton(text="🔄 Refresh OTP", callback_data=f"2fa_refresh_{secret}")
        )
        builder.row(
            InlineKeyboardButton(text="📋 Copy OTP", callback_data=f"copy_otp_{otp}")
        )
        builder.row(
            InlineKeyboardButton(text="⬅️ Back", callback_data="2fa_online")
        )

        # 📩 OTP মেসেজ
        msg = await message.answer(
            f"🔐 **2FA OTP Generated!**\n"
            f"━━━━━━━━━━━━━━━━━━━━━\n"
            f"🔑 **OTP Code:** `{otp}`\n"
            f"⏳ **Expires in:** `{int(remaining)}s`\n"
            f"━━━━━━━━━━━━━━━━━━━━━\n"
            f"💡 Tap on the OTP to copy.",
            reply_markup=builder.as_markup(),
            parse_mode="Markdown"
        )

        # ⏳ টাইমার লুপ (প্রতি ৫ সেকেন্ড)
        while remaining > 0:
            await asyncio.sleep(5)
            remaining -= 5

            if remaining <= 0:
                # ⏳ OTP এক্সপায়ার
                builder2 = InlineKeyboardBuilder()
                builder2.row(
                    InlineKeyboardButton(text="🔄 Refresh OTP", callback_data=f"2fa_refresh_{secret}")
                )
                builder2.row(
                    InlineKeyboardButton(text="⬅️ Back", callback_data="2fa_online")
                )

                await msg.edit_text(
                    "⏳ **OTP Expired!**\n"
                    "━━━━━━━━━━━━━━━━━━━━━\n"
                    "❌ The OTP code has expired.\n"
                    "💡 Click **Refresh OTP** to get a new code.\n"
                    "━━━━━━━━━━━━━━━━━━━━━",
                    reply_markup=builder2.as_markup(),
                    parse_mode="Markdown"
                )
                break
            else:
                # 🔄 টাইমার আপডেট
                new_otp = pyotp.TOTP(secret).now()
                await msg.edit_text(
                    f"🔐 **2FA OTP Generated!**\n"
                    f"━━━━━━━━━━━━━━━━━━━━━\n"
                    f"🔑 **OTP Code:** `{new_otp}`\n"
                    f"⏳ **Expires in:** `{int(remaining)}s`\n"
                    f"━━━━━━━━━━━━━━━━━━━━━\n"
                    f"💡 Tap on the OTP to copy.",
                    reply_markup=builder.as_markup(),
                    parse_mode="Markdown"
                )

        await state.clear()

    except Exception as e:
        await message.answer(
            f"❌ **Invalid Secret Key!**\n"
            f"━━━━━━━━━━━━━━━━━━━━━\n"
            f"💡 Please make sure you entered a valid Base32 key.\n"
            f"💡 Example: `JBSWY3DPEHPK3PXP`\n"
            f"━━━━━━━━━━━━━━━━━━━━━\n"
            f"📝 Error: {str(e)}"
        )
        await state.clear()

# ============================================
# 🔄 Refresh OTP
# ============================================
@router.callback_query(F.data.startswith("2fa_refresh_"))
async def twofa_refresh(call: CallbackQuery):
    """OTP রিফ্রেশ"""
    secret = call.data.replace("2fa_refresh_", "")

    # ✅ নতুন OTP জেনারেট
    try:
        totp = pyotp.TOTP(secret)
        otp = totp.now()
        remaining = totp.interval - (datetime.now().timestamp() % totp.interval)

        builder = InlineKeyboardBuilder()
        builder.row(
            InlineKeyboardButton(text="🔄 Refresh OTP", callback_data=f"2fa_refresh_{secret}")
        )
        builder.row(
            InlineKeyboardButton(text="📋 Copy OTP", callback_data=f"copy_otp_{otp}")
        )
        builder.row(
            InlineKeyboardButton(text="⬅️ Back", callback_data="2fa_online")
        )

        await call.message.edit_text(
            f"🔐 **2FA OTP Generated!**\n"
            f"━━━━━━━━━━━━━━━━━━━━━\n"
            f"🔑 **OTP Code:** `{otp}`\n"
            f"⏳ **Expires in:** `{int(remaining)}s`\n"
            f"━━━━━━━━━━━━━━━━━━━━━\n"
            f"💡 Tap on the OTP to copy.",
            reply_markup=builder.as_markup(),
            parse_mode="Markdown"
        )
        await call.answer("🔄 OTP Refreshed!", show_alert=False)

    except Exception as e:
        await call.answer("❌ Invalid Secret Key!", show_alert=True)

# ============================================
# 📋 Copy OTP
# ============================================
@router.callback_query(F.data.startswith("copy_otp_"))
async def copy_otp(call: CallbackQuery):
    """OTP কপি"""
    otp = call.data.replace("copy_otp_", "")
    await call.answer(f"🔑 {otp} copied to clipboard!", show_alert=True)

# ============================================
# 🔙 Back to 2FA Menu
# ============================================
@router.callback_query(F.data == "2fa_online")
async def twofa_back(call: CallbackQuery, state: FSMContext):
    """2FA মেনুতে ফেরত"""
    await state.clear()
    await twofa_menu(call.message, state)
