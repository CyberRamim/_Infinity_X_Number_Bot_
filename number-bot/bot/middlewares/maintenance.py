"""
🛠 Maintenance Middleware
ফিচার: মেইনটেন্যান্স মোড চেক
"""

from aiogram import BaseMiddleware
from aiogram.types import Message, CallbackQuery
from typing import Callable, Dict, Any, Awaitable
import logging

from bot.database import settings_col
from bot.config import OWNER_ID

logger = logging.getLogger(__name__)

# ============================================
# 🛡️ Maintenance Middleware
# ============================================
class MaintenanceMiddleware(BaseMiddleware):
    """
    🛠 মেইনটেন্যান্স মিডলওয়্যার
    - মেইনটেন্যান্স মোড চেক করে
    - চালু থাকলে ইউজারদের ব্লক করে
    """
    
    async def __call__(
        self,
        handler: Callable[[Message, Dict[str, Any]], Awaitable[Any]],
        event: Message | CallbackQuery,
        data: Dict[str, Any]
    ) -> Any:
        """
        📌 মিডলওয়্যার হ্যান্ডলার
        """
        
        # ইউজার আইডি বের করা
        if isinstance(event, Message):
            user_id = event.from_user.id
            chat_type = event.chat.type
        elif isinstance(event, CallbackQuery):
            user_id = event.from_user.id
            chat_type = "private"
        else:
            return await handler(event, data)
        
        # শুধু প্রাইভেট চ্যাটে চেক করবো
        if chat_type != "private":
            return await handler(event, data)
        
        # ওনার/অ্যাডমিন চেক (তাদের জন্য বাইপাস)
        settings = await settings_col().find_one({"id": "bot_settings"})
        admins = settings.get("admins", [])
        
        if user_id == OWNER_ID or user_id in admins:
            return await handler(event, data)
        
        # মেইনটেন্যান্স চেক
        maintenance = settings.get("maintenance", False)
        
        if not maintenance:
            return await handler(event, data)
        
        # মেইনটেন্যান্স মেসেজ
        msg = settings.get("msg_maintenance", 
            f"🛠 **Bot is under maintenance!**\n"
            f"━━━━━━━━━━━━━━━━━━━━━\n"
            f"Please try again later.\n"
            f"━━━━━━━━━━━━━━━━━━━━━"
        )
        
        if isinstance(event, Message):
            await event.answer(msg)
        elif isinstance(event, CallbackQuery):
            await event.message.answer(msg)
            await event.answer()
        
        return None
