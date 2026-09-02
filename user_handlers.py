import logging
from telegram import Update
from telegram.ext import ContextTypes
from telegram.error import TelegramError

from config import (
    CHANNEL_ID,
    CHANNEL_LINK,
    OTP_GROUP_LINK,
    MIN_WITHDRAW,
    OTP_RATE,
    COOLDOWN_SECONDS,
    SOUND_BELL,
    UNICORN_EMOJI
)
from database import (
    get_user,
    set_user_joined,
    get_user_stats,
    dedupt_user_balance,
    create_withdraw_request,
    record_otp_transaction
)
from keyboards import (
    get_main_menu_keyboard,
    get_force_join_keyboard,
    get_services_keyboard,
    get_countries_keyboard,
    get_number_action_keyboard,
    get_copy_code_keyboard
)
from formatter import (
    format_user_dashboard,
    format_number_issued_text,
    format_otp_success_text
)
from voltx_api import (
    fetch_live_services,
    fetch_countries_for_service,
    request_number_from_api,
    check_otp_from_api
)

logger = logging.getLogger("InfinityXBotUsers")

# ====================================================
# HELPER: CHECK CHANNEL MEMBERSHIP
# ====================================================
async def check_user_membership(user_id: int, context: ContextTypes.DEFAULT_TYPE) -> bool:
    """Checks if the user has joined the mandatory subscription channel."""
    try:
        member = await context.bot.get_chat_member(chat_id=CHANNEL_ID, user_id=user_id)
        # Statuses that mean the user is in the channel
        if member.status in ["creator", "administrator", "member"]:
            return True
    except TelegramError as e:
        logger.error(f"Error checking membership for {user_id}: {e}")
    return False

# ====================================================
# /START COMMAND & FORCE JOIN HANDLER
# ====================================================
async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handles /start command, verifies force join, and opens the main menu."""
    user = update.effective_user
    user_id = user.id
    username = user.username or ""
    first_name = user.first_name or "User"

    # Register or fetch user from DB
    db_user = get_user(user_id, username, first_name)

    # Check Force Join status
    is_joined = await check_user_membership(user_id, context)
    
    if not is_joined and not db_user.get("joined_channel", False):
        # Send Force Join restriction message
        join_markup = get_force_join_keyboard(CHANNEL_LINK)
        welcome_join_text = (
            f"{UNICORN_EMOJI} **ACCESS DENIED!** {SOUND_BELL}\n"
            f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
            f"👋 Hello **{first_name}**!\n\n"
            f"বট ব্যবহার করতে আপনাকে অবশ্যই আমাদের অফিশিয়াল চ্যানেলে জয়েন করতে হবে।\n\n"
            f"📢 Channel: `𝐈𝐧𝐟𝐢𝐧𝐢𝐭𝐲 ✘ 𝐄𝐚𝐫𝐧𝐢𝐧𝐠`\n\n"
            f"জয়েন করার পর নিচে থাকা **✅ Verify Join** বাটনে ক্লিক করুন।\n"
            f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
        )
        if update.message:
            await update.message.reply_text(welcome_join_text, reply_markup=join_markup, parse_mode="Markdown")
        elif update.callback_query:
            await update.callback_query.message.edit_text(welcome_join_text, reply_markup=join_markup, parse_mode="Markdown")
        return

    # If joined, update status in DB and show Main Menu with Bottom Keyboard
    set_user_joined(user_id, True)
    stats = get_user_stats(user_id)
    
    dashboard_text = format_user_dashboard(
        user_name=first_name,
        user_id=user_id,
        balance=stats["balance"],
        total_otp=stats["total_otp"]
    )
    
    reply_markup = get_main_menu_keyboard()
    
    if update.message:
        await update.message.reply_text(dashboard_text, reply_markup=reply_markup, parse_mode="Markdown")
    elif update.callback_query:
        await update.callback_query.message.delete()
        await context.bot.send_message(
            chat_id=user_id,
            text=dashboard_text,
            reply_markup=reply_markup,
            parse_mode="Markdown"
        )


async def verify_join_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handles callback when user clicks 'Verify Join' button."""
    query = update.callback_query
    user_id = query.from_user.id
    first_name = query.from_user.first_name

    is_joined = await check_user_membership(user_id, context)
    if is_joined:
        set_user_joined(user_id, True)
        await query.answer("✅ Verification Successful!", show_alert=False)
        await query.message.delete()
        
        # Open Main Menu
        stats = get_user_stats(user_id)
        dashboard_text = format_user_dashboard(
            user_name=first_name,
            user_id=user_id,
            balance=stats["balance"],
            total_otp=stats["total_otp"]
        )
        await context.bot.send_message(
            chat_id=user_id,
            text=dashboard_text,
            reply_markup=get_main_menu_keyboard(),
            parse_mode="Markdown"
        )
    else:
        await query.answer("❌ আপনি এখনো চ্যানেলে জয়েন করেননি! আগে জয়েন করুন।", show_alert=True)

# ====================================================
# GET NUMBER FLOW HANDLERS
# ====================================================
async def handle_get_number_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Displays active services list when user clicks 'Get Number'."""
    user_id = update.effective_user.id
    
    # Verify membership before allowing service selection
    if not await check_user_membership(user_id, context):
        await update.message.reply_text("⚠️ Please join our channel first! Send /start to verify.")
        return

    services = fetch_live_services()
    markup = get_services_keyboard(services)
    
    text = (
        f"{UNICORN_EMOJI} **SELECT SERVICE** {SOUND_BELL}\n"
        f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
        f"নিচের তালিকা থেকে আপনার কাঙ্ক্ষিত সার্ভিসটি সিলেক্ট করুন:\n"
        f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    )
    
    if update.message:
        await update.message.reply_text(text, reply_markup=markup, parse_mode="Markdown")
    elif update.callback_query:
        await update.callback_query.message.edit_text(text, reply_markup=markup, parse_mode="Markdown")


async def handle_service_selection(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handles service selection and displays available countries."""
    query = update.callback_query
    await query.answer()
    
    data_parts = query.data.split("_")
    service_name = data_parts[1]
    
    # Save selected service in context user_data
    context.user_data["selected_service"] = service_name
    
    countries = fetch_countries_for_service(service_name)
    markup = get_countries_keyboard(countries, service_name)
    
    text = (
        f"{UNICORN_EMOJI} **SELECT COUNTRY** {SOUND_BELL}\n"
        f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
        f"Service: `⚡ {service_name.upper()}`\n\n"
        f"একটি দেশ নির্বাচন করুন (🔥 ট্যাগযুক্ত দেশগুলোতে স্টক বেশি):\n"
        f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    )
    await query.message.edit_text(text, reply_markup=markup, parse_mode="Markdown")


async def handle_country_selection(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Requests number from VoltxSMS API for the chosen service and country."""
    query = update.callback_query
    await query.answer("⏳ Requesting active number...", show_alert=False)
    
    data_parts = query.data.split("_")
    service_name = data_parts[1]
    country_code = data_parts[2]
    
    # Call VoltxSMS API
    res = request_number_from_api(service_name, country_code)
    
    if not res.get("success"):
        await query.message.edit_text(
            f"❌ **Error:** {res.get('message')}\n\nদয়া করে অন্য কান্ট্রি বা সার্ভিস ট্রাই করুন।",
            reply_markup=get_services_keyboard(fetch_live_services()),
            parse_mode="Markdown"
        )
        return
        
    phone_number = res.get("number")
    order_id = res.get("order_id")
    
    issued_text = format_number_issued_text(
        service_name=service_name,
        country_name=country_code,
        country_code=country_code,
        raw_number=phone_number
    )
    
    action_markup = get_number_action_keyboard(OTP_GROUP_LINK)
    await query.message.edit_text(issued_text, reply_markup=action_markup, parse_mode="Markdown")
    
    # Background OTP Checking Loop for this session
    # (Simulated live polling worker thread/loop per request)
    context.application.create_task(
        poll_order_otp(context, query.message.chat_id, query.message.message_id, order_id, service_name, country_code, phone_number)
    )


async def poll_order_otp(context: ContextTypes.DEFAULT_TYPE, chat_id: int, message_id: int, order_id: str, service_name: str, country_code: str, phone_number: str):
    """Background task to poll OTP for a specific active order."""
    import asyncio
    max_attempts = 40  # Poll for 2 minutes (40 * 3s)
    
    for _ in range(max_attempts):
        await asyncio.sleep(3)
        otp_res = check_otp_from_api(order_id)
        if otp_res.get("received"):
            otp_code = otp_res.get("otp")
            
            # Record transaction and add earnings
            user_id = chat_id
            add_otp_earning(user_id, OTP_RATE)
            record_otp_transaction(user_id, country_code, country_code, service_name, phone_number, otp_code)
            
            success_text = format_otp_success_text(
                service_name=service_name,
                country_name=country_code,
                country_code=country_code,
                raw_number=phone_number,
                otp_code=otp_code,
                earned_amount=OTP_RATE
            )
            
            try:
                await context.bot.edit_message_text(
                    chat_id=chat_id,
                    message_id=message_id,
                    text=success_text,
                    reply_markup=get_copy_code_keyboard(otp_code),
                    parse_mode="Markdown"
                )
            except Exception:
                pass
            return

# ====================================================
# STATUS, ACCOUNT & WITHDRAW HANDLERS
# ====================================================
async def handle_status_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Displays user stats and account details."""
    user = update.effective_user
    stats = get_user_stats(user.id)
    
    text = (
        f"{UNICORN_EMOJI} **ACCOUNT STATUS & STATS** {SOUND_BELL}\n"
        f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
        f"👤 Name: `{user.first_name}`\n"
        f"🆔 User ID: `{user.id}`\n"
        f"💰 Current Balance: `{stats['balance']:.2f} TK`\n"
        f"📈 Total Earned: `{stats['total_earned']:.2f} TK`\n"
        f"📊 Total OTP Verified: `{stats['total_otp']}`\n"
        f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    )
    if update.message:
        await update.message.reply_text(text, parse_mode="Markdown")


async def handle_withdraw_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Initiates withdrawal request process."""
    user_id = update.effective_user.id
    stats = get_user_stats(user_id)
    
    if stats["balance"] < MIN_WITHDRAW:
        text = (
            f"❌ **Withdrawal Failed!**\n\n"
            f"আপনার বর্তমান ব্যালেন্স: `🌿 {stats['balance']:.2f} TK`\n"
            f"সর্বনিম্ন উইথড্র পরিমাণ: `💰 {MIN_WITHDRAW} TK`\n\n"
            f"আরও ওটিপি রিসিভ করে ব্যালেন্স পূরণ করুন!"
        )
        if update.message:
            await update.message.reply_text(text, parse_mode="Markdown")
        return

    text = (
        f"{UNICORN_EMOJI} **WITHDRAWAL SYSTEM** {SOUND_BELL}\n"
        f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
        f"💰 Available Balance: `{stats['balance']:.2f} TK`\n"
        f"min Withdraw: `{MIN_WITHDRAW} TK`\n\n"
        f"উইথড্র করতে পেমেন্ট মেথড লিখে পাঠান এই ফরম্যাটে:\n"
        f"`/withdraw bKash 017xxxxxxxx`\n"
        f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    )
    if update.message:
        await update.message.reply_text(text, parse_mode="Markdown")


async def withdraw_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Processes the /withdraw command format."""
    user_id = update.effective_user.id
    args = context.args
    
    if len(args) < 2:
        await update.message.reply_text("⚠️ সঠিক ফরম্যাটে দিন:\n`/withdraw bKash 017xxxxxxxx`", parse_mode="Markdown")
        return
        
    method = args[0].upper()
    account_no = args[1]
    
    stats = get_user_stats(user_id)
    amount = stats["balance"]
    
    if amount < MIN_WITHDRAW:
        await update.message.reply_text(f"❌ সর্বনিম্ন {MIN_WITHDRAW} TK না হলে উইথড্র করতে পারবেন না।")
        return
        
    # Deduct balance and create request
    if dedupt_user_balance(user_id, amount):
        req_id = create_withdraw_request(user_id, amount, method, account_no)
        await update.message.reply_text(
            f"✅ **Withdrawal Request Submitted!** {SOUND_BELL}\n\n"
            f"💳 Method: `{method}`\n"
            f"📌 Account: `{account_no}`\n"
            f"💰 Amount: `{amount:.2f} TK`\n"
            f"🆔 Request ID: `{req_id}`\n\n"
            f"অ্যাডমিন খুব শীঘ্রই পেমেন্ট ম্যানুয়ালি কমপ্লিট করে দেবেন।"
        , parse_mode="Markdown")
    else:
        await update.message.reply_text("❌ ব্যালেন্স পর্যাপ্ত নেই বা কোনো সমস্যা হয়েছে।")

# ====================================================
# END OF USER_HANDLERS.PY FILE
# 🦄 Infinity X Number Bot User Handlers Loaded
# ====================================================
