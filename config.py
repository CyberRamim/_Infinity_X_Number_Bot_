import os

# ==============================================================================
# TELEGRAM BOT CREDENTIALS & IDENTIFIERS
# ==============================================================================
BOT_TOKEN = os.getenv(
    "BOT_TOKEN", 
    "8845004776:AAFGjffwFxarzx1hG3TBObJCRzFWNSQU9fw"
)

BOT_USERNAME = "@Infinity_X_Number_Bot"

OWNER_ID = int(os.getenv("OWNER_ID", "5124171378"))

ADMIN_IDS = [
    OWNER_ID,
]


# ==============================================================================
# DATABASE CONFIGURATION (MongoDB Atlas Cloud)
# ==============================================================================
MONGO_URI = os.getenv(
    "MONGO_URI",
    "mongodb+srv://ramimislam2006_db_user:7JTBey7qesc87pRT@cluster0.c9gi4hm.mongodb.net/?appName=Cluster0"
)

DB_NAME = "infinity_x_bot_db"


# ==============================================================================
# VOLTXSMS API INTEGRATION CONFIGURATION
# ==============================================================================
DEFAULT_VOLTX_TOKEN = os.getenv(
    "VOLTX_TOKEN",
    "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJhy2NvdW50X3JvbGuiOiJkaWFsZXJIYXJlbWFpbnJhbWltaXNsYW0MDA2QGdtYWlsLmNvbmVsImV4cCI6MTc4NzkzNTI0NywiZmFtRzSI6IJBTUINLiwiaWF0IjoxNzg3OTI4MDQ3LCJsYXN0X25hbWUiOiJYliwic2klamoiTTRSWFNOMDhHQ0QiLCJ1YWQiOiJNNFJU00wOEdDRCJ9.8Hgb6NdCE7S1ktdBTHZWeUDC8GiEdmRE3hBu8JPeBuc"
)

VOLTX_BASE_URL = "https://voltxsms.com/api"


# ==============================================================================
# SYSTEM DEFAULT PARAMETERS & CONVERSIONS
# ==============================================================================
DEFAULT_USD_TO_BDT = 120.0        # Currency Rate: $1 USD = 120 BDT
DEFAULT_JOINING_BONUS = 0.02      # Dynamic Joining Bonus ($0.02)
OTP_EXPIRE_TIME_SECONDS = 1800    # VoltxSMS Number Lifetime: 30 Minutes
TIMER_REFRESH_INTERVAL = 5        # Live UI Refresh Interval: 5 Seconds
MAX_RANGES_PER_COUNTRY = 10       # Multi-Range Failover Cap: Max 10 Ranges


# ==============================================================================
# DEFAULT CHANNEL & GROUP LINKS
# ==============================================================================
DEFAULT_MAIN_CHANNEL = "https://t.me/YourChannel"
DEFAULT_FORCE_JOIN_CHANNEL = "@YourChannel"
