import pymongo
from pymongo import MongoClient
import logging
from datetime import datetime, timezone
import sys

# Import configurations
from config import (
    MONGODB_URI,
    DATABASE_NAME,
    USERS_COLLECTION,
    WITHDRAWS_COLLECTION,
    SETTINGS_COLLECTION,
    SERVICES_COLLECTION,
    COUNTRIES_COLLECTION,
    RANGES_COLLECTION,
    OTP_LOGS_COLLECTION,
    OTP_RATE
)

logger = logging.getLogger("InfinityXBotDB")

# ====================================================
# MONGO DB CLIENT INITIALIZATION
# ====================================================
try:
    # Set up Client with Timeout for fast failure detection
    client = MongoClient(MONGODB_URI, serverSelectionTimeoutMS=5000)
    # Test Connection
    client.admin.command('ping')
    db = client[DATABASE_NAME]
    logger.info(f"✅ Successfully connected to MongoDB Database: [{DATABASE_NAME}]")
except Exception as e:
    logger.critical(f"❌ Failed to connect to MongoDB: {e}")
    sys.exit(1)

# Collections References
users_col = db[USERS_COLLECTION]
withdraws_col = db[WITHDRAWS_COLLECTION]
settings_col = db[SETTINGS_COLLECTION]
services_col = db[SERVICES_COLLECTION]
countries_col = db[COUNTRIES_COLLECTION]
ranges_col = db[RANGES_COLLECTION]
otp_logs_col = db[OTP_LOGS_COLLECTION]

# ====================================================
# USER DATABASE LOGIC ENGINE
# ====================================================

def get_user(user_id: int, username: str = "", first_name: str = "") -> dict:
    """Fetch user document from MongoDB or create a new profile if not exists."""
    user = users_col.find_one({"user_id": user_id})
    if not user:
        user = {
            "user_id": user_id,
            "username": username or "",
            "first_name": first_name or "User",
            "balance": 0.0,
            "total_otp": 0,
            "total_earned": 0.0,
            "joined_channel": False,
            "created_at": datetime.now(timezone.utc),
            "last_active": datetime.now(timezone.utc),
            "status": "active"  # active, banned
        }
        users_col.insert_one(user)
        logger.info(f"🆕 Registered new user in Database: {user_id} ({first_name})")
    else:
        # Update user active status and username/name if changed
        update_data = {"last_active": datetime.now(timezone.utc)}
        if username and user.get("username") != username:
            update_data["username"] = username
        if first_name and user.get("first_name") != first_name:
            update_data["first_name"] = first_name
        users_col.update_one({"user_id": user_id}, {"$set": update_data})
    return user


def set_user_joined(user_id: int, status: bool = True):
    """Set forced channel subscription status."""
    users_col.update_one(
        {"user_id": user_id},
        {"$set": {"joined_channel": status, "last_active": datetime.now(timezone.utc)}}
    )


def add_otp_earning(user_id: int, rate: float = OTP_RATE) -> bool:
    """Add earnings to user account upon successful OTP verification."""
    result = users_col.update_one(
        {"user_id": user_id},
        {
            "$inc": {
                "balance": rate,
                "total_earned": rate,
                "total_otp": 1
            },
            "$set": {
                "last_active": datetime.now(timezone.utc)
            }
        }
    )
    return result.modified_count > 0


def dedupt_user_balance(user_id: int, amount: float) -> bool:
    """Deduct balance upon successful withdrawal request."""
    user = get_user(user_id)
    if user["balance"] >= amount:
        users_col.update_one(
            {"user_id": user_id},
            {"$inc": {"balance": -amount}}
        )
        return True
    return False


def get_user_stats(user_id: int) -> dict:
    """Retrieve detailed stats of a user."""
    user = get_user(user_id)
    return {
        "balance": round(user.get("balance", 0.0), 2),
        "total_otp": user.get("total_otp", 0),
        "total_earned": round(user.get("total_earned", 0.0), 2),
        "joined_channel": user.get("joined_channel", False)
    }

# ====================================================
# WITHDRAWAL REQUESTS DATABASE LOGIC
# ====================================================

def create_withdraw_request(user_id: int, amount: float, method: str, account_number: str) -> str:
    """Create a pending withdrawal request in database."""
    withdraw_doc = {
        "user_id": user_id,
        "amount": amount,
        "method": method,  # bKash, Nagad, Rocket, TRX
        "account_number": account_number,
        "status": "pending",  # pending, approved, rejected
        "created_at": datetime.now(timezone.utc)
    }
    result = withdraws_col.insert_one(withdraw_doc)
    return str(result.inserted_id)


def update_withdraw_status(withdraw_id: str, status: str, admin_id: int) -> dict:
    """Approve or reject a withdraw request."""
    from bson.objectid import ObjectId
    withdraw = withdraws_col.find_one({"_id": ObjectId(withdraw_id)})
    if withdraw and withdraw["status"] == "pending":
        withdraws_col.update_one(
            {"_id": ObjectId(withdraw_id)},
            {"$set": {
                "status": status,
                "processed_by": admin_id,
                "processed_at": datetime.now(timezone.utc)
            }}
        )
        # Refund if rejected
        if status == "rejected":
            users_col.update_one(
                {"user_id": withdraw["user_id"]},
                {"$inc": {"balance": withdraw["amount"]}}
            )
        return withdraw
    return None

# ====================================================
# DYNAMIC TRAFFIC & DYNAMIC COUNTRY/SERVICE CACHING
# ====================================================

def record_otp_transaction(user_id: int, country_code: str, country_name: str, service_name: str, phone_number: str, otp_code: str):
    """Log individual OTP transaction for traffic monitoring & user stats."""
    log_doc = {
        "user_id": user_id,
        "country_code": country_code,
        "country_name": country_name,
        "service_name": service_name,
        "phone_number": phone_number,
        "otp_code": otp_code,
        "timestamp": datetime.now(timezone.utc)
    }
    otp_logs_col.insert_one(log_doc)
    
    # Increment Country Traffic Counter for Dynamic Auto Ranking
    countries_col.update_one(
        {"country_code": country_code},
        {
            "$inc": {"success_otp_count": 1},
            "$set": {
                "country_name": country_name,
                "last_updated": datetime.now(timezone.utc)
            }
        },
        upsert=True
    )


def get_top_ranked_countries() -> list:
    """Fetch countries dynamically ranked by highest OTP success rate / traffic."""
    top_countries = list(countries_col.find({"status": {"$ne": "disabled"}}).sort("success_otp_count", pymongo.DESCENDING).limit(20))
    return top_countries

# ====================================================
# GLOBAL BOT SETTINGS DATABASE ENGINE
# ====================================================

def get_setting(key: str, default_val=None):
    """Retrieve dynamic bot settings."""
    setting = settings_col.find_one({"key": key})
    if setting:
        return setting.get("value")
    return default_val


def set_setting(key: str, value):
    """Update or insert dynamic bot settings."""
    settings_col.update_one(
        {"key": key},
        {"$set": {"key": key, "value": value, "updated_at": datetime.now(timezone.utc)}},
        upsert=True
    )

# Get System Stats for Admin Panel
def get_global_stats() -> dict:
    """Get total stats of the bot for Admin Panel."""
    total_users = users_col.count_documents({})
    total_otp_delivered = otp_logs_col.count_documents({})
    pending_withdraws = withdraws_col.count_documents({"status": "pending"})
    
    # Total Payout Calculation
    pipeline = [{"$match": {"status": "approved"}}, {"$group": {"_id": None, "total": {"$sum": "$amount"}}}]
    payout_res = list(withdraws_col.aggregate(pipeline))
    total_payout = payout_res[0]["total"] if payout_res else 0.0

    return {
        "total_users": total_users,
        "total_otp": total_otp_delivered,
        "pending_withdraws": pending_withdraws,
        "total_payout": round(total_payout, 2)
    }

# ====================================================
# END OF DATABASE.PY FILE
# 🦄 Infinity X Number Bot Database Logic Loaded
# ====================================================
