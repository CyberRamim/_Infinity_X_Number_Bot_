"""
📢 Force Join Middleware - Complete Version
ফিচার: প্রতিটি রিকোয়েস্টের আগে ফোর্স জয়েন চেক
"""

from aiogram import BaseMiddleware
from aiogram.types import Message, CallbackQuery, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder
from typing import Callable, Dict, Any, Awaitable
import logging
import asyncio

from bot.database import settings_col, users_col, logs_col
from bot.config import OWNER_ID
from datetime import datetime

# ============================================
# 📊 Logger Setup
# ============================================
logger = logging.getLogger(__name__)

# ============================================
# 🛡️ Force Join Middleware Class
# ============================================
class ForceJoinMiddleware(BaseMiddleware):
    """
    📢 ফোর্স জয়েন মিডলওয়্যার
    - প্রতিটি মেসেজ/কলব্যাকের আগে চেক করে
    - জয়েন না করলে ব্লক করে
    - অ্যাডমিন/ওনারদের জন্য বাইপাস
    """
    
    def __init__(self):
        self.cache = {}  # ইউজার ক্যাশ (পারফরম্যান্সের জন্য)
        self.cache_ttl = 60  # ৬০ সেকেন্ড ক্যাশ
        
    async def __call__(
        self,
        handler: Callable[[Message, Dict[str, Any]], Awaitable[Any]],
        event: Message | CallbackQuery,
        data: Dict[str, Any]
    ) -> Any:
        """
        📌 মেইন মিডলওয়্যার হ্যান্ডলার
        """
        
        # ============================================
        # 🔍 ইউজার আইডি ও টাইপ বের করা
        # ============================================
        if isinstance(event, Message):
            user_id = event.from_user.id
            chat_type = event.chat.type
            first_name = event.from_user.first_name
            username = event.from_user.username
        elif isinstance(event, CallbackQuery):
            user_id = event.from_user.id
            chat_type = "private"
            first_name = event.from_user.first_name
            username = event.from_user.username
        else:
            return await handler(event, data)
        
        # ============================================
        # 🏠 শুধু প্রাইভেট চ্যাটে চেক
        # ============================================
        if chat_type != "private":
            return await handler(event, data)
        
        # ============================================
        # 🔑 সেটিংস লোড
        # ============================================
        settings = await settings_col().find_one({"id": "bot_settings"})
        if not settings:
            settings = {}
        
        # ============================================
        # 👑 অ্যাডমিন/ওনার চেক (বাইপাস)
        # ============================================
        admins = settings.get("admins", [])
        if user_id == OWNER_ID or user_id in admins:
            return await handler(event, data)
        
        # ============================================
        # 🔘 ফোর্স জয়েন চালু আছে?
        # ============================================
        force_join = settings.get("force_join", False)
        if not force_join:
            return await handler(event, data)
        
        # ============================================
        # 📢 চ্যানেল লিস্ট
        # ============================================
        channels = settings.get("channels", [])
        if not channels:
            return await handler(event, data)
        
        # ============================================
        # 🗄️ ক্যাশ চেক (পারফরম্যান্স)
        # ============================================
        cache_key = f"fj_{user_id}"
        if cache_key in self.cache:
            cached_data, cache_time = self.cache[cache_key]
            if (datetime.utcnow() - cache_time).total_seconds() < self.cache_ttl:
                if cached_data:  # True মানে জয়েন করেছে
                    return await handler(event, data)
        
        # ============================================
        # 🔍 ইউজার জয়েন চেক
        # ============================================
        not_joined = []
        
        for channel in channels:
            try:
                channel_id = channel.get('id')
                channel_link = channel.get('link', '#')
                channel_name = channel.get('name', 'Channel')
                
                if not channel_id:
                    continue
                
                # মেম্বারশিপ চেক
                if isinstance(event, Message):
                    member = await event.bot.get_chat_member(channel_id, user_id)
                else:
                    member = await event.bot.get_chat_member(channel_id, user_id)
                
                if member.status in ["left", "kicked"]:
                    not_joined.append({
                        "id": channel_id,
                        "link": channel_link,
                        "name": channel_name
                    })
                    
            except Exception as e:
                logger.warning(f"⚠️ Force join check failed for {channel_id}: {e}")
                not_joined.append({
                    "id": channel.get('id'),
                    "link": channel.get('link', '#'),
                    "name": channel.get('name', 'Channel')
                })
        
        # ============================================
        # 🚫 জয়েন না করলে ব্লক
        # ============================================
        if not_joined:
            # ক্যাশে সেভ (জয়েন করেনি)
            self.cache[cache_key] = (False, datetime.utcnow())
            return await self.block_user(event, not_joined)
        
        # ============================================
        # ✅ সব চেক পাস
        # ============================================
        # ক্যাশে সেভ (জয়েন করেছে)
        self.cache[cache_key] = (True, datetime.utcnow())
        return await handler(event, data)
    
    # ============================================
    # 🚫 Block User Function
    # ============================================
    async def block_user(self, event: Message | CallbackQuery, channels: list):
        """
        🚫 ইউজারকে ব্লক করে ফোর্স জয়েন মেসেজ দেখানো
        """
        
        # ============================================
        # 📋 বাটন তৈরি
        # ============================================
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
            InlineKeyboardButton(
                text="✅ I've Joined",
                callback_data="verify_join"
            ),
            InlineKeyboardButton(
                text="🔄 Check Again",
                callback_data="check_join"
            )
        )
        
        # ============================================
        # 📩 মেসেজ তৈরি
        # ============================================
        text = (
            f"📢 **Force Join Required!**\n"
            f"━━━━━━━━━━━━━━━━━━━━━\n"
            f"❌ You haven't joined our required channel(s)!\n"
            f"━━━━━━━━━━━━━━━━━━━━━\n"
            f"👇 Please join first:\n"
        )
        
        for ch in channels:
            name = ch.get('name', 'Channel')
            text += f"🔹 {name}\n"
        
        text += (
            f"━━━━━━━━━━━━━━━━━━━━━\n"
            f"💡 After joining, click **I've Joined**."
        )
        
        # ============================================
        # 📨 মেসেজ পাঠানো
        # ============================================
        try:
            if isinstance(event, Message):
                await event.answer(text, reply_markup=builder.as_markup())
            elif isinstance(event, CallbackQuery):
                await event.message.answer(text, reply_markup=builder.as_markup())
                await event.answer()
        except Exception as e:
            logger.error(f"❌ Failed to send force join message: {e}")
        
        return None

# ============================================
# 🧹 ক্যাশ ক্লিয়ার ফাংশন (ঐচ্ছিক)
# ============================================
async def clear_cache():
    """ক্যাশ ক্লিয়ার (প্রতি ঘন্টায় কল করা যায়)"""
    # এটি main.py থেকে কল করতে পারেন
    pass
