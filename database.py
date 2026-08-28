import motor.motor_asyncio
from typing import Dict, List, Optional, Any
from config import (
    MONGO_URI, 
    DB_NAME, 
    DEFAULT_JOINING_BONUS, 
    DEFAULT_USD_TO_BDT, 
    DEFAULT_VOLTX_TOKEN, 
    DEFAULT_MAIN_CHANNEL, 
    DEFAULT_FORCE_JOIN_CHANNEL,
    MAX_RANGES_PER_COUNTRY
)

class Database:
    def __init__(self) -> None:
        """
        Initialize MongoDB Atlas Async IO Client and collections.
        """
        self.client = motor.motor_asyncio.AsyncIOMotorClient(MONGO_URI)
        self.db = self.client[DB_NAME]
        
        # Collections
        self.users = self.db["users"]
        self.settings = self.db["settings"]
        self.countries = self.db["countries"]
        self.services = self.db["services"]
        self.withdrawals = self.db["withdrawals"]
        self.active_orders = self.db["active_orders"]

    # ==========================================================================
    # GLOBAL SYSTEM SETTINGS MANAGEMENT
    # ==========================================================================
    async def get_settings(self) -> Dict[str, Any]:
        """
        Fetch global bot settings or create default if not exists.
        """
        settings = await self.settings.find_one({"id": "global_config"})
        if not settings:
            default_config = {
                "id": "global_config",
                "voltx_token": DEFAULT_VOLTX_TOKEN,
                "joining_bonus": DEFAULT_JOINING_BONUS,
                "usd_to_bdt": DEFAULT_USD_TO_BDT,
                "maintenance_mode": False,
                "main_channel_link": DEFAULT_MAIN_CHANNEL,
                "force_join_channel": DEFAULT_FORCE_JOIN_CHANNEL,
                "otp_groups": [],
                "method_groups": []
            }
            await self.settings.insert_one(default_config)
            return default_config
        return settings

    async def update_setting(self, key: str, value: Any) -> None:
        """
        Update a specific key-value pair in global settings.
        """
        await self.settings.update_one(
            {"id": "global_config"},
            {"$set": {key: value}},
            upsert=True
        )

    # ==========================================================================
    # USER MANAGEMENT & BALANCE PROTECTION
    # ==========================================================================
    async def get_user(self, user_id: int) -> Optional[Dict[str, Any]]:
        """
        Fetch a user document by Telegram User ID.
        """
        return await self.users.find_one({"user_id": user_id})

    async def add_user(self, user_id: int, username: Optional[str], full_name: str) -> Dict[str, Any]:
        """
        Register a new user if not already in database.
        """
        user = await self.get_user(user_id)
        if not user:
            new_user = {
                "user_id": user_id,
                "username": username if username else "N/A",
                "full_name": full_name,
                "balance_usd": 0.0,
                "is_verified": False,
                "is_banned": False,
                "referred_by": None,
                "total_orders": 0,
                "joined_date": None
            }
            await self.users.insert_one(new_user)
            return new_user
        return user

    async def verify_user_and_add_bonus(self, user_id: int) -> float:
        """
        Verify user force-join status and grant dynamic joining bonus once.
        """
        settings = await self.get_settings()
        bonus = settings.get("joining_bonus", DEFAULT_JOINING_BONUS)
        
        user = await self.get_user(user_id)
        if user and not user.get("is_verified", False):
            await self.users.update_one(
                {"user_id": user_id},
                {
                    "$set": {"is_verified": True},
                    "$inc": {"balance_usd": bonus}
                }
            )
            return bonus
        return 0.0

    async def update_user_balance(self, user_id: int, amount: float, operation: str = "add") -> bool:
        """
        Safely update user balance in USD (add or deduct).
        """
        if operation == "add":
            await self.users.update_one({"user_id": user_id}, {"$inc": {"balance_usd": amount}})
            return True
        elif operation == "deduct":
            user = await self.get_user(user_id)
            if user and user.get("balance_usd", 0.0) >= amount:
                await self.users.update_one({"user_id": user_id}, {"$inc": {"balance_usd": -amount}})
                return True
            return False
        return False

    async def set_user_ban_status(self, user_id: int, status: bool) -> None:
        """
        Ban or unban a user.
        """
        await self.users.update_one({"user_id": user_id}, {"$set": {"is_banned": status}})

    # ==========================================================================
    # DYNAMIC COUNTRY & 10-RANGE MULTI-FAILOVER ARCHITECTURE
    # ==========================================================================
    async def add_country(self, country_name: str, country_code: str, flag: str) -> None:
        """
        Add or update a country with flag and short code.
        """
        country_id = country_code.lower()
        await self.countries.update_one(
            {"country_id": country_id},
            {"$set": {
                "country_id": country_id,
                "name": country_name,
                "code": country_code.upper(),
                "flag": flag
            }},
            upsert=True
        )

    async def set_country_ranges(self, country_code: str, ranges_list: List[str]) -> None:
        """
        Set or update up to 10 specific ranges for a country.
        """
        limited_ranges = [r.strip() for r in ranges_list if r.strip()][:MAX_RANGES_PER_COUNTRY]
        await self.countries.update_one(
            {"code": country_code.upper()},
            {"$set": {"ranges": limited_ranges}},
            upsert=True
        )

    async def remove_country(self, country_code: str) -> None:
        """
        Delete a country and its associated ranges from DB.
        """
        await self.countries.delete_one({"code": country_code.upper()})

    async def get_all_countries(self) -> List[Dict[str, Any]]:
        """
        Fetch all configured countries.
        """
        cursor = self.countries.find({})
        return await cursor.to_list(length=100)

    async def get_country_ranges(self, country_code: str) -> List[str]:
        """
        Fetch all registered ranges (up to 10) for a given country code.
        """
        country = await self.countries.find_one({"code": country_code.upper()})
        if country:
            return country.get("ranges", [])
        return []

    # ==========================================================================
    # SERVICE MANAGEMENT
    # ==========================================================================
    async def add_service(self, service_name: str, service_code: str) -> None:
        """
        Add a new service to database (e.g., Facebook -> fb).
        """
        await self.services.update_one(
            {"service_code": service_code.lower()},
            {"$set": {"name": service_name, "service_code": service_code.lower()}},
            upsert=True
        )

    async def remove_service(self, service_code: str) -> None:
        """
        Remove a service from database.
        """
        await self.services.delete_one({"service_code": service_code.lower()})

    async def get_all_services(self) -> List[Dict[str, Any]]:
        """
        Fetch all active services.
        """
        cursor = self.services.find({})
        return await cursor.to_list(length=100)

    # ==========================================================================
    # ACTIVE ORDER & OTP TRACKING SYSTEM
    # ==========================================================================
    async def create_active_order(self, user_id: int, phone_number: str, order_id: str, country_code: str, service_code: str) -> None:
        """
        Save an active number request in database for 30-min tracking.
        """
        order_data = {
            "user_id": user_id,
            "phone_number": phone_number,
            "order_id": order_id,
            "country_code": country_code,
            "service_code": service_code,
            "status": "WAITING_FOR_OTP",
            "otp_code": None,
            "created_at": None
        }
        await self.active_orders.insert_one(order_data)

    async def update_order_otp(self, order_id: str, otp_code: str) -> None:
        """
        Update active order status when OTP is fetched.
        """
        await self.active_orders.update_one(
            {"order_id": order_id},
            {"$set": {"status": "COMPLETED", "otp_code": otp_code}}
        )

# Initialize global database object
db = Database()
      
