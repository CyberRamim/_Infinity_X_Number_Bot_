import asyncio
import logging
from aiogram import types, Dispatcher
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from database import db
from voltx_api import voltx_api
from config import OTP_EXPIRE_TIME_SECONDS, TIMER_REFRESH_INTERVAL

logger = logging.getLogger("NumberFlowEngine")

# ==============================================================================
# 1. SERVICE & COUNTRY SELECTION KEYBOARDS
# ==============================================================================
def get_services_keyboard() -> InlineKeyboardMarkup:
    """
    Generates dynamic inline keyboard with active services fetched directly from SQLite DB.
    """
    keyboard = InlineKeyboardMarkup(row_width=2)
    services = db.get_active_services()
    
    if not services:
        # Fallback default services if database is empty
        keyboard.add(
            InlineKeyboardButton("✈️ Telegram", callback_data="srv_tg"),
            InlineKeyboardButton("💬 WhatsApp", callback_data="srv_wa")
        )
        keyboard.add(
            InlineKeyboardButton("📘 Facebook", callback_data="srv_fb"),
            InlineKeyboardButton("📸 Instagram", callback_data="srv_ig")
        )
    else:
        for srv in services:
            icon = srv.get("icon", "📱")
            name = srv.get("service_name", "Service")
            s_key = srv.get("service_key", "srv")
            keyboard.insert(
                InlineKeyboardButton(
                    f"{icon} {name} ⚡", 
                    callback_data=f"srv_{s_key}"
                )
            )
            
    keyboard.add(InlineKeyboardButton("❌ Cancel / Back", callback_data="cancel_flow"))
    return keyboard

def get_countries_keyboard(service_code: str) -> InlineKeyboardMarkup:
    """
    Generates dynamic inline keyboard for active countries with reward rates and flags.
    """
    keyboard = InlineKeyboardMarkup(row_width=2)
    countries = db.get_active_countries()
    
    if not countries:
        keyboard.add(
            InlineKeyboardButton("🇧🇩 Bangladesh (BD)", callback_data=f"cnt_{service_code}_BD"),
            InlineKeyboardButton("🇺🇸 United States (US)", callback_data=f"cnt_{service_code}_US")
        )
    else:
        for cnt in countries:
            flag = cnt.get("flag", "🌐")
            name = cnt.get("country_name", "Country")
            code = cnt.get("country_code", "XX").upper()
            rate = cnt.get("reward_rate", 0.0)
            keyboard.insert(
                InlineKeyboardButton(
                    f"{flag} {name} (৳{rate:.2f})", 
                    callback_data=f"cnt_{service_code}_{code}"
                )
            )
            
    keyboard.add(InlineKeyboardButton("« 🔙 Back to Services", callback_data="back_to_services"))
    return keyboard

# ==============================================================================
# 2. STEP 1: USER CLICKS "GET NUMBER"
# ==============================================================================
async def cmd_get_number(message: types.Message):
    """
    Initiates the number purchase flow by showing available services.
    """
    text = (
        "<b>☎️ SELECT SERVICE & PLATFORM 🚀</b>\n"
        "━━━━━━━━━━━━━━━━━━━━━\n"
        "<i>👇 Choose the application you need the OTP verification for:</i>"
    )
    await message.answer(text, reply_markup=get_services_keyboard(), parse_mode="HTML")

async def callback_service_selected(query: types.CallbackQuery):
    """
    Handles service selection and presents available countries.
    """
    service_code = query.data.split("_")[1]
    text = (
        f"<b>🌐 SELECT COUNTRY & REGION 🇧🇩🇺🇸</b>\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"✨ <i>Selected Service:</i> <code>{service_code.upper()}</code> ✈️\n\n"
        f"<i>👇 Choose your target country from below:</i>"
    )
    await query.message.edit_text(text, reply_markup=get_countries_keyboard(service_code), parse_mode="HTML")
    await query.answer()

async def callback_back_to_services(query: types.CallbackQuery):
    """
    Returns user back to service selection menu cleanly.
    """
    text = (
        "<b>☎️ SELECT SERVICE & PLATFORM 🚀</b>\n"
        "━━━━━━━━━━━━━━━━━━━━━\n"
        "<i>👇 Choose the application you need the OTP verification for:</i>"
    )
    await query.message.edit_text(text, reply_markup=get_services_keyboard(), parse_mode="HTML")
    await query.answer()

# ==============================================================================
# 3. STEP 2: NUMBER PURCHASE & LIVE TIMER ENGINE
# ==============================================================================
async def callback_country_selected(query: types.CallbackQuery):
    """
    Executes VoltxSMS API call using multi-failover and initiates safe live timer polling.
    """
    user_id = query.from_user.id
    data_parts = query.data.split("_")
    service_code = data_parts[1]
    country_code = data_parts[2]

    # Dynamic loading animation feedback
    await query.message.edit_text(
        "<b>🌀 CONNECTING TO VOLTXSMS GATEWAY...</b>\n"
        "━━━━━━━━━━━━━━━━━━━━━\n"
        "<i>⚡ Allocating a fresh high-speed phone number... Please wait!</i> ⏳",
        parse_mode="HTML"
    )

    # Call VoltxSMS API gateway safely
    try:
        result = await voltx_api.get_number(country_code=country_code, service_code=service_code)
    except Exception as e:
        logger.error(f"VoltxSMS API Error: {e}")
        result = {"success": False, "message": "API Connection Timeout."}

    if not result.get("success"):
        error_msg = result.get("message", "No stock available across ranges.")
        await query.message.edit_text(
            f"<b>❌ NUMBER ALLOCATION FAILED!</b>\n"
            f"━━━━━━━━━━━━━━━━━━━━━\n"
            f"⚠️ <i>Reason: {error_msg}</i>\n\n"
            f"<i>🔄 Please try again later or choose another country.</i>",
            reply_markup=get_services_keyboard(),
            parse_mode="HTML"
        )
        return

    phone_number = result.get("phone_number")
    order_id = result.get("order_id")
    used_range = result.get("used_range", "Standard")

    # Live Timer & Polling Loop
    total_seconds = OTP_EXPIRE_TIME_SECONDS
    last_timer_str = ""

    for remaining in range(total_seconds, 0, -TIMER_REFRESH_INTERVAL):
        # 1. Check if OTP has arrived via VoltxSMS API polling
        try:
            otp_check = await voltx_api.check_otp(order_id)
        except Exception:
            otp_check = {"success": False}
        
        if otp_check.get("success"):
            otp_code = otp_check.get("otp")
            
            # Log completed transaction and credit reward
            countries = db.get_active_countries()
            reward = next((c.get("reward_rate", 0.5) for c in countries if c.get("country_code") == country_code), 0.5)
            db.log_transaction(user_id, service_code, country_code, phone_number, otp_code, reward)
            db.update_user_balance(user_id, reward, operation="ADD")

            success_caption = (
                f"<b>🎉 OTP RECEIVED SUCCESSFULLY! 🚀</b>\n"
                f"━━━━━━━━━━━━━━━━━━━━━\n"
                f"📱 <b>Number:</b> <code>{phone_number}</code>\n"
                f"🔑 <b>OTP Code:</b> <code>{otp_code}</code> 🎯\n"
                f"💵 <b>Reward Credited:</b> ৳{reward:.2f}\n"
                f"━━━━━━━━━━━━━━━━━━━━━\n"
                f"<i>✨ Tap code above to copy! Powered by VoltxSMS.</i>"
            )
            
            keyboard = InlineKeyboardMarkup()
            keyboard.add(InlineKeyboardButton("🔄 Get Another Number ☎️", callback_data="restart_number_flow"))
            
            try:
                await query.message.edit_text(success_caption, reply_markup=keyboard, parse_mode="HTML")
            except Exception:
                await query.message.answer(success_caption, reply_markup=keyboard, parse_mode="HTML")
            return

        # 2. Live timer countdown animation
        mins, secs = divmod(remaining, 60)
        timer_str = f"{mins:02d}:{secs:02d}"

        if timer_str != last_timer_str:
            last_timer_str = timer_str
            active_caption = (
                f"<b>☎️ ACTIVE NUMBER SESSION ⏳</b>\n"
                f"━━━━━━━━━━━━━━━━━━━━━\n"
                f"📱 <b>Number:</b> <code>{phone_number}</code>\n"
                f"🌐 <b>Country:</b> <b>{country_code.upper()}</b> | Range: <code>{used_range}</code>\n"
                f"✈️ <b>Service:</b> <b>{service_code.upper()}</b>\n\n"
                f"⏱️ <b>Live Timer:</b> <code>{timer_str}</code> remaining 🔄\n"
                f"<i>Status: 🌀 Waiting for SMS/OTP arrival automatically...</i>"
            )

            cancel_kb = InlineKeyboardMarkup()
            cancel_kb.add(InlineKeyboardButton("❌ Cancel Order", callback_data=f"cancel_order_{order_id}"))

            try:
                await query.message.edit_text(active_caption, reply_markup=cancel_kb, parse_mode="HTML")
            except Exception:
                pass  # Avoid telegram edit flood rate-limit error

        # Wait interval
        await asyncio.sleep(TIMER_REFRESH_INTERVAL)

    # Session Expired
    await query.message.edit_text(
        "<b>⌛ SESSION EXPIRED!</b>\n"
        "━━━━━━━━━━━━━━━━━━━━━\n"
        "<i>The window for this number has expired. No OTP was received within the allocated time.</i>",
        reply_markup=get_services_keyboard(),
        parse_mode="HTML"
    )

# ==============================================================================
# 4. CANCELLATION & HANDLER REGISTRATION
# ==============================================================================
async def cancel_order_callback(query: types.CallbackQuery):
    """
    Handles user cancellation of active order.
    """
    order_id = query.data.split("_")[2]
    try:
        await voltx_api.cancel_number(order_id)
    except Exception as e:
        logger.warning(f"Failed to send cancel to API: {e}")

    await query.message.edit_text(
        "<b>❌ ORDER CANCELLED SUCCESSFULLY!</b>\n"
        "━━━━━━━━━━━━━━━━━━━━━\n"
        "<i>Your active number session has been terminated safely.</i>",
        reply_markup=get_services_keyboard(),
        parse_mode="HTML"
    )

async def cancel_flow_callback(query: types.CallbackQuery):
    """
    Deletes selection flow window cleanly.
    """
    try:
        await query.message.delete()
    except Exception:
        pass

def register_number_flow_handlers(dp: Dispatcher):
    """
    Registers all handlers cleanly into the Dispatcher.
    """
    dp.register_message_handler(cmd_get_number, lambda m: m.text == "☎️ Get Number")
    dp.register_callback_query_handler(callback_service_selected, lambda c: c.data.startswith("srv_"))
    dp.register_callback_query_handler(callback_country_selected, lambda c: c.data.startswith("cnt_"))
    dp.register_callback_query_handler(cancel_order_callback, lambda c: c.data.startswith("cancel_order_"))
    dp.register_callback_query_handler(cancel_flow_callback, lambda c: c.data == "cancel_flow")
    dp.register_callback_query_handler(cmd_get_number, lambda c: c.data == "restart_number_flow")
    dp.register_callback_query_handler(callback_back_to_services, lambda c: c.data == "back_to_services")
    
