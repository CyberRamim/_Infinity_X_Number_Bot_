"""
🔗 Complete System Integration
ফিচার: সব হ্যান্ডলার রেজিস্টার, মেইন মেনু আপডেট
"""

from aiogram import Router, F, types
from aiogram.types import Message, CallbackQuery, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder
import logging

from bot.handlers.admin.admin import admin_panel
from bot.handlers.admin.dashboard import admin_dashboard
from bot.handlers.admin.users import admin_users
from bot.handlers.admin.services import admin_services
from bot.handlers.admin.countries import admin_countries
from bot.handlers.admin.broadcast import broadcast_menu
from bot.handlers.admin.force_join import force_join_menu
from bot.handlers.admin.admins import admin_management
from bot.handlers.admin.system import system_control
from bot.handlers.admin.messages import message_management
from bot.handlers.admin.maintenance import maintenance_menu
from bot.handlers.admin.providers import provider_management
from bot.handlers.admin.traffic_dashboard import admin_traffic
from bot.handlers.admin.withdrawals import admin_withdrawals
from bot.handlers.admin.backup import admin_backup
from bot.handlers.admin.logs import admin_logs
from bot.handlers.admin.inventory import admin_inventory
from bot.handlers.admin.voltx_ranges import admin_voltx_ranges

logger = logging.getLogger(__name__)

# ============================================
# 🚀 রাউটার
# ============================================
router = Router()

# ============================================
# 📌 সব হ্যান্ডলার রেজিস্টার
# ============================================
def register_all_handlers(dp):
    """
    📌 সব হ্যান্ডলার রেজিস্টার
    """
    # Admin handlers
    dp.include_router(admin_panel.router)
    dp.include_router(admin_dashboard.router)
    dp.include_router(admin_users.router)
    dp.include_router(admin_services.router)
    dp.include_router(admin_countries.router)
    dp.include_router(broadcast_menu.router)
    dp.include_router(force_join_menu.router)
    dp.include_router(admin_management.router)
    dp.include_router(system_control.router)
    dp.include_router(message_management.router)
    dp.include_router(maintenance_menu.router)
    dp.include_router(provider_management.router)
    dp.include_router(admin_traffic.router)
    dp.include_router(admin_withdrawals.router)
    dp.include_router(admin_backup.router)
    dp.include_router(admin_logs.router)
    dp.include_router(admin_inventory.router)
    dp.include_router(admin_voltx_ranges.router)
    
    # User handlers
    from bot.handlers.user import start, menu, usa_name, twofa, number, balance, traffic, referral, support, withdraw, settings, language
    dp.include_router(start.router)
    dp.include_router(menu.router)
    dp.include_router(usa_name.router)
    dp.include_router(twofa.router)
    dp.include_router(number.router)
    dp.include_router(balance.router)
    dp.include_router(traffic.router)
    dp.include_router(referral.router)
    dp.include_router(support.router)
    dp.include_router(withdraw.router)
    dp.include_router(settings.router)
    dp.include_router(language.router)
    
    logger.info("✅ All handlers registered successfully!")
