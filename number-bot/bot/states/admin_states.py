"""
🧠 Admin FSM States
ফিচার: অ্যাডমিন প্যানেলের সব স্টেট
"""

from aiogram.fsm.state import State, StatesGroup

# ============================================
# 👑 Admin States
# ============================================

class AdminStates(StatesGroup):
    """
    👑 অ্যাডমিন প্যানেলের সব স্টেট
    """
    
    # 👥 ইউজার ম্যানেজমেন্ট
    searching_user = State()
    adding_balance = State()
    cutting_balance = State()
    
    # 📱 সার্ভিস ম্যানেজমেন্ট
    adding_service = State()
    editing_service = State()
    
    # 🌍 কান্ট্রি ম্যানেজমেন্ট
    adding_country = State()
    editing_country = State()
    
    # 📁 ইনভেন্টরি ম্যানেজমেন্ট
    uploading_inventory = State()
    selecting_country = State()
    selecting_service = State()
    
    # 📊 VoltxSMS রেঞ্জ
    adding_voltx_range = State()
    
    # 🌐 প্রোভাইডার
    updating_voltx = State()
    updating_ivsms = State()
    
    # 📢 ব্রডকাস্ট
    broadcasting = State()
    broadcast_confirm = State()
    
    # 📢 ফোর্স জয়েন
    adding_channel = State()
    
    # 👑 অ্যাডমিন ম্যানেজমেন্ট
    adding_admin = State()
    
    # ⚙️ সিস্টেম কন্ট্রোল
    editing_cooldown = State()
    editing_quantity = State()
    editing_withdraw = State()
    editing_reward = State()
    
    # 📝 মেসেজ ম্যানেজমেন্ট
    editing_message = State()
    
    # 💸 উইথড্র
    withdraw_method = State()
    withdraw_account = State()

# ============================================
# 🧠 User States
# ============================================

class UserStates(StatesGroup):
    """
    🧠 ইউজার সাইডের স্টেট
    """
    
    # 📲 নাম্বার সিস্টেম
    selecting_service = State()
    selecting_country = State()
    waiting_otp = State()
    
    # 🆘 সাপোর্ট
    support_message = State()
    
    # 💸 উইথড্র
    withdraw_method = State()
    withdraw_account = State()
    
    # 🔐 2FA
    twofa_key = State()
