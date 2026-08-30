import time
import logging
from typing import Dict, Any, Optional
from aiogram import types
from aiogram.dispatcher.middlewares import BaseMiddleware
from aiogram.dispatcher.handler import CancelHandler

from database import db
from config import ADMIN_IDS, SYSTEM_TOGGLES
from keyboards import kb

logger = logging.getLogger("MiddlewareEngine")

class ThrottlingMiddleware(BaseMiddleware):
    """
    =============================================================================
    🚀 MASTER ULTRA-PREMIUM SECURITY, RATE-LIMIT & FORCE-JOIN MIDDLEWARE
    Handles Maintenance Locks, Anti-Spam Cooldowns, User Banning, Emoji Captchas,
    and Mandatory Telegram Channel Subscription Checks dynamically.
    Fully optimized for high-performance session tracking without memory leaks.
    =============================================================================
    """

    def __init__(self, limit: float = 2.0):
        self.limit = limit
        self.users_cache: Dict[int, float] = {}
        super().__init__()

    async def on_pre_process_update(self, update: types.Update, data: dict) -> None:
        """
        Intercepts all incoming Telegram Updates before reaching feature handlers.
        """
        # Extract active user from Message or CallbackQuery
        user = update.message.from_user if update.message else (update.callback_query.from_user if update.callback_query else None)
        if not user:
            return

        user_id = user.id
        current_time = time.time()

        # Extract message object safely for responses
        msg = update.message or (update.callback_query.message if update.callback_query else None)

        # ----------------------------------------------------------------------
        # 1. MAINTENANCE MODE CHECK 🛠️
        # ----------------------------------------------------------------------
        is_maintenance = str(db.get_setting("maintenance_mode", "false")).lower() == "true"
        
        if is_maintenance and user_id not in ADMIN_IDS:
            maintenance_text = (
                "<b>🛠️ SYSTEM MAINTENANCE MODE 🛠️</b>\n\n"
                "<i>⚠️ The bot is currently undergoing scheduled maintenance & server upgrades.</i>\n"
                "<i>⏳ Please try again shortly. Thank you for your patience, Boss!</i> 🙏"
            )
            
            if update.callback_query:
                try:
                    await update.callback_query.answer("⚠️ Bot is under system maintenance!", show_alert=True)
                except Exception:
                    pass
            elif msg:
                try:
                    await msg.reply(maintenance_text, parse_mode="HTML")
                except Exception:
                    pass
                    
            raise CancelHandler()

        # ----------------------------------------------------------------------
        # 2. BAN STATUS CHECK 🚫
        # ----------------------------------------------------------------------
        db_user = db.get_user(user_id)
        if db_user and db_user.get("is_banned", 0) == 1:
            if update.callback_query:
                try:
                    await update.callback_query.answer("🚫 Your account has been suspended by Admin.", show_alert=True)
                except Exception:
                    pass
            elif msg:
                try:
                    await msg.reply("<b>🚫 ACCESS DENIED!</b>\n\n<i>Your account is currently banned from using this bot. Contact support for help.</i>", parse_mode="HTML")
                except Exception:
                    pass
            raise CancelHandler()

        # Exclude Admins from Captcha, Force Join & Rate Limits
        if user_id in ADMIN_IDS:
            return

        # ----------------------------------------------------------------------
        # 3. EMOJI CAPTCHA VERIFICATION FILTER 🧩
        # ----------------------------------------------------------------------
        captcha_enabled = SYSTEM_TOGGLES.get("captcha_system", True)
        if captcha_enabled and db_user:
            is_verified = db_user.get("is_verified", 0) == 1
            if not is_verified:
                # Bypass check if user is clicking the captcha callback button itself
                if update.callback_query and update.callback_query.data.startswith("captcha_verify_"):
                    return
                
                captcha_text = (
                    "<b>🧩 HUMAN VERIFICATION REQUIRED 🛡️</b>\n\n"
                    "<i>Welcome! Please solve the quick security check below to access the bot features:</i>\n\n"
                    "👉 <b>Click the 'Verify Human 🤖' button below to continue!</b>"
                )
                
                captcha_keyboard = types.InlineKeyboardMarkup().add(
                    types.InlineKeyboardButton("🤖 Verify Human ✨", callback_data="captcha_verify_start")
                )

                if update.callback_query:
                    try:
                        await update.callback_query.answer("🧩 Please complete the security captcha first!", show_alert=True)
                    except Exception:
                        pass
                elif msg:
                    try:
                        await msg.reply(captcha_text, reply_markup=captcha_keyboard, parse_mode="HTML")
                    except Exception:
                        pass
                raise CancelHandler()

        # ----------------------------------------------------------------------
        # 4. MANDATORY FORCE-JOIN CHANNEL CHECK 📢
        # ----------------------------------------------------------------------
        force_join_enabled = SYSTEM_TOGGLES.get("force_join", True)
        if force_join_enabled:
            # Bypass force join check if clicking join verification callback
            if update.callback_query and update.callback_query.data == "check_force_join":
                return

            required_channels = db.get_required_channels()
            if required_channels and isinstance(required_channels, list):
                bot = update.bot
                unjoined_channels = []

                for channel in required_channels:
                    channel_id = channel.get("channel_id")
                    if not channel_id:
                        continue
                    try:
                        member = await bot.get_chat_member(chat_id=channel_id, user_id=user_id)
                        if member.status in ["left", "kicked"]:
                            unjoined_channels.append(channel)
                    except Exception as e:
                        logger.warning(f"⚠️ Could not check channel membership for {channel_id}: {e}")

                if unjoined_channels:
                    force_text = (
                        "<b>📢 MANDATORY CHANNEL JOIN REQUIRED ⚡</b>\n\n"
                        "<i>To use our bot and access fast OTP services, you must subscribe to our official updates channels first!</i> 👇"
                    )
                    
                    keyboard = kb.force_join_keyboard(unjoined_channels)

                    if update.callback_query:
                        try:
                            await update.callback_query.answer("📢 Please join all required channels first!", show_alert=True)
                        except Exception:
                            pass
                    elif msg:
                        try:
                            await msg.reply(force_text, reply_markup=keyboard, parse_mode="HTML")
                        except Exception:
                            pass
                    raise CancelHandler()

        # ----------------------------------------------------------------------
        # 5. RATE LIMITING & ANTI-SPAM CONTROL ⏳
        # ----------------------------------------------------------------------
        last_time = self.users_cache.get(user_id, 0.0)
        
        # Periodic cache cleanup to optimize RAM usage
        if len(self.users_cache) > 10000:
            self.users_cache = {k: v for k, v in self.users_cache.items() if current_time - v < 60}

        if current_time - last_time < self.limit:
            warning_text = (
                "<b>⚠️ Easy there, Boss!</b>\n\n"
                "<i>Please slow down and wait 2 seconds before clicking again to prevent spam.</i> ⏳"
            )
            
            if update.callback_query:
                try:
                    await update.callback_query.answer("⚠️ Slow down! Please wait a few seconds.", show_alert=True)
                except Exception:
                    pass
            elif update.message:
                try:
                    await update.message.reply(warning_text, parse_mode="HTML")
                except Exception:
                    pass
                    
            raise CancelHandler()

        # Record successful click timestamp
        self.users_cache[user_id] = current_time
    
