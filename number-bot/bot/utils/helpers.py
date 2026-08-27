"""
🛠 Helper Functions
ফিচার: ইউটিলিটি ফাংশন
"""

from datetime import datetime, timedelta
import random
import string

# ============================================
# 📅 Time Helpers
# ============================================

def format_time(seconds: int) -> str:
    """
    ⏱ সেকেন্ডকে মিনিট:সেকেন্ড ফরম্যাটে কনভার্ট
    """
    mins = int(seconds // 60)
    secs = int(seconds % 60)
    return f"{mins:02d}:{secs:02d}"

def get_expiry_time(minutes: int = 30) -> datetime:
    """
    ⏳ এক্সপাইরি টাইম ক্যালকুলেট
    """
    return datetime.utcnow() + timedelta(minutes=minutes)

# ============================================
# 🔤 String Helpers
# ============================================

def mask_number(number: str, show_first: int = 4, show_last: int = 2) -> str:
    """
    🔒 নাম্বার মাস্ক করা
    Example: +8801750000000 → +88017⭐⭐⭐⭐⭐00
    """
    if len(number) <= show_first + show_last:
        return number
    
    first = number[:show_first]
    last = number[-show_last:]
    middle = "⭐" * (len(number) - show_first - show_last)
    
    return f"{first}{middle}{last}"

def generate_referral_code() -> str:
    """
    🎁 রেফারেল কোড জেনারেট
    """
    return ''.join(random.choices(string.ascii_uppercase + string.digits, k=8))

# ============================================
# 💰 Currency Helpers
# ============================================

def usd_to_bdt(usd: float, rate: int = 120) -> float:
    """
    💵 USD to BDT
    """
    return usd * rate

def bdt_to_usd(bdt: float, rate: int = 120) -> float:
    """
    🇧🇩 BDT to USD
    """
    return bdt / rate

def format_currency(usd: float, rate: int = 120) -> str:
    """
    💰 USD + BDT ফরম্যাট
    """
    bdt = usd_to_bdt(usd, rate)
    return f"${usd:.2f} ({bdt:.0f} TK)"

# ============================================
# 📊 Stats Helpers
# ============================================

def calculate_percentage(part: int, total: int) -> float:
    """
    📊 শতাংশ ক্যালকুলেট
    """
    if total == 0:
        return 0.0
    return (part / total) * 100
