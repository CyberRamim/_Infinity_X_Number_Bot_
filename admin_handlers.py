import logging
from telegram import Update
from telegram.ext import ContextTypes

from config import (
    ADMIN_IDS,
    UNICORN_EMOJI,
    SOUND_BELL,
    DIVIDER_LINE,
    SMALL_DIVIDER
)
from database import (
    get_global_stats,
    get_setting,
    set_setting
)
from keyboards import (
    get_admin_panel_keyboard
)

logger = logging.getLogger("InfinityXBotAdmin")

# ====================================================
# HELPER: CHECK ADMIN PERMISSION
# ====================================================
def is_admin(user_id: int) -> bool:
    """Checks if the user ID is in the admin list."""
    return user_id in ADMIN_IDS

# ====================================================
# /ADMIN COMMAND & DASHBOARD HANDLER
# ====================================================
async def admin_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Opens the main Admin Control Panel dashboard."""
    user_id = update.effective_user.id
    
    if not is_admin(user_id):
        if update.message:
            await update.message.reply_text("❌ আপনার এই কমান্ডটি ব্যবহার করার অনুমতি নেই!")
        return

    stats = get_global_stats()
    maintenance_status = get_setting("maintenance_mode", False)
    maint_badge = "🟢 OFF (Active)" if not maintenance_status else "🔴 ON (Maintenance)"

    admin_text = (
        f"{UNICORN_EMOJI} **INFINITY X ADMIN PANEL** {SOUND_BELL}\n"
        f"{DIVIDER_LINE}\n"
        f"📊 **Global Bot Statistics:**\n"
        f"👥 Total Users: `{stats['total_users']}`\n"
        f"⚡ Total OTP Verified: `{stats['total_otp']}`\n"
        f"⏳ Pending Withdrawals: `{stats['pending_withdraws']}`\n"
        f"💸 Total Payout: `{stats['total_payout']:.2f} TK`\n"
        f"{SMALL_DIVIDER}\n"
        f"⚙️ Maintenance Mode: `{maint_badge}`\n"
        f"{DIVIDER_LINE}\n"
        f"নিচের কন্ট্রোল প্যানেল থেকে প্রয়োজনীয় অপারেশন পরিচালনা করুন:"
    )

    markup = get_admin_panel_keyboard()
    
    if update.message:
        await update.message.reply_text(admin_text, reply_markup=markup, parse_mode="Markdown")
    elif update.callback_query:
        await update.callback_query.message.edit_text(admin_text, reply_markup=markup, parse_mode="Markdown")

# ====================================================
# ADMIN CALLBACK QUERY ROUTER
# ====================================================
async def admin_callback_router(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Routes all admin panel inline button interactions."""
    query = update.callback_query
    user_id = query.from_user.id
    
    if not is_admin(user_id):
        await query.answer("❌ Unauthorized access!", show_alert=True)
        return

    data = query.data
    
    if data == "adm_stats":
        await query.answer("📊 Refreshing Stats...", show_alert=False)
        stats = get_global_stats()
        await query.message.edit_text(
            f"{UNICORN_EMOJI} **LIVE GLOBAL STATS** {SOUND_BELL}\n"
            f"{DIVIDER_LINE}\n"
            f"👥 Total Users: `{stats['total_users']}`\n"
            f"⚡ Total OTPs: `{stats['total_otp']}`\n"
            f"⏳ Pending Withdraws: `{stats['pending_withdraws']}`\n"
            f"💰 Total Payout: `{stats['total_payout']:.2f} TK`\n"
            f"{DIVIDER_LINE}",
            reply_markup=get_admin_panel_keyboard(),
            parse_mode="Markdown"
        )
        
    elif data == "adm_maint":
        current_maint = get_setting("maintenance_mode", False)
        new_maint = not current_maint
        set_setting("maintenance_mode", new_maint)
        
        status_text = "🟢 Disabled (Bot is Live)" if not new_maint else "🔴 Enabled (Maintenance Active)"
        await query.answer(f"Maintenance Mode: {status_text}", show_alert=True)
        
        # Refresh panel
        await admin_command(update, context)
        
    elif data == "adm_broadcast":
        await query.answer()
        await query.message.reply_text(
            f"📢 **BROADCAST SYSTEM** {SOUND_BELL}\n\n"
            f"সবার কাছে মেসেজ পাঠাতে এই ফরম্যাট ব্যবহার করুন:\n"
            f"`/broadcast আপনার বিজ্ঞাপনের লেখা এখানে লিখুন`",
            parse_mode="Markdown"
        )
        
    elif data == "adm_sync":
        await query.answer("⚡ API Stock & Sync Refreshed Successfully!", show_alert=True)

# ====================================================
# BROADCAST EXECUTION HANDLER
# ====================================================
async def broadcast_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Broadcasts text or media messages to all registered users in database."""
    user_id = update.effective_user.id
    if not is_admin(user_id):
        return

    message_text = " ".join(context.args)
    if not message_text:
        await update.message.reply_text("⚠️ দয়া করে মেসেজসহ কমান্ড দিন:\n`/broadcast আপনার ঘোষণা`", parse_mode="Markdown")
        return

    from database import users_col
    all_users = users_col.find({}, {"user_id": 1})
    
    sent_count = 0
    fail_count = 0
    
    status_msg = await update.message.reply_text("🚀 Broadcast starting... Please wait.")

    for user in all_users:
        uid = user.get("user_id")
        try:
            await context.bot.send_message(
                chat_id=uid,
                text=f"{UNICORN_EMOJI} **ANNOUNCEMENT** {SOUND_BELL}\n{DIVIDER_LINE}\n{message_text}\n{DIVIDER_LINE}",
                parse_mode="Markdown"
            )
            sent_count += 1
        except Exception:
            fail_count += 1

    await status_msg.edit_text(
        f"✅ **Broadcast Completed!** {SOUND_BELL}\n\n"
        f"📤 Successful: `{sent_count}`\n"
        f"❌ Failed: `{fail_count}`"
    , parse_mode="Markdown")

# ====================================================
# END OF ADMIN_HANDLERS.PY FILE
# 🦄 Infinity X Number Bot Admin Engine Loaded
# ====================================================
                        
