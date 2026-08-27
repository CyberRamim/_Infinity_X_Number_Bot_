"""
📱 Services Database
সব সার্ভিসের ডেটা
"""

SERVICES = {
    "whatsapp": {
        "name": "WhatsApp",
        "emoji": "📱",
        "active": True
    },
    "facebook": {
        "name": "Facebook",
        "emoji": "📘",
        "active": True
    },
    "telegram": {
        "name": "Telegram",
        "emoji": "✈️",
        "active": True
    },
    "instagram": {
        "name": "Instagram",
        "emoji": "📷",
        "active": True
    },
    "tiktok": {
        "name": "TikTok",
        "emoji": "🎵",
        "active": True
    },
    "snapchat": {
        "name": "Snapchat",
        "emoji": "👻",
        "active": True
    },
    "twitter": {
        "name": "Twitter",
        "emoji": "🐦",
        "active": True
    },
    "linkedin": {
        "name": "LinkedIn",
        "emoji": "💼",
        "active": True
    },
    "discord": {
        "name": "Discord",
        "emoji": "🎮",
        "active": True
    },
    "spotify": {
        "name": "Spotify",
        "emoji": "🎵",
        "active": True
    },
    "youtube": {
        "name": "YouTube",
        "emoji": "▶️",
        "active": True
    },
    "google": {
        "name": "Google",
        "emoji": "🔍",
        "active": True
    },
    "microsoft": {
        "name": "Microsoft",
        "emoji": "💻",
        "active": True
    },
    "apple": {
        "name": "Apple",
        "emoji": "🍎",
        "active": True
    },
    "amazon": {
        "name": "Amazon",
        "emoji": "🛒",
        "active": True
    },
    "netflix": {
        "name": "Netflix",
        "emoji": "🎬",
        "active": True
    },
    "uber": {
        "name": "Uber",
        "emoji": "🚗",
        "active": True
    },
    "paypal": {
        "name": "PayPal",
        "emoji": "💳",
        "active": True
    },
    "coinbase": {
        "name": "Coinbase",
        "emoji": "🪙",
        "active": True
    },
    "binance": {
        "name": "Binance",
        "emoji": "📊",
        "active": True
    }
}

def get_service(service_key: str) -> dict:
    """সার্ভিস ডেটা পাওয়া"""
    return SERVICES.get(service_key, {"name": "Unknown", "emoji": "❓", "active": False})

def get_service_name(service_key: str) -> str:
    """সার্ভিস নাম পাওয়া"""
    return get_service(service_key).get("name", "Unknown")

def get_service_emoji(service_key: str) -> str:
    """সার্ভিস ইমোজি পাওয়া"""
    return get_service(service_key).get("emoji", "❓")

def get_active_services() -> list:
    """সক্রিয় সার্ভিসের লিস্ট"""
    return [key for key, svc in SERVICES.items() if svc.get("active", True)]
