"""
📢 Force Join Middleware - Fixed Version
"""

from aiogram import BaseMiddleware
from aiogram.types import Message, CallbackQuery, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder
from typing import Callable, Dict, Any, Awaitable
import logging

from bot.database import settings_col
from bot.config import OWNER_ID

logger = logging.getLogger(__name__)


class ForceJoinMiddleware(BaseMiddleware):
    async def __call__(
        self,
        handler: Callable[[Message, Dict[str, Any]], Awaitable[Any]],
        event: Message | CallbackQuery,
        data: Dict[str, Any]
    ) -> Any:
        
        # ইউজার আইডি
        if isinstance(event, Message):
            user_id = event.from_user.id
            chat_type = event.chat.type
        elif isinstance(event, CallbackQuery):
            user_id = event.from_user.id
            chat_type = "private"
        else:
            return await handler(event, data)
        
        # শুধু প্রাইভেট
        if chat_type != "private":
            return await handler(event, data)
        
        # ✅ সঠিকভাবে await করা
        settings = await settings_col()
        settings_data = await settings.find_one({"id": "bot_settings"})
        
        if not settings_data:
            settings_data = {}
        
        admins = settings_data.get("admins", [])
        
        # ওনার/অ্যাডমিন বাইপাস
        if user_id == OWNER_ID or user_id in admins:
            return await handler(event, data)
        
        force_join = settings_data.get("force_join", False)
        if not force_join:
            return await handler(event, data)
        
        channels = settings_data.get("channels", [])
        if not channels:
            return await handler(event, data)
        
        # চ্যানেল চেক
        for channel in channels:
            try:
                if isinstance(event, Message):
                    member = await event.bot.get_chat_member(channel['id'], user_id)
                else:
                    member = await event.bot.get_chat_member(channel['id'], user_id)
                
                if member.status in ["left", "kicked"]:
                    return await self.block_user(event, channels)
                    
            except Exception as e:
                logger.warning(f"⚠️ Force join check failed: {e}")
                return await self.block_user(event, channels)
        
        return await handler(event, data)
    
    async def block_user(self, event: Message | CallbackQuery, channels: list):
        builder = InlineKeyboardBuilder()
        
        for ch in channels:
            link = ch.get('link', '#')
            name = ch.get('name', 'Channel')
            builder.row(
                InlineKeyboardButton(
                    text=f"🔗 Join {name}",
                    url=link
                )
            )
        
        builder.row(
            InlineKeyboardButton(text="✅ I've Joined", callback_data="verify_join"),
            InlineKeyboardButton(text="🔄 Check Again", callback_data="check_join")
        )
        
        text = (
            f"📢 **Force Join Required!**\n"
            f"━━━━━━━━━━━━━━━━━━━━━\n"
            f"❌ You haven't joined our required channel(s)!\n"
            f"👇 Please join first:\n"
            f"━━━━━━━━━━━━━━━━━━━━━\n"
            f"💡 After joining, click **I've Joined**."
        )
        
        if isinstance(event, Message):
            await event.answer(text, reply_markup=builder.as_markup())
        elif isinstance(event, CallbackQuery):
            await event.message.answer(text, reply_markup=builder.as_markup())
            await event.answer()
        
        return None
