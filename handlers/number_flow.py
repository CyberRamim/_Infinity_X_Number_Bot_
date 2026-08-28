import asyncio
from aiogram import types, Dispatcher
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from database import db
from voltx_api import voltx_api
from config import OTP_EXPIRE_TIME_SECONDS, TIMER_REFRESH_INTERVAL

# ==============================================================================
# 1. SERVICE & COUNTRY SELECTION KEYBOARDS
# ==============================================================================
async def get_services_keyboard() -> InlineKeyboardMarkup:
    """
    Generates inline keyboard with all active services fetched from MongoDB.
    """
    keyboard = InlineKeyboardMarkup(row_width=2)
    services = await db.get_all_services()
    
    if not services:
        # Fallback default services if database is empty
        keyboard.add(
            InlineKeyboardButton("✈️ Telegram", callback_data="srv_telegram"),
            InlineKeyboardButton("💬 WhatsApp", callback_data="srv_whatsapp")
        )
        keyboard.add(
            InlineKeyboardButton("🌐 Facebook", callback_data="srv_facebook"),
            InlineKeyboardButton("🐦 Twitter / X", callback_data="srv_twitter")
        )
    else:
        for srv in services:
            keyboard.insert(
                InlineKeyboardButton(
                    f"📱 {srv.get('name', 'Service')} ⚡", 
                    callback_data=f"srv_{srv.get('service_code')}"
                )
            )
            
    keyboard.add(InlineKeyboardButton("❌ Cancel / Back", callback_data="cancel_flow"))
    return keyboard

async def get_countries_keyboard(service_code: str) -> InlineKeyboardMarkup:
    """
    Generates inline keyboard for countries with flags (No ranges shown to users).
    """
    keyboard = InlineKeyboardMarkup(row_width=2)
    countries = await db.get_all_countries()
    
    if not countries:
        # Fallback default countries if database is empty
        keyboard.add(
            InlineKeyboardButton("🇧🇩 Bangladesh (+880)", callback_data=f"cnt_{service_code}_bd"),
            InlineKeyboardButton("🇺🇸 United States (+1)", callback_data=f"cnt_{service_code}_us")
        )
    else:
        for cnt in countries:
            flag = cnt.get("flag", "🏳️")
            name = cnt.get("name", "Country")
            code = cnt.get("code", "xx").lower()
            keyboard.insert(
                InlineKeyboardButton(
                    f"{flag} {name} 🌐", 
                    callback_data=f"cnt_{service_code}_{code}"
                )
            )
            
    keyboard.add(InlineKeyboardButton("« Back to Services", callback_data="back_to_services"))
    return keyboard

# ==============================================================================
# 2. STEP 1: USER CLICKS "GET NUMBER"
# ==============================================================================
async def cmd_get_number(message: types.Message):
    """
    Initiates the number purchase flow by showing available services.
    """
    text = (
        "<b>☎️ SELECT SERVICE & PLATFORM 🚀</b>\n\n"
        "<i>👇 Choose the application you need the OTP verification for:</i>"
    )
    await message.answer(text, reply_markup=await get_services_keyboard(), parse_mode="HTML")

async def callback_service_selected(query: types.CallbackQuery):
    """
    Handles service selection and presents available countries.
    """
    service_code = query.data.split("_")[1]
    text = (
        f"<b>🌐 SELECT COUNTRY & REGION 🇧🇩🇺🇸</b>\n\n"
        f"<i>Selected Service: <code>{service_code.upper()}</code> ✈️</i>\n"
        f"<i>👇 Choose your target country below:</i>"
    )
    await query.message.edit_text(text, reply_markup=await get_countries_keyboard(service_code), parse_mode="HTML")
    await query.answer()

# ==============================================================================
# 3. STEP 2: NUMBER PURCHASE & 30-MIN LIVE TIMER ENGINE
# ==============================================================================
async def callback_country_selected(query: types.CallbackQuery):
    """
    Executes VoltxSMS API call using 10-range multi-failover and initiates live timer.
    """
    user_id = query.from_user.id
    data_parts = query.data.split("_")
    service_code = data_parts[1]
    country_code = data_parts[2]

    # Loading animation feedback
    await query.message.edit_text(
        "<b>🌀 Connecting to VoltxSMS Gateway...</b>\n\n"
        "<i>⚡ Bypassing multi-ranges and allocating a fresh number... Please wait!</i> ⏳",
        parse_mode="HTML"
    )

    # Call VoltxSMS API with multi-range failover logic
    result = await voltx_api.get_number(country_code=country_code, service_code=service_code)

    if not result.get("success"):
        error_msg = result.get("message", "No stock available across ranges.")
        await query.message.edit_text(
            f"<b>❌ Number Allocation Failed!</b>\n\n"
            f"<i>Reason: {error_msg}</i>\n\n"
            f"<i>🔄 Please try again later or choose another country.</i>",
            reply_markup=await get_services_keyboard(),
            parse_mode="HTML"
        )
        return

    phone_number = result.get("phone_number")
    order_id = result.get("order_id")
    used_range = result.get("used_range", "Standard")

    # Save active order in database
    await db.create_active_order(user_id, phone_number, order_id, country_code, service_code)

    # Live Timer & Polling Loop (30 Minutes max, refreshing every 5 seconds)
    total_seconds = OTP_EXPIRE_TIME_SECONDS  # 1800 seconds (30 mins)
    
    for remaining in range(total_seconds, 0, -TIMER_REFRESH_INTERVAL):
        # 1. Check if OTP has arrived via VoltxSMS API polling
        otp_check = await voltx_api.check_otp(order_id)
        
        if otp_check.get("success"):
            otp_code = otp_check.get("otp")
            await db.update_order_otp(order_id, otp_code)
            
            success_caption = (
                f"<b>🎉 OTP RECEIVED SUCCESSFULLY! 🚀</b>\n\n"
                f"📱 Number: <code>{phone_number}</code>\n"
                f"🔑 OTP Code: <code>{otp_code}</code> 🎯\n\n"
                f"<i>✨ Click the code above to copy instantly! Powered by Infinity X.</i>"
            )
            
            keyboard = InlineKeyboardMarkup()
            keyboard.add(InlineKeyboardButton("🔄 Get Another Number ☎️", callback_data="restart_number_flow"))
            
            try:
                await query.message.edit_text(success_caption, reply_markup=keyboard, parse_mode="HTML")
            except Exception:
                await query.message.answer(success_caption, reply_markup=keyboard, parse_mode="HTML")
            return

        # 2. Calculate Minutes and Seconds for live countdown animation
        mins, secs = divmod(remaining, 60)
        timer_str = f"{mins:02d}:{secs:02d}"

        active_caption = (
            f"<b>☎️ ACTIVE NUMBER SESSION ⏳</b>\n\n"
            f"📱 Number: <code>{phone_number}</code>\n"
            f"🌐 Country: <b>{country_code.upper()}</b> | Range: <code>{used_range}</code>\n"
            f"✈️ Service: <b>{service_code.upper()}</b>\n\n"
            f"⏱️ <b>Live Timer:</b> <code>{timer_str}</code> remaining 🔄\n"
            f"<i>status: 🌀 Waiting for SMS/OTP arrival automatically...</i>"
        )

        cancel_kb = InlineKeyboardMarkup()
        cancel_kb.add(InlineKeyboardButton("❌ Cancel Order & Refund", callback_data=f"cancel_order_{order_id}"))

        try:
            await query.message.edit_text(active_caption, reply_markup=cancel_kb, parse_mode="HTML")
        except Exception:
            pass  # Ignore if message content is identical to prevent telegram edit flood error

        # Wait for 5 seconds before next poll
        await asyncio.sleep(TIMER_REFRESH_INTERVAL)

    # If time expired without OTP
    await query.message.edit_text(
        "<b>⌛ Session Expired!</b>\n\n"
        "<i>The 30-minute window for this number has expired. No OTP was received.</i>",
        reply_markup=await get_services_keyboard(),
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
    await voltx_api.cancel_number(order_id)
    await query.message.edit_text(
        "<b>❌ Order Cancelled Successfully!</b>\n\n<i>Your session has been terminated.</i>",
        reply_markup=await get_services_keyboard(),
        parse_mode="HTML"
    )

def register_number_flow_handlers(dp: Dispatcher):
    dp.register_message_handler(cmd_get_number, lambda m: m.text == "☎️ Get Number")
    dp.register_callback_query_handler(callback_service_selected, lambda c: c.data.startswith("srv_"))
    dp.register_callback_query_handler(callback_country_selected, lambda c: c.data.startswith("cnt_"))
    dp.register_callback_query_handler(cancel_order_callback, lambda c: c.data.startswith("cancel_order_"))
    dp.register_callback_query_handler(lambda q: q.message.delete() or True, lambda c: c.data == "cancel_flow")
    dp.register_callback_query_handler(cmd_get_number, lambda c: c.data == "restart_number_flow")
    dp.register_callback_query_handler(lambda q: q.message.edit_text("Select Service:", reply_markup=get_services_keyboard()), lambda c: c.data == "back_to_services")
              
