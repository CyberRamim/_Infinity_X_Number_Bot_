"""
🗄️ Database Module - Complete Version
ফিচার: MongoDB কানেকশন, কালেকশন ম্যানেজমেন্ট, ইনডেক্সিং, ইউটিলিটি ফাংশন
"""

import logging
from datetime import datetime
from typing import Optional, List, Dict, Any
from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase, AsyncIOMotorCollection
from pymongo.errors import ConnectionFailure, OperationFailure, ServerSelectionTimeoutError
from pymongo import IndexModel, ASCENDING, DESCENDING, TEXT
import asyncio

from bot.config import MONGO_URI, DB_NAME

# ============================================
# 📊 Logger Setup
# ============================================
logger = logging.getLogger(__name__)

# ============================================
# 🗄️ Database Class
# ============================================
class Database:
    """
    🗄️ সম্পূর্ণ ডাটাবেস ম্যানেজমেন্ট ক্লাস
    - কানেকশন ম্যানেজমেন্ট
    - কালেকশন ক্রিয়েশন
    - ইনডেক্স ম্যানেজমেন্ট
    - ইউটিলিটি ফাংশন
    """
    
    def __init__(self):
        self.client: Optional[AsyncIOMotorClient] = None
        self.db: Optional[AsyncIOMotorDatabase] = None
        self.connected: bool = False
        self._collections: Dict[str, AsyncIOMotorCollection] = {}

    # ============================================
    # 🔗 Connection Management
    # ============================================
    async def connect(self, retry: int = 3, delay: int = 2) -> bool:
        """
        MongoDB তে কানেক্ট করা
        - retry: কতবার চেষ্টা করবে
        - delay: চেষ্টার মধ্যে ব্যবধান (সেকেন্ড)
        """
        for attempt in range(retry):
            try:
                logger.info(f"🔄 Connecting to MongoDB (attempt {attempt + 1}/{retry})...")
                
                self.client = AsyncIOMotorClient(
                    MONGO_URI,
                    maxPoolSize=100,
                    minPoolSize=10,
                    maxIdleTimeMS=60000,
                    connectTimeoutMS=30000,
                    socketTimeoutMS=30000,
                    serverSelectionTimeoutMS=30000
                )
                
                # কানেকশন টেস্ট
                await self.client.admin.command('ping')
                
                self.db = self.client[DB_NAME]
                self.connected = True
                
                logger.info(f"✅ Connected to MongoDB successfully!")
                logger.info(f"📦 Database: {DB_NAME}")
                logger.info(f"🌐 Host: {self.client.address}")
                
                # ইনডেক্স তৈরি
                await self.create_all_indexes()
                
                return True
                
            except ConnectionFailure as e:
                logger.error(f"❌ Connection failed: {e}")
                if attempt < retry - 1:
                    logger.info(f"⏳ Retrying in {delay} seconds...")
                    await asyncio.sleep(delay)
                else:
                    logger.error("❌ All connection attempts failed!")
                    raise
            except Exception as e:
                logger.error(f"❌ Unexpected error: {e}")
                raise
        
        return False

    async def disconnect(self):
        """MongoDB থেকে ডিসকানেক্ট"""
        if self.client:
            self.client.close()
            self.connected = False
            logger.info("🔌 Disconnected from MongoDB")

    # ============================================
    # 📂 Collection Management
    # ============================================
    def get_collection(self, name: str) -> AsyncIOMotorCollection:
        """কালেকশন পাওয়া"""
        if not self.db:
            raise RuntimeError("Database not connected!")
        return self.db[name]

    async def get_or_create_collection(self, name: str) -> AsyncIOMotorCollection:
        """কালেকশন পাওয়া বা তৈরি করা"""
        if not self.db:
            raise RuntimeError("Database not connected!")
        
        # কালেকশন চেক
        collections = await self.db.list_collection_names()
        if name not in collections:
            logger.info(f"📂 Creating collection: {name}")
        
        return self.db[name]

    async def list_collections(self) -> List[str]:
        """সব কালেকশনের নাম"""
        if not self.db:
            raise RuntimeError("Database not connected!")
        return await self.db.list_collection_names()

    async def drop_collection(self, name: str) -> bool:
        """কালেকশন ডিলিট"""
        if not self.db:
            raise RuntimeError("Database not connected!")
        try:
            await self.db.drop_collection(name)
            logger.info(f"🗑️ Collection dropped: {name}")
            return True
        except Exception as e:
            logger.error(f"❌ Failed to drop collection: {e}")
            return False

    # ============================================
    # 📊 Index Management
    # ============================================
    async def create_all_indexes(self):
        """সব কালেকশনের জন্য ইনডেক্স তৈরি"""
        try:
            logger.info("📊 Creating database indexes...")
            
            # ইউজার কালেকশন
            await self.create_user_indexes()
            
            # সেটিংস কালেকশন
            await self.create_settings_indexes()
            
            # সার্ভিস কালেকশন
            await self.create_service_indexes()
            
            # কান্ট্রি কালেকশন
            await self.create_country_indexes()
            
            # ইনভেন্টরি কালেকশন
            await self.create_inventory_indexes()
            
            # উইথড্রয়াল কালেকশন
            await self.create_withdrawal_indexes()
            
            # ট্রাফিক কালেকশন
            await self.create_traffic_indexes()
            
            # রেফারেল কালেকশন
            await self.create_referral_indexes()
            
            # সাপোর্ট কালেকশন
            await self.create_support_indexes()
            
            # লগস কালেকশন
            await self.create_logs_indexes()
            
            # ট্রানজেকশন কালেকশন
            await self.create_transaction_indexes()
            
            # ভলটক্স রেঞ্জ কালেকশন
            await self.create_voltx_range_indexes()
            
            # ফাইলস কালেকশন
            await self.create_files_indexes()
            
            logger.info("✅ All indexes created successfully!")
            
        except Exception as e:
            logger.error(f"❌ Index creation failed: {e}")
            raise

    async def create_user_indexes(self):
        """ইউজার কালেকশনের ইনডেক্স"""
        collection = self.db.users
        indexes = [
            IndexModel([("user_id", ASCENDING)], unique=True),
            IndexModel([("username", ASCENDING)]),
            IndexModel([("banned", ASCENDING)]),
            IndexModel([("join_date", DESCENDING)]),
            IndexModel([("balance", ASCENDING)]),
            IndexModel([("ref_count", DESCENDING)]),
            IndexModel([("last_activity", DESCENDING)])
        ]
        await collection.create_indexes(indexes)

    async def create_settings_indexes(self):
        """সেটিংস কালেকশনের ইনডেক্স"""
        collection = self.db.settings
        indexes = [
            IndexModel([("id", ASCENDING)], unique=True)
        ]
        await collection.create_indexes(indexes)

    async def create_service_indexes(self):
        """সার্ভিস কালেকশনের ইনডেক্স"""
        collection = self.db.services
        indexes = [
            IndexModel([("name", ASCENDING)], unique=True),
            IndexModel([("active", ASCENDING)])
        ]
        await collection.create_indexes(indexes)

    async def create_country_indexes(self):
        """কান্ট্রি কালেকশনের ইনডেক্স"""
        collection = self.db.countries
        indexes = [
            IndexModel([("code", ASCENDING)], unique=True),
            IndexModel([("name", ASCENDING)]),
            IndexModel([("active", ASCENDING)])
        ]
        await collection.create_indexes(indexes)

    async def create_inventory_indexes(self):
        """ইনভেন্টরি কালেকশনের ইনডেক্স"""
        collection = self.db.inventory
        indexes = [
            IndexModel([("number", ASCENDING)], unique=True),
            IndexModel([("country", ASCENDING)]),
            IndexModel([("service", ASCENDING)]),
            IndexModel([("used", ASCENDING)]),
            IndexModel([("assigned_to", ASCENDING)]),
            IndexModel([("assigned_at", DESCENDING)]),
            IndexModel([("file_id", ASCENDING)]),
            IndexModel([("created_at", DESCENDING)])
        ]
        await collection.create_indexes(indexes)

    async def create_withdrawal_indexes(self):
        """উইথড্রয়াল কালেকশনের ইনডেক্স"""
        collection = self.db.withdrawals
        indexes = [
            IndexModel([("user_id", ASCENDING)]),
            IndexModel([("status", ASCENDING)]),
            IndexModel([("created_at", DESCENDING)]),
            IndexModel([("processed_at", DESCENDING)]),
            IndexModel([("wd_id", ASCENDING)], unique=True)
        ]
        await collection.create_indexes(indexes)

    async def create_traffic_indexes(self):
        """ট্রাফিক কালেকশনের ইনডেক্স"""
        collection = self.db.traffic
        indexes = [
            IndexModel([("user_id", ASCENDING)]),
            IndexModel([("timestamp", DESCENDING)]),
            IndexModel([("action", ASCENDING)]),
            IndexModel([("service", ASCENDING)]),
            IndexModel([("country", ASCENDING)]),
            IndexModel([("timestamp", DESCENDING), ("user_id", ASCENDING)])
        ]
        await collection.create_indexes(indexes)

    async def create_referral_indexes(self):
        """রেফারেল কালেকশনের ইনডেক্স"""
        collection = self.db.referrals
        indexes = [
            IndexModel([("user_id", ASCENDING)]),
            IndexModel([("referred_user", ASCENDING)]),
            IndexModel([("status", ASCENDING)]),
            IndexModel([("created_at", DESCENDING)])
        ]
        await collection.create_indexes(indexes)

    async def create_support_indexes(self):
        """সাপোর্ট কালেকশনের ইনডেক্স"""
        collection = self.db.support
        indexes = [
            IndexModel([("user_id", ASCENDING)]),
            IndexModel([("status", ASCENDING)]),
            IndexModel([("created_at", DESCENDING)]),
            IndexModel([("updated_at", DESCENDING)])
        ]
        await collection.create_indexes(indexes)

    async def create_logs_indexes(self):
        """লগস কালেকশনের ইনডেক্স"""
        collection = self.db.logs
        indexes = [
            IndexModel([("user_id", ASCENDING)]),
            IndexModel([("admin_id", ASCENDING)]),
            IndexModel([("action", ASCENDING)]),
            IndexModel([("timestamp", DESCENDING)])
        ]
        await collection.create_indexes(indexes)

    async def create_transaction_indexes(self):
        """ট্রানজেকশন কালেকশনের ইনডেক্স"""
        collection = self.db.transactions
        indexes = [
            IndexModel([("user_id", ASCENDING)]),
            IndexModel([("type", ASCENDING)]),
            IndexModel([("created_at", DESCENDING)]),
            IndexModel([("user_id", ASCENDING), ("created_at", DESCENDING)])
        ]
        await collection.create_indexes(indexes)

    async def create_voltx_range_indexes(self):
        """ভলটক্স রেঞ্জ কালেকশনের ইনডেক্স"""
        collection = self.db.voltx_ranges
        indexes = [
            IndexModel([("range", ASCENDING)]),
            IndexModel([("country", ASCENDING)]),
            IndexModel([("service", ASCENDING)]),
            IndexModel([("country", ASCENDING), ("service", ASCENDING)])
        ]
        await collection.create_indexes(indexes)

    async def create_files_indexes(self):
        """ফাইলস কালেকশনের ইনডেক্স"""
        collection = self.db.files
        indexes = [
            IndexModel([("file_id", ASCENDING)], unique=True),
            IndexModel([("country", ASCENDING)]),
            IndexModel([("service", ASCENDING)]),
            IndexModel([("created_at", DESCENDING)])
        ]
        await collection.create_indexes(indexes)

    # ============================================
    # 🔍 Utility Functions
    # ============================================
    async def get_stats(self) -> Dict[str, Any]:
        """ডাটাবেস পরিসংখ্যান"""
        stats = {
            "connected": self.connected,
            "db_name": DB_NAME,
            "collections": await self.list_collections(),
            "collection_count": 0
        }
        
        # প্রতিটি কালেকশনের ডকুমেন্ট কাউন্ট
        for col_name in stats["collections"]:
            count = await self.db[col_name].count_documents({})
            stats[col_name] = count
            stats["collection_count"] += 1
        
        return stats

    async def clear_collection(self, name: str) -> int:
        """কালেকশনের সব ডকুমেন্ট ডিলিট"""
        if not self.db:
            raise RuntimeError("Database not connected!")
        result = await self.db[name].delete_many({})
        return result.deleted_count

    async def backup(self) -> Dict[str, Any]:
        """সম্পূর্ণ ডাটাবেস ব্যাকআপ"""
        backup_data = {
            "timestamp": datetime.utcnow().isoformat(),
            "db_name": DB_NAME,
            "collections": {}
        }
        
        for col_name in await self.list_collections():
            data = await self.db[col_name].find().to_list(None)
            backup_data["collections"][col_name] = data
        
        return backup_data

# ============================================
# 🌐 Global Database Instance
# ============================================
db = Database()

# ============================================
# 📦 Collection Shortcuts
# ============================================
async def users_col():
    return db.get_collection("users")

async def settings_col():
    return db.get_collection("settings")

async def services_col():
    return db.get_collection("services")

async def countries_col():
    return db.get_collection("countries")

async def inventory_col():
    return db.get_collection("inventory")

async def withdrawals_col():
    return db.get_collection("withdrawals")

async def traffic_col():
    return db.get_collection("traffic")

async def referrals_col():
    return db.get_collection("referrals")

async def support_col():
    return db.get_collection("support")

async def logs_col():
    return db.get_collection("logs")

async def transactions_col():
    return db.get_collection("transactions")

async def voltx_ranges_col():
    return db.get_collection("voltx_ranges")

async def files_col():
    return db.get_collection("files")

async def get_collection(name: str):
    return db.get_collection(name)

# ============================================
# 📊 Database Stats
# ============================================
async def get_db_stats():
    return await db.get_stats()
