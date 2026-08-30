import time
import logging
from aiogram import types
from aiogram.dispatcher.middlewares import BaseMiddleware
from aiogram.dispatcher.handler import CancelHandler
from database import db
from config import ADMIN_IDS

logger = logging.getLogger("MiddlewareEngine")

class ThrottlingMiddleware(BaseMiddleware):
    """
    Advanced Anti-Spam Rate Limit & Maintenance Control Middleware.
    Enforces rate-limiting cooldown and manages maintenance mode dynamically.
    """
    def __init__(self, limit: float = 2.0):
        self.limit = limit
        self.users_cache = {}
        super().__init__()

    async def on_pre_process_update(self, update: types.Update, data: dict):
        # Extract active user from Message or CallbackQuery
        user = update.message.from_user if update.message else (update.callback_query.from_user if update.callback_query else None)
        if not user:
            return

        user_id = user.id
        current_time = time.time()

        # ----------------------------------------------------------------------
        # 1. MAINTENANCE MODE CHECK
        # ----------------------------------------------------------------------
        is_maintenance = db.get_setting("maintenance_mode", "false").lower() == "true"
        
        if is_maintenance and user_id not in ADMIN_IDS:
            msg = update.message or (update.callback_query.message if update.callback_query else None)
            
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
        # 2. BAN STATUS CHECK
        # ----------------------------------------------------------------------
        db_user = db.get_user(user_id)
        if db_user and db_user.get("is_banned", 0) == 1:
            if update.callback_query:
                try:
                    await update.callback_query.answer("🚫 Your account has been suspended by Admin.", show_alert=True)
                except Exception:
                    pass
            raise CancelHandler()

        # ----------------------------------------------------------------------
        # 3. RATE LIMITING & ANTI-SPAM CONTROL
        # ----------------------------------------------------------------------
        # Admins are exempt from rate limiting
        if user_id in ADMIN_IDS:
            return

        last_time = self.users_cache.get(user_id, 0)
        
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
        
