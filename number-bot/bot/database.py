from motor.motor_asyncio import AsyncIOMotorClient
from pymongo.errors import ConnectionFailure
import logging
from bot.config import MONGO_URI, DB_NAME

logger = logging.getLogger(__name__)

class Database:
    def __init__(self):
        self.client = None
        self.db = None
        self.connected = False

    async def connect(self):
        try:
            self.client = AsyncIOMotorClient(MONGO_URI)
            self.db = self.client[DB_NAME]
            await self.client.admin.command('ping')
            self.connected = True
            logger.info("✅ Connected to MongoDB!")
            await self.create_indexes()
        except ConnectionFailure as e:
            logger.error(f"❌ MongoDB connection failed: {e}")
            self.connected = False
            raise e

    async def create_indexes(self):
        try:
            await self.db.users.create_index("user_id", unique=True)
            await self.db.users.create_index("username")
            await self.db.settings.create_index("id", unique=True)
            await self.db.traffic.create_index("timestamp")
            await self.db.traffic.create_index("user_id")
            await self.db.inventory.create_index("number", unique=True)
            await self.db.inventory.create_index("country")
            await self.db.inventory.create_index("service")
            await self.db.inventory.create_index("used")
            await self.db.transactions.create_index("user_id")
            await self.db.transactions.create_index("created_at")
            logger.info("✅ Database indexes created!")
        except Exception as e:
            logger.error(f"❌ Index creation failed: {e}")

    async def disconnect(self):
        if self.client:
            self.client.close()
            self.connected = False
            logger.info("🔌 Disconnected from MongoDB")

    def get_collection(self, name):
        return self.db[name]

db = Database()

# ============================================
# 📦 সব Collection Functions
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

async def voltx_ranges_col():
    return db.get_collection("voltx_ranges")

async def files_col():
    return db.get_collection("files")

# ✅ এই লাইনটা যোগ করলাম (যেটা Error দিচ্ছিল)
async def transactions_col():
    return db.get_collection("transactions")
