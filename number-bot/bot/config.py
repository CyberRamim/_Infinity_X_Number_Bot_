import os
from dotenv import load_dotenv

# ============================================
# 🔧 Load Environment Variables
# ============================================
load_dotenv()

# ============================================
# 🤖 Bot Configuration
# ============================================
BOT_TOKEN = os.getenv("BOT_TOKEN")
BOT_USERNAME = os.getenv("BOT_USERNAME")
OWNER_ID = int(os.getenv("OWNER_ID", 0))

# ============================================
# 🗄️ Database Configuration
# ============================================
MONGO_URI = os.getenv("MONGO_URI")
DB_NAME = os.getenv("DB_NAME", "number_bot")

# ============================================
# 🌐 Provider Configuration
# ============================================
VOLTX_TOKEN = os.getenv("VOLTX_TOKEN")
IVSMS_URL = os.getenv("IVSMS_URL")

# ============================================
# 📊 Logging
# ============================================
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")

# ============================================
# 💰 Currency Settings (Admin Panel থেকে পরিবর্তনযোগ্য)
# ============================================
USD_TO_BDT = 120
USER_COMMISSION = 0.40
MIN_WITHDRAW = 0.50

# ============================================
# ✅ Configuration Check
# ============================================
if not BOT_TOKEN:
    raise ValueError("❌ BOT_TOKEN is not set in .env file!")
if not MONGO_URI:
    raise ValueError("❌ MONGO_URI is not set in .env file!")
if not OWNER_ID:
    raise ValueError("❌ OWNER_ID is not set in .env file!")
