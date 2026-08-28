import time
from aiogram import types
from aiogram.dispatcher.middlewares import BaseMiddleware
from aiogram.dispatcher.handler import CancelHandler
from database import db

class ThrottlingMiddleware(BaseMiddleware):
    """
    Anti-Spam Rate Limit Middleware to prevent rapid clicking and bot abuse.
    Enforces a strict 2-3 second cooldown per user.
    """
    def __init__(self, limit: float = 2.0):
        self.limit = limit
        self.users_cache = {}
        super().__init__()

    async def on_pre_process_update(self, update: types.Update, data: dict):
        user = update.message.from_user if update.message else (update.callback_query.from_user if update.callback_query else None)
        if not user:
            return

        user_id = user.id
        current_time = time.time()

        # Check maintenance mode
        settings = await db.get_settings()
        if settings.get("maintenance_mode", False):
            # Allow owner/admins to bypass maintenance
            from config import ADMIN_IDS
            if user_id not in ADMIN_IDS:
                msg = update.message or (update.callback_query.message if update.callback_query else None)
                if msg:
                    maintenance_text = (
                        "<b>🛠️ SYSTEM MAINTENANCE MODE 🛠️</b>\n\n"
                        "<i>⚠️ The bot is currently under maintenance for updates.</i>\n"
                        "<i>⏳ Please check back shortly, Boss! Thank you for your patience.</i> 🙏"
                    )
                    if update.callback_query:
                        await update.callback_query.answer("⚠️ Bot is under maintenance!", show_alert=True)
                    else:
                        await msg.reply(maintenance_text, parse_html=True)
                raise CancelHandler()

        # Check ban status
        db_user = await db.get_user(user_id)
        if db_user and db_user.get("is_banned", False):
            raise CancelHandler()

        # Rate limiting logic
        last_time = self.users_cache.get(user_id, 0)
        if current_time - last_time < self.limit:
            warning_text = "<b>⚠️ Easy there!</b> <i>Please slow down and wait a few seconds before clicking again.</i> ⏳"
            if update.callback_query:
                await update.callback_query.answer("⚠️ Slow down! Too many requests.", show_alert=True)
            elif update.message:
                await update.message.reply(warning_text, parse_html=True)
            raise CancelHandler()

        self.users_cache[user_id] = current_time
          
