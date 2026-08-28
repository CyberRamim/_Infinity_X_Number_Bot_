from aiogram import Router
import logging

logger = logging.getLogger(__name__)
router = Router()

def register_all_handlers(dp):
    """📌 সব হ্যান্ডলার রেজিস্টার"""
    
    # Admin Handlers
    from bot.handlers.admin import (
        admin, dashboard, users, services, countries,
        broadcast, force_join, admins, system, messages,
        maintenance, providers, traffic_dashboard, withdrawals,
        backup, logs, inventory, voltx_ranges
    )
    
    dp.include_router(admin.router)
    dp.include_router(dashboard.router)
    dp.include_router(users.router)
    dp.include_router(services.router)
    dp.include_router(countries.router)
    dp.include_router(broadcast.router)
    dp.include_router(force_join.router)
    dp.include_router(admins.router)
    dp.include_router(system.router)
    dp.include_router(messages.router)
    dp.include_router(maintenance.router)
    dp.include_router(providers.router)
    dp.include_router(traffic_dashboard.router)
    dp.include_router(withdrawals.router)
    dp.include_router(backup.router)
    dp.include_router(logs.router)
    dp.include_router(inventory.router)
    dp.include_router(voltx_ranges.router)
    
    # User Handlers
    from bot.handlers.user import (
        start, menu, usa_name, twofa, number,
        balance, traffic, referral, support,
        withdraw, settings, language
    )
    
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
