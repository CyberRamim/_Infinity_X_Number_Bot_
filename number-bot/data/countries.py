"""
🌍 Countries Database
সব দেশের ফ্ল্যাগ, নাম, কোড
"""

COUNTRIES = {
    "BD": {"name": "Bangladesh", "flag": "🇧🇩", "code": "+880"},
    "US": {"name": "United States", "flag": "🇺🇸", "code": "+1"},
    "UK": {"name": "United Kingdom", "flag": "🇬🇧", "code": "+44"},
    "IN": {"name": "India", "flag": "🇮🇳", "code": "+91"},
    "PK": {"name": "Pakistan", "flag": "🇵🇰", "code": "+92"},
    "ZW": {"name": "Zimbabwe", "flag": "🇿🇼", "code": "+263"},
    "EG": {"name": "Egypt", "flag": "🇪🇬", "code": "+20"},
    "VE": {"name": "Venezuela", "flag": "🇻🇪", "code": "+58"},
    "CM": {"name": "Cameroon", "flag": "🇨🇲", "code": "+237"},
    "MZ": {"name": "Mozambique", "flag": "🇲🇿", "code": "+258"},
    "MM": {"name": "Myanmar", "flag": "🇲🇲", "code": "+95"},
    "LB": {"name": "Lebanon", "flag": "🇱🇧", "code": "+961"},
    "SD": {"name": "Sudan", "flag": "🇸🇩", "code": "+249"},
    "GH": {"name": "Ghana", "flag": "🇬🇭", "code": "+233"},
    "GW": {"name": "Guinea-Bissau", "flag": "🇬🇼", "code": "+245"},
    "NG": {"name": "Nigeria", "flag": "🇳🇬", "code": "+234"},
    "ZA": {"name": "South Africa", "flag": "🇿🇦", "code": "+27"},
    "KE": {"name": "Kenya", "flag": "🇰🇪", "code": "+254"},
    "TZ": {"name": "Tanzania", "flag": "🇹🇿", "code": "+255"},
    "UG": {"name": "Uganda", "flag": "🇺🇬", "code": "+256"},
    "RW": {"name": "Rwanda", "flag": "🇷🇼", "code": "+250"},
    "ET": {"name": "Ethiopia", "flag": "🇪🇹", "code": "+251"},
    "SO": {"name": "Somalia", "flag": "🇸🇴", "code": "+252"},
    "DJ": {"name": "Djibouti", "flag": "🇩🇯", "code": "+253"},
    "ER": {"name": "Eritrea", "flag": "🇪🇷", "code": "+291"},
    "SS": {"name": "South Sudan", "flag": "🇸🇸", "code": "+211"},
    "CF": {"name": "Central African Republic", "flag": "🇨🇫", "code": "+236"},
    "TD": {"name": "Chad", "flag": "🇹🇩", "code": "+235"},
    "NE": {"name": "Niger", "flag": "🇳🇪", "code": "+227"},
    "ML": {"name": "Mali", "flag": "🇲🇱", "code": "+223"},
    "BF": {"name": "Burkina Faso", "flag": "🇧🇫", "code": "+226"},
    "BJ": {"name": "Benin", "flag": "🇧🇯", "code": "+229"},
    "TG": {"name": "Togo", "flag": "🇹🇬", "code": "+228"},
    "CI": {"name": "Ivory Coast", "flag": "🇨🇮", "code": "+225"},
    "LR": {"name": "Liberia", "flag": "🇱🇷", "code": "+231"},
    "SL": {"name": "Sierra Leone", "flag": "🇸🇱", "code": "+232"},
    "GN": {"name": "Guinea", "flag": "🇬🇳", "code": "+224"},
    "GM": {"name": "Gambia", "flag": "🇬🇲", "code": "+220"},
    "SN": {"name": "Senegal", "flag": "🇸🇳", "code": "+221"},
    "MR": {"name": "Mauritania", "flag": "🇲🇷", "code": "+222"}
}

def get_country(country_code: str) -> dict:
    """কান্ট্রি ডেটা পাওয়া"""
    return COUNTRIES.get(country_code, {"name": "Unknown", "flag": "🏳️", "code": "+0"})

def get_country_flag(country_code: str) -> str:
    """কান্ট্রি ফ্ল্যাগ পাওয়া"""
    return get_country(country_code).get("flag", "🏳️")

def get_country_name(country_code: str) -> str:
    """কান্ট্রি নাম পাওয়া"""
    return get_country(country_code).get("name", "Unknown")
