from motor.motor_asyncio import AsyncIOMotorClient
from pymongo.errors import ConnectionFailure
import logging
from bot.config import MONGO_URI, DB_NAME

# ============================================
# 📊 Logger Setup
# ============================================
logger = logging.getLogger(__name__)

# ============================================
# 🗄️ Database Connection
# ============================================
class Database:
    def __init__(self):
        self.client = None
        self.db = None
        self.connected = False

    async def connect(self):
        """MongoDB তে কানেক্ট করা"""
        try:
            self.client = AsyncIOMotorClient(MONGO_URI)
            self.db = self.client[DB_NAME]
            
            # কানেকশন টেস্ট
            await self.client.admin.command('ping')
            self.connected = True
            logger.info("✅ Connected to MongoDB successfully!")
            
            # ইন্ডেক্স তৈরি
            await self.create_indexes()
            
        except ConnectionFailure as e:
            logger.error(f"❌ MongoDB connection failed: {e}")
            self.connected = False
            raise e

    async def create_indexes(self):
        """ডাটাবেস ইন্ডেক্স তৈরি"""
        try:
            # Users collection
            await self.db.users.create_index("user_id", unique=True)
            await self.db.users.create_index("username")
            
            # Settings collection
            await self.db.settings.create_index("id", unique=True)
            
            # Traffic collection
            await self.db.traffic.create_index("timestamp")
            await self.db.traffic.create_index("user_id")
            
            # Withdrawals collection
            await self.db.withdrawals.create_index("user_id")
            await self.db.withdrawals.create_index("status")
            
            # Inventory collection
            await self.db.inventory.create_index("number", unique=True)
            await self.db.inventory.create_index("country")
            await self.db.inventory.create_index("service")
            await self.db.inventory.create_index("used")
            
            logger.info("✅ Database indexes created successfully!")
            
        except Exception as e:
            logger.error(f"❌ Index creation failed: {e}")

    async def disconnect(self):
        """MongoDB থেকে ডিসকানেক্ট"""
        if self.client:
            self.client.close()
            self.connected = False
            logger.info("🔌 Disconnected from MongoDB")

    def get_collection(self, name):
        """কোনো কালেকশন পাওয়া"""
        return self.db[name]

# ============================================
# 🌐 Global Database Instance
# ============================================
db = Database()

# ============================================
# 📦 Collection Shortcuts
# ============================================
async def get_collection(name):
    return db.get_collection(name)

# Users
async def users_col():
    return db.get_collection("users")

# Settings
async def settings_col():
    return db.get_collection("settings")

# Services
async def services_col():
    return db.get_collection("services")

# Countries
async def countries_col():
    return db.get_collection("countries")

# Inventory
async def inventory_col():
    return db.get_collection("inventory")

# Withdrawals
async def withdrawals_col():
    return db.get_collection("withdrawals")

# Traffic
async def traffic_col():
    return db.get_collection("traffic")

# Referrals
async def referrals_col():
    return db.get_collection("referrals")

# Support Tickets
async def support_col():
    return db.get_collection("support")

# Logs
async def logs_col():
    return db.get_collection("logs")

# Voltx Ranges
async def voltx_ranges_col():
    return db.get_collection("voltx_ranges")

# Files
async def files_col():
    return db.get_collection("files")
