from aiogram import BaseMiddleware
from aiogram.types import Message, CallbackQuery
from typing import Callable, Dict, Any, Awaitable
import logging

from bot.database import settings_col
from bot.config import OWNER_ID

logger = logging.getLogger(__name__)


class MaintenanceMiddleware(BaseMiddleware):
    async def __call__(
        self,
        handler: Callable[[Message, Dict[str, Any]], Awaitable[Any]],
        event: Message | CallbackQuery,
        data: Dict[str, Any]
    ) -> Any:
        
        if isinstance(event, Message):
            user_id = event.from_user.id
            chat_type = event.chat.type
        elif isinstance(event, CallbackQuery):
            user_id = event.from_user.id
            chat_type = "private"
        else:
            return await handler(event, data)
        
        if chat_type != "private":
            return await handler(event, data)
        
        # ✅ সঠিকভাবে await করা
        settings = await settings_col()
        settings_data = await settings.find_one({"id": "bot_settings"})
        
        if not settings_data:
            settings_data = {}
        
        admins = settings_data.get("admins", [])
        
        if user_id == OWNER_ID or user_id in admins:
            return await handler(event, data)
        
        maintenance = settings_data.get("maintenance", False)
        if not maintenance:
            return await handler(event, data)
        
        msg = settings_data.get("msg_maintenance", 
            "🛠 **Bot is under maintenance!**\n━━━━━━━━━━━━━━━━━━━━━\nPlease try again later."
        )
        
        if isinstance(event, Message):
            await event.answer(msg)
        elif isinstance(event, CallbackQuery):
            await event.message.answer(msg)
            await event.answer()
        
        return None
