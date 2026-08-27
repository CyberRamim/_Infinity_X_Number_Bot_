"""
📢 Force Join Middleware
ফিচার: প্রতিটি রিকোয়েস্টের আগে ফোর্স জয়েন চেক
"""

from aiogram import BaseMiddleware
from aiogram.types import Message, CallbackQuery, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder
from typing import Callable, Dict, Any, Awaitable
import logging

from bot.database import settings_col, users_col
from bot.config import OWNER_ID

logger = logging.getLogger(__name__)

# ============================================
# 🛡️ Force Join Middleware
# ============================================
class ForceJoinMiddleware(BaseMiddleware):
    """
    📢 ফোর্স জয়েন মিডলওয়্যার
    - প্রতিটি মেসেজ/কলব্যাকের আগে চেক করে
    - জয়েন না করলে ব্লক করে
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
        
        # ফোর্স জয়েন চেক
        force_join = settings.get("force_join", False)
        
        if not force_join:
            return await handler(event, data)
        
        channels = settings.get("channels", [])
        
        if not channels:
            return await handler(event, data)
        
        # ইউজার জয়েন করেছে কিনা চেক
        for channel in channels:
            try:
                if isinstance(event, Message):
                    member = await event.bot.get_chat_member(channel['id'], user_id)
                else:
                    member = await event.bot.get_chat_member(channel['id'], user_id)
                
                if member.status in ["left", "kicked"]:
                    # জয়েন না করলে ব্লক
                    return await self.block_user(event, channels)
                    
            except Exception as e:
                logger.warning(f"⚠️ Force join check failed: {e}")
                return await self.block_user(event, channels)
        
        # সব চেক পাস
        return await handler(event, data)
    
    # ============================================
    # 🚫 Block User
    # ============================================
    async def block_user(self, event: Message | CallbackQuery, channels: list):
        """
        🚫 ইউজারকে ব্লক করে ফোর্স জয়েন মেসেজ দেখানো
        """
        
        builder = InlineKeyboardBuilder()
        
        for ch in channels:
            builder.row(
                InlineKeyboardButton(
                    text=f"🔗 Join Channel",
                    url=ch.get('link', '#')
                )
            )
        
        builder.row(
            InlineKeyboardButton(
                text="✅ I've Joined",
                callback_data="verify_join"
            ),
            InlineKeyboardButton(
                text="🔄 Check Again",
                callback_data="check_join"
            )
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
