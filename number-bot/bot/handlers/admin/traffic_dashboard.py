"""
📊 Admin Traffic Dashboard
ফিচার: সম্পূর্ণ ট্রাফিক পরিসংখ্যান
"""

from aiogram import Router, F, types
from aiogram.types import CallbackQuery, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder
from datetime import datetime, timedelta
import logging

from bot.database import traffic_col, users_col
from bot.handlers.admin.admin import is_admin

logger = logging.getLogger(__name__)

# ============================================
# 🚀 রাউটার
# ============================================
router = Router()

# ============================================
# 📊 Traffic Dashboard
# ============================================
@router.callback_query(F.data == "admin_traffic")
async def admin_traffic(call: CallbackQuery):
    """
    📊 অ্যাডমিন ট্রাফিক ড্যাশবোর্ড
    """
    if not await is_admin(call.from_user.id):
        await call.answer("🚫 Unauthorized!")
        return
    
    now = datetime.utcnow()
    today = now.replace(hour=0, minute=0, second=0, microsecond=0)
    
    # টাইম থ্রেশহোল্ড
    time_10m = now - timedelta(minutes=10)
    time_30m = now - timedelta(minutes=30)
    time_1h = now - timedelta(hours=1)
    
    # কাউন্ট
    count_10m = await traffic_col().count_documents({"timestamp": {"$gte": time_10m}})
    count_30m = await traffic_col().count_documents({"timestamp": {"$gte": time_30m}})
    count_1h = await traffic_col().count_documents({"timestamp": {"$gte": time_1h}})
    count_today = await traffic_col().count_documents({"timestamp": {"$gte": today}})
    
    # ইউনিক ইউজার
    unique_users = len(await traffic_col().distinct("user_id", {"timestamp": {"$gte": today}}))
    
    # ট্রাফিক লেভেল
    if count_10m > 100:
        level = "🔥 HIGH"
        emoji = "⚠️"
    elif count_10m > 50:
        level = "🟡 MEDIUM"
        emoji = "⚡"
    else:
        level = "🟢 LOW"
        emoji = "✅"
    
    # সার্ভিস ওয়াইজ
    service_stats = await traffic_col().aggregate([
        {"$match": {"timestamp": {"$gte": today}}},
        {"$group": {"_id": "$service", "count": {"$sum": 1}}},
        {"$sort": {"count": -1}},
        {"$limit": 5}
    ]).to_list(None)
    
    # কান্ট্রি ওয়াইজ
    country_stats = await traffic_col().aggregate([
        {"$match": {"timestamp": {"$gte": today}}},
        {"$group": {"_id": "$country", "count": {"$sum": 1}}},
        {"$sort": {"count": -1}},
        {"$limit": 5}
    ]).to_list(None)
    
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(
            text="🔄 Refresh",
            callback_data="admin_traffic"
        )
    )
    builder.row(
        InlineKeyboardButton(
            text="⬅️ Back",
            callback_data="admin_panel"
        )
    )
    
    text = f"📊 **Admin Traffic Dashboard**\n━━━━━━━━━━━━━━━━━━━━━\n"
    text += f"🚀 Traffic Level: `{level}` {emoji}\n"
    text += f"👥 Unique Users (Today): `{unique_users}`\n━━━━━━━━━━━━━━━━━━━━━\n"
    text += f"⏱ Last 10 Minutes: `{count_10m}` req\n"
    text += f"⏱ Last 30 Minutes: `{count_30m}` req\n"
    text += f"⏱ Last 1 Hour: `{count_1h}` req\n"
    text += f"📅 Today: `{count_today}` req\n━━━━━━━━━━━━━━━━━━━━━\n"
    
    if service_stats:
        text += "📱 Top Services:\n"
        for s in service_stats:
            text += f"   └─ {s['_id']}: {s['count']}\n"
    
    if country_stats:
        text += "🌍 Top Countries:\n"
        for c in country_stats:
            text += f"   └─ {c['_id']}: {c['count']}\n"
    
    text += f"━━━━━━━━━━━━━━━━━━━━━\n🕒 Updated: {now.strftime('%I:%M %p')}"
    
    await call.message.edit_text(text, reply_markup=builder.as_markup())
