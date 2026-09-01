"""
====================================================
🦄 INFINITY X NUMBER BOT - DATABASE FILE
====================================================
All MongoDB operations for the bot
====================================================
"""

import os
import logging
from datetime import datetime, timedelta
from typing import List, Dict, Optional, Any
from pymongo import MongoClient, ASCENDING, DESCENDING, TEXT
from pymongo.errors import DuplicateKeyError, ConnectionFailure
from bson import ObjectId
import pytz

# ====================================================
# LOGGING SETUP
# ====================================================
logger = logging.getLogger(__name__)

# ====================================================
# DATABASE CLASS
# ====================================================
class Database:
    """Database operations for Infinity X Number Bot"""
    
    def __init__(self, mongodb_uri: str):
        """Initialize database connection"""
        try:
            self.client = MongoClient(mongodb_uri)
            self.db = self.client['telegram_otp_bot']
            self.create_indexes()  # ← এই লাইন কল করে
            logger.info("✅ Database connected successfully!")
        except ConnectionFailure as e:
            logger.error(f"❌ Database connection failed: {e}")
            raise e
        except Exception as e:
            logger.error(f"❌ Database initialization error: {e}")
            raise e
    
    # ================================================
    # INDEXES
    # ================================================
    def create_indexes(self):  # ← এই মেথডটি যোগ করুন
        """Create all database indexes for better performance"""
        try:
            # Users collection indexes
            self.db.users.create_index([("user_id", ASCENDING)], unique=True)
            self.db.users.create_index([("username", TEXT)])
            self.db.users.create_index([("joined_date", DESCENDING)])
            
            # OTP requests indexes
            self.db.otp_requests.create_index([("user_id", ASCENDING)])
            self.db.otp_requests.create_index([("request_id", ASCENDING)], unique=True)
            self.db.otp_requests.create_index([("status", ASCENDING)])
            self.db.otp_requests.create_index([("created_at", DESCENDING)])
            
            # Withdraw requests indexes
            self.db.withdraw_requests.create_index([("user_id", ASCENDING)])
            self.db.withdraw_requests.create_index([("status", ASCENDING)])
            self.db.withdraw_requests.create_index([("created_at", DESCENDING)])
            
            # Settings index
            self.db.settings.create_index([("_id", ASCENDING)])
            
            # Countries index
            self.db.countries.create_index([("code", ASCENDING)], unique=True)
            self.db.countries.create_index([("name", TEXT)])
            
            # Services index
            self.db.services.create_index([("name", ASCENDING)], unique=True)
            self.db.services.create_index([("status", ASCENDING)])
            
            # Ranges index
            self.db.ranges.create_index([("service", ASCENDING)])
            self.db.ranges.create_index([("country_code", ASCENDING)])
            self.db.ranges.create_index([("rid", ASCENDING)])
            
            # Broadcasts index
            self.db.broadcasts.create_index([("created_at", DESCENDING)])
            
            # Logs index
            self.db.logs.create_index([("created_at", DESCENDING)])
            self.db.logs.create_index([("user_id", ASCENDING)])
            self.db.logs.create_index([("action", ASCENDING)])
            
            logger.info("✅ All database indexes created successfully!")
        except Exception as e:
            logger.error(f"❌ Index creation error: {e}")
    
    # ================================================
    # USERS OPERATIONS
    # ================================================
    
    def add_user(self, user_id: int, username: str = None, first_name: str = None) -> bool:
        """Add new user to database"""
        try:
            # Check if user exists
            existing = self.db.users.find_one({"user_id": user_id})
            if existing:
                return False
            
            # Check if admin
            from config import config
            is_admin = user_id in config.ADMIN_IDS
            
            # Create user document
            user = {
                "user_id": user_id,
                "username": username or "",
                "first_name": first_name or "User",
                "balance": 0.0,
                "total_earned": 0.0,
                "total_withdrawn": 0.0,
                "otp_count": 0,
                "is_admin": is_admin,
                "is_banned": False,
                "last_otp_time": None,
                "cooldown_until": None,
                "joined_date": datetime.now().strftime("%Y-%m-%d"),
                "created_at": datetime.now(),
                "updated_at": datetime.now()
            }
            
            self.db.users.insert_one(user)
            logger.info(f"✅ New user added: {user_id} ({first_name})")
            return True
            
        except DuplicateKeyError:
            logger.warning(f"⚠️ User {user_id} already exists")
            return False
        except Exception as e:
            logger.error(f"❌ Error adding user {user_id}: {e}")
            return False
    
    def get_user(self, user_id: int) -> Optional[Dict]:
        """Get user data by user_id"""
        try:
            return self.db.users.find_one({"user_id": user_id})
        except Exception as e:
            logger.error(f"❌ Error getting user {user_id}: {e}")
            return None
    
    def get_all_users(self) -> List[Dict]:
        """Get all users"""
        try:
            return list(self.db.users.find({}))
        except Exception as e:
            logger.error(f"❌ Error getting all users: {e}")
            return []
    
    def get_active_users(self) -> List[Dict]:
        """Get active users (not banned)"""
        try:
            return list(self.db.users.find({"is_banned": False}))
        except Exception as e:
            logger.error(f"❌ Error getting active users: {e}")
            return []
    
    def get_user_balance(self, user_id: int) -> float:
        """Get user balance"""
        try:
            user = self.get_user(user_id)
            return user.get('balance', 0.0) if user else 0.0
        except Exception as e:
            logger.error(f"❌ Error getting balance for {user_id}: {e}")
            return 0.0
    
    def update_user_balance(self, user_id: int, amount: float) -> bool:
        """Update user balance"""
        try:
            result = self.db.users.update_one(
                {"user_id": user_id},
                {
                    "$inc": {
                        "balance": amount,
                        "total_earned": amount if amount > 0 else 0,
                        "otp_count": 1 if amount > 0 else 0
                    },
                    "$set": {
                        "updated_at": datetime.now(),
                        "last_otp_time": datetime.now() if amount > 0 else None
                    }
                }
            )
            return result.modified_count > 0
        except Exception as e:
            logger.error(f"❌ Error updating balance for {user_id}: {e}")
            return False
    
    def deduct_balance(self, user_id: int, amount: float) -> bool:
        """Deduct user balance (for withdrawals)"""
        try:
            # Check if user has enough balance
            user = self.get_user(user_id)
            if not user or user.get('balance', 0) < amount:
                return False
            
            result = self.db.users.update_one(
                {"user_id": user_id},
                {
                    "$inc": {
                        "balance": -amount,
                        "total_withdrawn": amount
                    },
                    "$set": {"updated_at": datetime.now()}
                }
            )
            return result.modified_count > 0
        except Exception as e:
            logger.error(f"❌ Error deducting balance for {user_id}: {e}")
            return False
    
    def set_cooldown(self, user_id: int, seconds: int = 3) -> bool:
        """Set cooldown for user"""
        try:
            cooldown_until = datetime.now() + timedelta(seconds=seconds)
            result = self.db.users.update_one(
                {"user_id": user_id},
                {"$set": {"cooldown_until": cooldown_until}}
            )
            return result.modified_count > 0
        except Exception as e:
            logger.error(f"❌ Error setting cooldown for {user_id}: {e}")
            return False
    
    def check_cooldown(self, user_id: int) -> tuple:
        """Check if user is in cooldown"""
        try:
            user = self.get_user(user_id)
            if not user:
                return False, 0
            
            cooldown_until = user.get('cooldown_until')
            if cooldown_until:
                if datetime.now() < cooldown_until:
                    remaining = int((cooldown_until - datetime.now()).total_seconds())
                    return True, remaining
            
            return False, 0
        except Exception as e:
            logger.error(f"❌ Error checking cooldown for {user_id}: {e}")
            return False, 0
    
    def ban_user(self, user_id: int) -> bool:
        """Ban a user"""
        try:
            result = self.db.users.update_one(
                {"user_id": user_id},
                {"$set": {"is_banned": True, "updated_at": datetime.now()}}
            )
            return result.modified_count > 0
        except Exception as e:
            logger.error(f"❌ Error banning user {user_id}: {e}")
            return False
    
    def unban_user(self, user_id: int) -> bool:
        """Unban a user"""
        try:
            result = self.db.users.update_one(
                {"user_id": user_id},
                {"$set": {"is_banned": False, "updated_at": datetime.now()}}
            )
            return result.modified_count > 0
        except Exception as e:
            logger.error(f"❌ Error unbanning user {user_id}: {e}")
            return False
    
    def count_users(self) -> int:
        """Count total users"""
        try:
            return self.db.users.count_documents({})
        except Exception as e:
            logger.error(f"❌ Error counting users: {e}")
            return 0
    
    def count_active_users(self) -> int:
        """Count active users"""
        try:
            return self.db.users.count_documents({"is_banned": False})
        except Exception as e:
            logger.error(f"❌ Error counting active users: {e}")
            return 0
    
    # ================================================
    # OTP REQUESTS OPERATIONS
    # ================================================
    
    def add_otp_request(
        self,
        user_id: int,
        number: str,
        national_number: str,
        country: str,
        country_code: str,
        service: str,
        rid: str,
        request_id: str
    ) -> str:
        """Add OTP request to database"""
        try:
            otp_request = {
                "user_id": user_id,
                "number": number,
                "national_number": national_number,
                "country": country,
                "country_code": country_code,
                "service": service,
                "rid": rid,
                "request_id": request_id,
                "otp_code": None,
                "status": "pending",
                "earned": 0.0,
                "created_at": datetime.now(),
                "updated_at": datetime.now(),
                "completed_at": None
            }
            
            result = self.db.otp_requests.insert_one(otp_request)
            return str(result.inserted_id)
            
        except Exception as e:
            logger.error(f"❌ Error adding OTP request: {e}")
            return None
    
    def get_otp_request(self, request_id: str) -> Optional[Dict]:
        """Get OTP request by request_id"""
        try:
            return self.db.otp_requests.find_one({"request_id": request_id})
        except Exception as e:
            logger.error(f"❌ Error getting OTP request: {e}")
            return None
    
    def get_pending_otp_requests(self) -> List[Dict]:
        """Get all pending OTP requests"""
        try:
            return list(self.db.otp_requests.find({
                "status": "pending"
            }).sort("created_at", ASCENDING))
        except Exception as e:
            logger.error(f"❌ Error getting pending OTP requests: {e}")
            return []
    
    def get_user_otp_requests(self, user_id: int, limit: int = 50) -> List[Dict]:
        """Get user's OTP requests"""
        try:
            return list(self.db.otp_requests.find(
                {"user_id": user_id}
            ).sort("created_at", DESCENDING).limit(limit))
        except Exception as e:
            logger.error(f"❌ Error getting user OTP requests: {e}")
            return []
    
    def update_otp(self, request_id: str, otp_code: str) -> bool:
        """Update OTP code for request"""
        try:
            result = self.db.otp_requests.update_one(
                {"request_id": request_id},
                {
                    "$set": {
                        "otp_code": otp_code,
                        "status": "completed",
                        "completed_at": datetime.now(),
                        "updated_at": datetime.now()
                    }
                }
            )
            return result.modified_count > 0
        except Exception as e:
            logger.error(f"❌ Error updating OTP: {e}")
            return False
    
    def cancel_otp_request(self, request_id: str) -> bool:
        """Cancel an OTP request"""
        try:
            result = self.db.otp_requests.update_one(
                {"request_id": request_id},
                {
                    "$set": {
                        "status": "cancelled",
                        "updated_at": datetime.now()
                    }
                }
            )
            return result.modified_count > 0
        except Exception as e:
            logger.error(f"❌ Error cancelling OTP request: {e}")
            return False
    
    def delete_expired_otp_requests(self, hours: int = 24) -> int:
        """Delete expired OTP requests"""
        try:
            expiry_time = datetime.now() - timedelta(hours=hours)
            result = self.db.otp_requests.delete_many({
                "created_at": {"$lt": expiry_time},
                "status": "completed"
            })
            return result.deleted_count
        except Exception as e:
            logger.error(f"❌ Error deleting expired OTP requests: {e}")
            return 0
    
    # ================================================
    # WITHDRAW REQUESTS OPERATIONS
    # ================================================
    
    def add_withdraw_request(
        self,
        user_id: int,
        username: str,
        amount: float,
        method: str,
        account: str
    ) -> str:
        """Add withdraw request"""
        try:
            # Check if user has enough balance
            user = self.get_user(user_id)
            if not user or user.get('balance', 0) < amount:
                return None
            
            # Create withdraw request
            withdraw = {
                "user_id": user_id,
                "username": username,
                "amount": amount,
                "method": method,
                "account": account,
                "status": "pending",
                "created_at": datetime.now(),
                "updated_at": datetime.now(),
                "processed_at": None
            }
            
            result = self.db.withdraw_requests.insert_one(withdraw)
            return str(result.inserted_id)
            
        except Exception as e:
            logger.error(f"❌ Error adding withdraw request: {e}")
            return None
    
    def get_withdraw_request(self, request_id: str) -> Optional[Dict]:
        """Get withdraw request by ID"""
        try:
            return self.db.withdraw_requests.find_one({"_id": ObjectId(request_id)})
        except Exception as e:
            logger.error(f"❌ Error getting withdraw request: {e}")
            return None
    
    def get_pending_withdraws(self) -> List[Dict]:
        """Get all pending withdraw requests"""
        try:
            return list(self.db.withdraw_requests.find(
                {"status": "pending"}
            ).sort("created_at", ASCENDING))
        except Exception as e:
            logger.error(f"❌ Error getting pending withdraws: {e}")
            return []
    
    def get_user_withdraws(self, user_id: int, limit: int = 50) -> List[Dict]:
        """Get user's withdraw requests"""
        try:
            return list(self.db.withdraw_requests.find(
                {"user_id": user_id}
            ).sort("created_at", DESCENDING).limit(limit))
        except Exception as e:
            logger.error(f"❌ Error getting user withdraws: {e}")
            return []
    
    def approve_withdraw(self, request_id: str) -> bool:
        """Approve a withdraw request"""
        try:
            # Get the request
            request = self.get_withdraw_request(request_id)
            if not request or request.get('status') != 'pending':
                return False
            
            # Deduct user balance
            user_id = request.get('user_id')
            amount = request.get('amount')
            
            if not self.deduct_balance(user_id, amount):
                return False
            
            # Update request status
            result = self.db.withdraw_requests.update_one(
                {"_id": ObjectId(request_id)},
                {
                    "$set": {
                        "status": "approved",
                        "processed_at": datetime.now(),
                        "updated_at": datetime.now()
                    }
                }
            )
            return result.modified_count > 0
            
        except Exception as e:
            logger.error(f"❌ Error approving withdraw: {e}")
            return False
    
    def reject_withdraw(self, request_id: str) -> bool:
        """Reject a withdraw request"""
        try:
            result = self.db.withdraw_requests.update_one(
                {"_id": ObjectId(request_id)},
                {
                    "$set": {
                        "status": "rejected",
                        "processed_at": datetime.now(),
                        "updated_at": datetime.now()
                    }
                }
            )
            return result.modified_count > 0
        except Exception as e:
            logger.error(f"❌ Error rejecting withdraw: {e}")
            return False
    
    # ================================================
    # SETTINGS OPERATIONS
    # ================================================
    
    def get_setting(self, key: str, default: Any = None) -> Any:
        """Get a setting value"""
        try:
            settings = self.db.settings.find_one({"_id": "config"})
            if settings and key in settings:
                return settings[key]
            return default
        except Exception as e:
            logger.error(f"❌ Error getting setting {key}: {e}")
            return default
    
    def get_settings(self) -> Dict:
        """Get all settings"""
        try:
            settings = self.db.settings.find_one({"_id": "config"})
            if not settings:
                # Create default settings
                settings = {
                    "_id": "config",
                    "otp_rate": 0.40,
                    "min_withdraw": 50.0,
                    "cooldown": 3,
                    "channel_id": "",
                    "channel_link": "",
                    "otp_group_id": "",
                    "maintenance_mode": False,
                    "api_key": "",
                    "api_url": "",
                    "auto_update": True,
                    "max_otp_per_user": 1000,
                    "max_withdraw_per_day": 3,
                    "broadcast_enabled": True,
                    "created_at": datetime.now(),
                    "updated_at": datetime.now()
                }
                self.db.settings.insert_one(settings)
            
            return settings
            
        except Exception as e:
            logger.error(f"❌ Error getting settings: {e}")
            return {}
    
    def update_setting(self, key: str, value: Any) -> bool:
        """Update a single setting"""
        try:
            result = self.db.settings.update_one(
                {"_id": "config"},
                {
                    "$set": {
                        key: value,
                        "updated_at": datetime.now()
                    }
                },
                upsert=True
            )
            return result.modified_count > 0 or result.upserted_id is not None
        except Exception as e:
            logger.error(f"❌ Error updating setting {key}: {e}")
            return False
    
    def update_settings(self, settings: Dict) -> bool:
        """Update multiple settings"""
        try:
            settings['updated_at'] = datetime.now()
            result = self.db.settings.update_one(
                {"_id": "config"},
                {"$set": settings},
                upsert=True
            )
            return result.modified_count > 0 or result.upserted_id is not None
        except Exception as e:
            logger.error(f"❌ Error updating settings: {e}")
            return False
    
    def get_otp_rate(self) -> float:
        """Get current OTP rate"""
        return self.get_setting('otp_rate', 0.40)
    
    def get_min_withdraw(self) -> float:
        """Get minimum withdraw amount"""
        return self.get_setting('min_withdraw', 50.0)
    
    def get_cooldown(self) -> int:
        """Get cooldown seconds"""
        return self.get_setting('cooldown', 3)
    
    def get_channel_id(self) -> str:
        """Get channel ID"""
        return self.get_setting('channel_id', '')
    
    def get_channel_link(self) -> str:
        """Get channel link"""
        return self.get_setting('channel_link', '')
    
    def get_otp_group_id(self) -> str:
        """Get OTP group ID"""
        return self.get_setting('otp_group_id', '')
    
    def get_api_key(self) -> str:
        """Get API key"""
        return self.get_setting('api_key', '')
    
    def get_api_url(self) -> str:
        """Get API URL"""
        return self.get_setting('api_url', '')
    
    def is_maintenance_mode(self) -> bool:
        """Check if maintenance mode is enabled"""
        return self.get_setting('maintenance_mode', False)
    
    def set_maintenance_mode(self, enabled: bool) -> bool:
        """Set maintenance mode"""
        return self.update_setting('maintenance_mode', enabled)
    
    def is_auto_update_enabled(self) -> bool:
        """Check if auto update is enabled"""
        return self.get_setting('auto_update', True)
    
    def set_auto_update(self, enabled: bool) -> bool:
        """Enable or disable auto update"""
        return self.update_setting('auto_update', enabled)
    
    # ================================================
    # COUNTRY OPERATIONS
    # ================================================
    
    def add_country(
        self,
        name: str,
        code: str,
        flag: str,
        dial_code: str,
        status: bool = True
    ) -> bool:
        """Add a country"""
        try:
            # Check if country exists
            existing = self.db.countries.find_one({"code": code.upper()})
            if existing:
                return self.update_country_status(code, status)
            
            country = {
                "name": name,
                "code": code.upper(),
                "flag": flag,
                "dial_code": dial_code,
                "status": status,
                "services": [],
                "created_at": datetime.now(),
                "updated_at": datetime.now()
            }
            
            self.db.countries.insert_one(country)
            logger.info(f"✅ Country added: {name} ({code})")
            return True
            
        except Exception as e:
            logger.error(f"❌ Error adding country {code}: {e}")
            return False
    
    def get_country(self, code: str) -> Optional[Dict]:
        """Get country by code"""
        try:
            return self.db.countries.find_one({"code": code.upper()})
        except Exception as e:
            logger.error(f"❌ Error getting country {code}: {e}")
            return None
    
    def get_country_by_name(self, name: str) -> Optional[Dict]:
        """Get country by name"""
        try:
            return self.db.countries.find_one({"name": name})
        except Exception as e:
            logger.error(f"❌ Error getting country by name {name}: {e}")
            return None
    
    def get_all_countries(self) -> List[Dict]:
        """Get all countries"""
        try:
            return list(self.db.countries.find().sort("name", ASCENDING))
        except Exception as e:
            logger.error(f"❌ Error getting all countries: {e}")
            return []
    
    def get_active_countries(self) -> List[Dict]:
        """Get active countries"""
        try:
            return list(self.db.countries.find(
                {"status": True}
            ).sort("name", ASCENDING))
        except Exception as e:
            logger.error(f"❌ Error getting active countries: {e}")
            return []
    
    def update_country_status(self, code: str, status: bool) -> bool:
        """Update country status"""
        try:
            result = self.db.countries.update_one(
                {"code": code.upper()},
                {
                    "$set": {
                        "status": status,
                        "updated_at": datetime.now()
                    }
                }
            )
            return result.modified_count > 0
        except Exception as e:
            logger.error(f"❌ Error updating country status {code}: {e}")
            return False
    
    def delete_country(self, code: str) -> bool:
        """Delete a country"""
        try:
            result = self.db.countries.delete_one({"code": code.upper()})
            return result.deleted_count > 0
        except Exception as e:
            logger.error(f"❌ Error deleting country {code}: {e}")
            return False
    
    def add_service_to_country(self, code: str, service: str) -> bool:
        """Add a service to country's service list"""
        try:
            result = self.db.countries.update_one(
                {"code": code.upper()},
                {
                    "$addToSet": {"services": service},
                    "$set": {"updated_at": datetime.now()}
                }
            )
            return result.modified_count > 0
        except Exception as e:
            logger.error(f"❌ Error adding service to country {code}: {e}")
            return False
    
    def remove_service_from_country(self, code: str, service: str) -> bool:
        """Remove a service from country's service list"""
        try:
            result = self.db.countries.update_one(
                {"code": code.upper()},
                {
                    "$pull": {"services": service},
                    "$set": {"updated_at": datetime.now()}
                }
            )
            return result.modified_count > 0
        except Exception as e:
            logger.error(f"❌ Error removing service from country {code}: {e}")
            return False
    
    # ================================================
    # SERVICE OPERATIONS
    # ================================================
    
    def add_service(self, name: str, status: bool = True) -> bool:
        """Add a service"""
        try:
            # Check if service exists
            existing = self.db.services.find_one({"name": name})
            if existing:
                return self.update_service_status(name, status)
            
            service = {
                "name": name,
                "status": status,
                "traffic": 0,
                "created_at": datetime.now(),
                "updated_at": datetime.now()
            }
            
            self.db.services.insert_one(service)
            logger.info(f"✅ Service added: {name}")
            return True
            
        except Exception as e:
            logger.error(f"❌ Error adding service {name}: {e}")
            return False
    
    def get_service(self, name: str) -> Optional[Dict]:
        """Get service by name"""
        try:
            return self.db.services.find_one({"name": name})
        except Exception as e:
            logger.error(f"❌ Error getting service {name}: {e}")
            return None
    
    def get_all_services(self) -> List[Dict]:
        """Get all services"""
        try:
            return list(self.db.services.find().sort("name", ASCENDING))
        except Exception as e:
            logger.error(f"❌ Error getting all services: {e}")
            return []
    
    def get_active_services(self) -> List[Dict]:
        """Get active services"""
        try:
            return list(self.db.services.find(
                {"status": True}
            ).sort("traffic", DESCENDING))
        except Exception as e:
            logger.error(f"❌ Error getting active services: {e}")
            return []
    
    def update_service_status(self, name: str, status: bool) -> bool:
        """Update service status"""
        try:
            result = self.db.services.update_one(
                {"name": name},
                {
                    "$set": {
                        "status": status,
                        "updated_at": datetime.now()
                    }
                }
            )
            return result.modified_count > 0
        except Exception as e:
            logger.error(f"❌ Error updating service status {name}: {e}")
            return False
    
    def update_service_traffic(self, name: str, traffic: int) -> bool:
        """Update service traffic"""
        try:
            result = self.db.services.update_one(
                {"name": name},
                {
                    "$set": {
                        "traffic": traffic,
                        "updated_at": datetime.now()
                    }
                }
            )
            return result.modified_count > 0
        except Exception as e:
            logger.error(f"❌ Error updating service traffic {name}: {e}")
            return False
    
    def delete_service(self, name: str) -> bool:
        """Delete a service"""
        try:
            result = self.db.services.delete_one({"name": name})
            return result.deleted_count > 0
        except Exception as e:
            logger.error(f"❌ Error deleting service {name}: {e}")
            return False
    
    # ================================================
    # RANGE OPERATIONS
    # ================================================
    
    def add_range(
        self,
        service: str,
        rid: str,
        range_str: str,
        country_code: str = "",
        country_name: str = "",
        operator: str = ""
    ) -> bool:
        """Add a range"""
        try:
            # Check if range exists
            existing = self.db.ranges.find_one({"rid": rid, "service": service})
            if existing:
                return self.update_range_status(rid, service, True)
            
            range_data = {
                "service": service,
                "rid": rid,
                "range": range_str,
                "country_code": country_code.upper() if country_code else "",
                "country_name": country_name,
                "operator": operator,
                "status": True,
                "created_at": datetime.now(),
                "updated_at": datetime.now()
            }
            
            self.db.ranges.insert_one(range_data)
            logger.info(f"✅ Range added: {range_str} ({service})")
            return True
            
        except Exception as e:
            logger.error(f"❌ Error adding range {rid}: {e}")
            return False
    
    def get_range(self, rid: str, service: str) -> Optional[Dict]:
        """Get range by rid and service"""
        try:
            return self.db.ranges.find_one({"rid": rid, "service": service})
        except Exception as e:
            logger.error(f"❌ Error getting range: {e}")
            return None
    
    def get_ranges_by_service(self, service: str) -> List[Dict]:
        """Get ranges by service"""
        try:
            return list(self.db.ranges.find({
                "service": service,
                "status": True
            }))
        except Exception as e:
            logger.error(f"❌ Error getting ranges by service {service}: {e}")
            return []
    
    def get_ranges_by_country(self, country_code: str) -> List[Dict]:
        """Get ranges by country"""
        try:
            return list(self.db.ranges.find({
                "country_code": country_code.upper(),
                "status": True
            }))
        except Exception as e:
            logger.error(f"❌ Error getting ranges by country {country_code}: {e}")
            return []
    
    def get_ranges_by_service_country(
        self,
        service: str,
        country_code: str
    ) -> List[Dict]:
        """Get ranges by service and country"""
        try:
            return list(self.db.ranges.find({
                "service": service,
                "country_code": country_code.upper(),
                "status": True
            }))
        except Exception as e:
            logger.error(f"❌ Error getting ranges by service and country: {e}")
            return []
    
    def get_all_ranges(self) -> List[Dict]:
        """Get all ranges"""
        try:
            return list(self.db.ranges.find({"status": True}))
        except Exception as e:
            logger.error(f"❌ Error getting all ranges: {e}")
            return []
    
    def update_range_status(self, rid: str, service: str, status: bool) -> bool:
        """Update range status"""
        try:
            result = self.db.ranges.update_one(
                {"rid": rid, "service": service},
                {
                    "$set": {
                        "status": status,
                        "updated_at": datetime.now()
                    }
                }
            )
            return result.modified_count > 0
        except Exception as e:
            logger.error(f"❌ Error updating range status: {e}")
            return False
    
    def delete_range(self, rid: str, service: str) -> bool:
        """Delete a range"""
        try:
            result = self.db.ranges.delete_one({"rid": rid, "service": service})
            return result.deleted_count > 0
        except Exception as e:
            logger.error(f"❌ Error deleting range: {e}")
            return False
    
    # ================================================
    # BROADCAST OPERATIONS
    # ================================================
    
    def add_broadcast(
        self,
        admin_id: int,
        message: str,
        sent: int = 0,
        failed: int = 0
    ) -> str:
        """Add broadcast record"""
        try:
            broadcast = {
                "admin_id": admin_id,
                "message": message,
                "sent": sent,
                "failed": failed,
                "created_at": datetime.now(),
                "updated_at": datetime.now()
            }
            
            result = self.db.broadcasts.insert_one(broadcast)
            logger.info(f"✅ Broadcast added by admin {admin_id}")
            return str(result.inserted_id)
            
        except Exception as e:
            logger.error(f"❌ Error adding broadcast: {e}")
            return None
    
    def get_broadcasts(self, limit: int = 50) -> List[Dict]:
        """Get recent broadcasts"""
        try:
            return list(self.db.broadcasts.find({}).sort("created_at", DESCENDING).limit(limit))
        except Exception as e:
            logger.error(f"❌ Error getting broadcasts: {e}")
            return []
    
    def get_broadcast(self, broadcast_id: str) -> Optional[Dict]:
        """Get a broadcast by ID"""
        try:
            return self.db.broadcasts.find_one({"_id": ObjectId(broadcast_id)})
        except Exception as e:
            logger.error(f"❌ Error getting broadcast: {e}")
            return None
    
    def update_broadcast_stats(
        self,
        broadcast_id: str,
        sent: int,
        failed: int
    ) -> bool:
        """Update broadcast statistics"""
        try:
            result = self.db.broadcasts.update_one(
                {"_id": ObjectId(broadcast_id)},
                {
                    "$set": {
                        "sent": sent,
                        "failed": failed,
                        "updated_at": datetime.now()
                    }
                }
            )
            return result.modified_count > 0
        except Exception as e:
            logger.error(f"❌ Error updating broadcast stats: {e}")
            return False
    
    def delete_broadcast(self, broadcast_id: str) -> bool:
        """Delete a broadcast record"""
        try:
            result = self.db.broadcasts.delete_one({"_id": ObjectId(broadcast_id)})
            return result.deleted_count > 0
        except Exception as e:
            logger.error(f"❌ Error deleting broadcast: {e}")
            return False
    
    # ================================================
    # LOG OPERATIONS
    # ================================================
    
    def add_log(
        self,
        action: str,
        user_id: int = None,
        details: Dict = None,
        status: str = "success"
    ) -> str:
        """Add a log entry"""
        try:
            log = {
                "action": action,
                "user_id": user_id,
                "details": details or {},
                "status": status,
                "created_at": datetime.now()
            }
            
            result = self.db.logs.insert_one(log)
            return str(result.inserted_id)
            
        except Exception as e:
            logger.error(f"❌ Error adding log: {e}")
            return None
    
    def get_logs(
        self,
        limit: int = 100,
        action: str = None,
        user_id: int = None,
        status: str = None
    ) -> List[Dict]:
        """Get logs with filters"""
        try:
            query = {}
            if action:
                query["action"] = action
            if user_id:
                query["user_id"] = user_id
            if status:
                query["status"] = status
            
            return list(self.db.logs.find(query).sort("created_at", DESCENDING).limit(limit))
            
        except Exception as e:
            logger.error(f"❌ Error getting logs: {e}")
            return []
    
    def get_user_logs(self, user_id: int, limit: int = 50) -> List[Dict]:
        """Get logs for a specific user"""
        try:
            return list(self.db.logs.find(
                {"user_id": user_id}
            ).sort("created_at", DESCENDING).limit(limit))
        except Exception as e:
            logger.error(f"❌ Error getting user logs: {e}")
            return []
    
    def clean_old_logs(self, days: int = 30) -> int:
        """Delete old logs"""
        try:
            expiry_time = datetime.now() - timedelta(days=days)
            result = self.db.logs.delete_many({
                "created_at": {"$lt": expiry_time}
            })
            logger.info(f"✅ Cleaned {result.deleted_count} old logs")
            return result.deleted_count
        except Exception as e:
            logger.error(f"❌ Error cleaning logs: {e}")
            return 0
    
    # ================================================
    # STATISTICS OPERATIONS
    # ================================================
    
    def get_stats(self) -> Dict:
        """Get bot statistics"""
        try:
            total_users = self.count_users()
            active_users = self.count_active_users()
            
            pending_withdraws = len(self.get_pending_withdraws())
            
            # Get today's OTP count
            today = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
            today_otp = self.db.otp_requests.count_documents({
                "status": "completed",
                "created_at": {"$gte": today}
            })
            
            # Get total balance across all users
            pipeline = [
                {"$group": {"_id": None, "total": {"$sum": "$balance"}}}
            ]
            result = list(self.db.users.aggregate(pipeline))
            total_balance = result[0]['total'] if result else 0
            
            # Get active services count
            active_services = len(self.get_active_services())
            
            # Get active countries count
            active_countries = len(self.get_active_countries())
            
            return {
                "total_users": total_users,
                "active_users": active_users,
                "total_balance": round(total_balance, 2),
                "today_otp": today_otp,
                "pending_withdraws": pending_withdraws,
                "active_services": active_services,
                "active_countries": active_countries,
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"❌ Error getting stats: {e}")
            return {}
    
    def get_user_stats(self, user_id: int) -> Dict:
        """Get user statistics"""
        try:
            user = self.get_user(user_id)
            if not user:
                return {}
            
            # Get user's OTP count
            otp_count = self.db.otp_requests.count_documents({
                "user_id": user_id,
                "status": "completed"
            })
            
            # Get user's pending withdraws
            pending_withdraws = self.db.withdraw_requests.count_documents({
                "user_id": user_id,
                "status": "pending"
            })
            
            return {
                "balance": user.get('balance', 0),
                "total_earned": user.get('total_earned', 0),
                "total_withdrawn": user.get('total_withdrawn', 0),
                "otp_count": otp_count,
                "pending_withdraws": pending_withdraws,
                "joined_date": user.get('joined_date'),
                "is_admin": user.get('is_admin', False)
            }
            
        except Exception as e:
            logger.error(f"❌ Error getting user stats: {e}")
            return {}
    
    # ================================================
    # TRAFFIC OPERATIONS
    # ================================================
    
    def update_traffic_stats(self):
        """Update traffic statistics for services"""
        try:
            # Get counts from OTP requests
            pipeline = [
                {"$match": {"status": "completed"}},
                {"$group": {
                    "_id": "$service",
                    "count": {"$sum": 1}
                }},
                {"$sort": {"count": -1}}
            ]
            
            results = list(self.db.otp_requests.aggregate(pipeline))
            
            for result in results:
                service_name = result['_id']
                count = result['count']
                self.update_service_traffic(service_name, count)
            
            logger.info(f"✅ Traffic stats updated for {len(results)} services")
            
        except Exception as e:
            logger.error(f"❌ Error updating traffic stats: {e}")
    
    def get_top_services(self, limit: int = 10) -> List[Dict]:
        """Get top services by traffic"""
        try:
            return list(self.db.services.find(
                {"status": True}
            ).sort("traffic", DESCENDING).limit(limit))
        except Exception as e:
            logger.error(f"❌ Error getting top services: {e}")
            return []
    
    def get_top_countries(self, limit: int = 10) -> List[Dict]:
        """Get top countries by usage"""
        try:
            pipeline = [
                {"$match": {"status": "completed"}},
                {"$group": {
                    "_id": "$country",
                    "count": {"$sum": 1}
                }},
                {"$sort": {"count": -1}},
                {"$limit": limit}
            ]
            
            results = list(self.db.otp_requests.aggregate(pipeline))
            return results
            
        except Exception as e:
            logger.error(f"❌ Error getting top countries: {e}")
            return []
    
    # ================================================
    # MAINTENANCE OPERATIONS
    # ================================================
    
    def set_maintenance_mode(self, enabled: bool) -> bool:
        """Set maintenance mode"""
        return self.update_setting('maintenance_mode', enabled)
    
    def is_maintenance_mode(self) -> bool:
        """Check if maintenance mode is enabled"""
        return self.get_setting('maintenance_mode', False)
    
    def get_otp_rate(self) -> float:
        """Get current OTP rate"""
        return self.get_setting('otp_rate', 0.40)
    
    def get_min_withdraw(self) -> float:
        """Get minimum withdraw amount"""
        return self.get_setting('min_withdraw', 50.0)
    
    def get_cooldown(self) -> int:
        """Get cooldown seconds"""
        return self.get_setting('cooldown', 3)
    
    def get_channel_id(self) -> str:
        """Get channel ID"""
        return self.get_setting('channel_id', '')
    
    def get_channel_link(self) -> str:
        """Get channel link"""
        return self.get_setting('channel_link', '')
    
    def get_otp_group_id(self) -> str:
        """Get OTP group ID"""
        return self.get_setting('otp_group_id', '')
    
    def get_api_key(self) -> str:
        """Get API key"""
        return self.get_setting('api_key', '')
    
    def get_api_url(self) -> str:
        """Get API URL"""
        return self.get_setting('api_url', '')
    
    def is_auto_update_enabled(self) -> bool:
        """Check if auto update is enabled"""
        return self.get_setting('auto_update', True)
    
    def set_auto_update(self, enabled: bool) -> bool:
        """Enable or disable auto update"""
        return self.update_setting('auto_update', enabled)

# ====================================================
# END OF FILE
# 🦄 Infinity X Number Bot - database.py
# ====================================================
