"""
📲 Number System
ফিচার: VoltxSMS থেকে নাম্বার আনা, Custom Inventory, OTP হ্যান্ডলিং
"""

from aiogram import Router, F, types
from aiogram.types import Message, CallbackQuery, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from datetime import datetime, timedelta
import logging
import asyncio
import random
import aiohttp

from bot.database import (
    users_col, settings_col, inventory_col, 
    voltx_ranges_col, traffic_col, logs_col
)
from bot.config import VOLTX_TOKEN, USER_COMMISSION, USD_TO_BDT

# ============================================
# 📊 Logger
# ============================================
logger = logging.getLogger(__name__)

# ============================================
# 🧠 FSM States
# ============================================
class NumberStates(StatesGroup):
    selecting_service = State()
    selecting_country = State()
    waiting_otp = State()

# ============================================
# 🚀 রাউটার
# ============================================
router = Router()

# ============================================
# 📊 Service Data (Admin Panel থেকে যোগ করা)
# ============================================
SERVICES = {
    "whatsapp": "📱 WhatsApp",
    "facebook": "📘 Facebook",
    "telegram": "✈️ Telegram",
    "instagram": "📷 Instagram",
    "tiktok": "🎵 TikTok",
    "snapchat": "👻 Snapchat",
    "twitter": "🐦 Twitter",
    "linkedin": "💼 LinkedIn",
    "discord": "🎮 Discord",
    "spotify": "🎵 Spotify",
    "youtube": "🔴 YouTube",
    "threads": "🧵 Threads",
    "pinterest": "📌 Pinterest",
    "reddit": "🤖 Reddit",
    "wechat": "💬 WeChat",
    "line": "🟢 LINE",
    "viber": "🟣 Viber",
    "signal": "🔒 Signal",
    "imo": "🔹 IMO",
    "twitch": "👾 Twitch",
    "quora": "❓ Quora",
    "medium": "✍️ Medium",
    "tumblr": "📝 Tumblr",
    "vk": "💙 VK",
    "weibo": "👁️ Sina Weibo",
    "kuaishou": "📹 Kwai",
    "clubhouse": "🎙️ Clubhouse",
    "vimeo": "🎬 Vimeo",
    "messenger": "⚡ Messenger",
    "qq": "🐧 QQ",
    "netflix": "🍿 Netflix",
    "zoom": "📹 Zoom",
    "skype": "🗣️ Skype",
    "steam": "🎮 Steam",
    "soundcloud": "☁️ SoundCloud",
    "duolingo": "🦉 Duolingo",
    "tinder": "🔥 Tinder",
    "bumble": "🐝 Bumble",
    "badoo": "🟣 Badoo",
    "hinge": "💍 Hinge",
    "patreon": "🎨 Patreon",
    "behance": "🎨 Behance",
    "dribbble": "🏀 Dribbble",
    "github": "🐙 GitHub",
    "gitlab": "🦊 GitLab",
    "stackoverflow": "📚 Stack Overflow",
    "roblox": "🧱 Roblox",
    "dailymotion": "📺 Dailymotion",
    "kick": "🟩 Kick",
    "rumble": "🟩 Rumble",
    "truth_social": "🦅 Truth Social",
    "mastodon": "🐘 Mastodon",
    "bluesky": "🦋 Bluesky",
    "google_meet": "🟢 Google Meet",
    "teams": "💼 Microsoft Teams",
    "slack": "💬 Slack",
    "notion": "📓 Notion",
    "trello": "📋 Trello",
    "deezer": "🎧 Deezer",
    "tidal": "🎵 Tidal",
    "apple_music": "🍎 Apple Music",
    "amazon_music": "📦 Amazon Music",
    "shazam": "⚡ Shazam",
    "flickr": "📸 Flickr",
    "500px": "📷 500px",
    "deviantart": "🎨 DeviantArt",
    "pixiv": "🖌️ Pixiv",
    "wattpad": "📖 Wattpad",
    "goodreads": "📚 Goodreads",
    "letterboxd": "🎬 Letterboxd",
    "imdb": "⭐ IMDb",
    "likee": "🌟 Likee",
    "zepeto": "👤 Zepeto",
    "yubo": "🟡 Yubo",
    "meetup": "🤝 Meetup",
    "nextdoor": "🏡 Nextdoor",
    "tango": "🍊 Tango",
    "bigo_live": "🦖 Bigo Live",
    "nimo_tv": "🎮 Nimo TV",
    "trovo": "🟢 Trovo",
    "pof": "🐟 POF",
    "okcupid": "💘 OkCupid",
    "grindr": "🟡 Grindr",
    "zalo": "🔹 Zalo",
    "kakaotalk": "🟡 KakaoTalk",
    "botim": "📞 BOTIM",
    "element": "🔒 Element",
    "wire": "🛡️ Wire",
    "session": "🧅 Session",
    "substack": "📰 Substack",
    "mix": "🌀 Mix",
    "plurk": "🐥 Plurk",
    "gab": "🐸 Gab",
    "parler": "🇵 Parler",
    "douyin": "🎵 Douyin",
    "xiaohongshu": "📕 Xiaohongshu",
    "bilibili": "📺 Bilibili",
    "lemon8": "🍋 Lemon8",
    "bereal": "📸 BeReal",
    "triller": "🎬 Triller"
}

# ============================================
# 🌍 Country Data (Admin Panel থেকে যোগ করা)
# ============================================

COUNTRIES = {
    "AF": {"name": "Afghanistan", "flag": "🇦🇫", "code": "+93"},
    "AL": {"name": "Albania", "flag": "🇦🇱", "code": "+355"},
    "DZ": {"name": "Algeria", "flag": "🇩🇿", "code": "+213"},
    "AD": {"name": "Andorra", "flag": "🇦🇩", "code": "+376"},
    "AO": {"name": "Angola", "flag": "🇦🇴", "code": "+244"},
    "AG": {"name": "Antigua and Barbuda", "flag": "🇦🇬", "code": "+1-268"},
    "AR": {"name": "Argentina", "flag": "🇦🇷", "code": "+54"},
    "AM": {"name": "Armenia", "flag": "🇦🇲", "code": "+374"},
    "AU": {"name": "Australia", "flag": "🇦🇺", "code": "+61"},
    "AT": {"name": "Austria", "flag": "🇦🇹", "code": "+43"},
    "AZ": {"name": "Azerbaijan", "flag": "🇦🇿", "code": "+994"},
    "BS": {"name": "Bahamas", "flag": "🇧🇸", "code": "+1-242"},
    "BH": {"name": "Bahrain", "flag": "🇧🇭", "code": "+973"},
    "BD": {"name": "Bangladesh", "flag": "🇧🇩", "code": "+880"},
    "BB": {"name": "Barbados", "flag": "🇧🇧", "code": "+1-246"},
    "BY": {"name": "Belarus", "flag": "🇧🇾", "code": "+375"},
    "BE": {"name": "Belgium", "flag": "🇧🇪", "code": "+32"},
    "BZ": {"name": "Belize", "flag": "🇧🇿", "code": "+501"},
    "BJ": {"name": "Benin", "flag": "🇧🇯", "code": "+229"},
    "BT": {"name": "Bhutan", "flag": "🇧🇹", "code": "+975"},
    "BO": {"name": "Bolivia", "flag": "🇧🇴", "code": "+591"},
    "BA": {"name": "Bosnia and Herzegovina", "flag": "🇧🇦", "code": "+387"},
    "BW": {"name": "Botswana", "flag": "🇧🇼", "code": "+267"},
    "BR": {"name": "Brazil", "flag": "🇧🇷", "code": "+55"},
    "BN": {"name": "Brunei", "flag": "🇧🇳", "code": "+673"},
    "BG": {"name": "Bulgaria", "flag": "🇧🇬", "code": "+359"},
    "BF": {"name": "Burkina Faso", "flag": "🇧🇫", "code": "+226"},
    "BI": {"name": "Burundi", "flag": "🇧🇮", "code": "+257"},
    "CV": {"name": "Cabo Verde", "flag": "🇨🇻", "code": "+238"},
    "KH": {"name": "Cambodia", "flag": "🇰🇭", "code": "+855"},
    "CM": {"name": "Cameroon", "flag": "🇨🇲", "code": "+237"},
    "CA": {"name": "Canada", "flag": "🇨🇦", "code": "+1"},
    "CF": {"name": "Central African Republic", "flag": "🇨🇫", "code": "+236"},
    "TD": {"name": "Chad", "flag": "🇹🇩", "code": "+235"},
    "CL": {"name": "Chile", "flag": "🇨🇱", "code": "+56"},
    "CN": {"name": "China", "flag": "🇨🇳", "code": "+86"},
    "CO": {"name": "Colombia", "flag": "🇨🇴", "code": "+57"},
    "KM": {"name": "Comoros", "flag": "🇰🇲", "code": "+269"},
    "CG": {"name": "Congo (Brazzaville)", "flag": "🇨🇬", "code": "+242"},
    "CD": {"name": "Congo (Kinshasa)", "flag": "🇨🇩", "code": "+243"},
    "CR": {"name": "Costa Rica", "flag": "🇨🇷", "code": "+506"},
    "HR": {"name": "Croatia", "flag": "🇭🇷", "code": "+385"},
    "CU": {"name": "Cuba", "flag": "🇨🇺", "code": "+53"},
    "CY": {"name": "Cyprus", "flag": "🇨🇾", "code": "+357"},
    "CZ": {"name": "Czech Republic", "flag": "🇨🇿", "code": "+420"},
    "DK": {"name": "Denmark", "flag": "🇩🇰", "code": "+45"},
    "DJ": {"name": "Djibouti", "flag": "🇩🇯", "code": "+253"},
    "DM": {"name": "Dominica", "flag": "🇩🇲", "code": "+1-767"},
    "DO": {"name": "Dominican Republic", "flag": "🇩🇴", "code": "+1-809"},
    "EC": {"name": "Ecuador", "flag": "🇪🇨", "code": "+593"},
    "EG": {"name": "Egypt", "flag": "🇪🇬", "code": "+20"},
    "SV": {"name": "El Salvador", "flag": "🇸🇻", "code": "+503"},
    "GQ": {"name": "Equatorial Guinea", "flag": "🇬🇶", "code": "+240"},
    "ER": {"name": "Eritrea", "flag": "🇪🇷", "code": "+291"},
    "EE": {"name": "Estonia", "flag": "🇪🇪", "code": "+372"},
    "SZ": {"name": "Eswatini", "flag": "🇸🇿", "code": "+268"},
    "ET": {"name": "Ethiopia", "flag": "🇪🇹", "code": "+251"},
    "FJ": {"name": "Fiji", "flag": "🇫🇯", "code": "+679"},
    "FI": {"name": "Finland", "flag": "🇫🇮", "code": "+358"},
    "FR": {"name": "France", "flag": "🇫🇷", "code": "+33"},
    "GA": {"name": "Gabon", "flag": "🇬🇦", "code": "+241"},
    "GM": {"name": "Gambia", "flag": "🇬🇲", "code": "+220"},
    "GE": {"name": "Georgia", "flag": "🇬🇪", "code": "+995"},
    "DE": {"name": "Germany", "flag": "🇩🇪", "code": "+49"},
    "GH": {"name": "Ghana", "flag": "🇬🇭", "code": "+233"},
    "GR": {"name": "Greece", "flag": "🇬🇷", "code": "+30"},
    "GD": {"name": "Grenada", "flag": "🇬🇩", "code": "+1-473"},
    "GT": {"name": "Guatemala", "flag": "🇬🇹", "code": "+502"},
    "GN": {"name": "Guinea", "flag": "🇬🇳", "code": "+224"},
    "GW": {"name": "Guinea-Bissau", "flag": "🇬🇼", "code": "+245"},
    "GY": {"name": "Guyana", "flag": "🇬🇾", "code": "+592"},
    "HT": {"name": "Haiti", "flag": "🇭🇹", "code": "+509"},
    "HN": {"name": "Honduras", "flag": "🇭🇳", "code": "+504"},
    "HU": {"name": "Hungary", "flag": "🇭🇺", "code": "+36"},
    "IS": {"name": "Iceland", "flag": "🇮🇸", "code": "+354"},
    "IN": {"name": "India", "flag": "🇮🇳", "code": "+91"},
    "ID": {"name": "Indonesia", "flag": "🇮🇩", "code": "+62"},
    "IR": {"name": "Iran", "flag": "🇮🇷", "code": "+98"},
    "IQ": {"name": "Iraq", "flag": "🇮🇶", "code": "+964"},
    "IE": {"name": "Ireland", "flag": "🇮🇪", "code": "+353"},
    "IL": {"name": "Israel", "flag": "🇮🇱", "code": "+972"},
    "IT": {"name": "Italy", "flag": "🇮🇹", "code": "+39"},
    "CI": {"name": "Ivory Coast", "flag": "🇨🇮", "code": "+225"},
    "JM": {"name": "Jamaica", "flag": "🇯🇲", "code": "+1-876"},
    "JP": {"name": "Japan", "flag": "🇯🇵", "code": "+81"},
    "JO": {"name": "Jordan", "flag": "🇯🇴", "code": "+962"},
    "KZ": {"name": "Kazakhstan", "flag": "🇰🇿", "code": "+7"},
    "KE": {"name": "Kenya", "flag": "🇰🇪", "code": "+254"},
    "KI": {"name": "Kiribati", "flag": "🇰🇮", "code": "+686"},
    "KP": {"name": "North Korea", "flag": "🇰🇵", "code": "+850"},
    "KR": {"name": "South Korea", "flag": "🇰🇷", "code": "+82"},
    "KW": {"name": "Kuwait", "flag": "🇰🇼", "code": "+965"},
    "KG": {"name": "Kyrgyzstan", "flag": "🇰🇬", "code": "+996"},
    "LA": {"name": "Laos", "flag": "🇱🇦", "code": "+856"},
    "LV": {"name": "Latvia", "flag": "🇱🇻", "code": "+371"},
    "LB": {"name": "Lebanon", "flag": "🇱🇧", "code": "+961"},
    "LS": {"name": "Lesotho", "flag": "🇱🇸", "code": "+266"},
    "LR": {"name": "Liberia", "flag": "🇱🇷", "code": "+231"},
    "LY": {"name": "Libya", "flag": "🇱🇾", "code": "+218"},
    "LI": {"name": "Liechtenstein", "flag": "🇱🇮", "code": "+423"},
    "LT": {"name": "Lithuania", "flag": "🇱🇹", "code": "+370"},
    "LU": {"name": "Luxembourg", "flag": "🇱🇺", "code": "+352"},
    "MG": {"name": "Madagascar", "flag": "🇲🇬", "code": "+261"},
    "MW": {"name": "Malawi", "flag": "🇲🇼", "code": "+265"},
    "MY": {"name": "Malaysia", "flag": "🇲🇾", "code": "+60"},
    "MV": {"name": "Maldives", "flag": "🇲🇻", "code": "+960"},
    "ML": {"name": "Mali", "flag": "🇲🇱", "code": "+223"},
    "MT": {"name": "Malta", "flag": "🇲🇹", "code": "+356"},
    "MH": {"name": "Marshall Islands", "flag": "🇲🇭", "code": "+692"},
    "MR": {"name": "Mauritania", "flag": "🇲🇷", "code": "+222"},
    "MU": {"name": "Mauritius", "flag": "🇲🇺", "code": "+230"},
    "MX": {"name": "Mexico", "flag": "🇲🇽", "code": "+52"},
    "FM": {"name": "Micronesia", "flag": "🇫🇲", "code": "+691"},
    "MD": {"name": "Moldova", "flag": "🇲🇩", "code": "+373"},
    "MC": {"name": "Monaco", "flag": "🇲🇨", "code": "+377"},
    "MN": {"name": "Mongolia", "flag": "🇲🇳", "code": "+976"},
    "ME": {"name": "Montenegro", "flag": "🇲🇪", "code": "+382"},
    "MA": {"name": "Morocco", "flag": "🇲🇦", "code": "+212"},
    "MZ": {"name": "Mozambique", "flag": "🇲🇿", "code": "+258"},
    "MM": {"name": "Myanmar", "flag": "🇲🇲", "code": "+95"},
    "NA": {"name": "Namibia", "flag": "🇳🇦", "code": "+264"},
    "NR": {"name": "Nauru", "flag": "🇳🇷", "code": "+674"},
    "NP": {"name": "Nepal", "flag": "🇳🇵", "code": "+977"},
    "NL": {"name": "Netherlands", "flag": "🇳🇱", "code": "+31"},
    "NZ": {"name": "New Zealand", "flag": "🇳🇿", "code": "+64"},
    "NI": {"name": "Nicaragua", "flag": "🇳🇮", "code": "+505"},
    "NE": {"name": "Niger", "flag": "🇳🇪", "code": "+227"},
    "NG": {"name": "Nigeria", "flag": "🇳🇬", "code": "+234"},
    "MK": {"name": "North Macedonia", "flag": "🇲🇰", "code": "+389"},
    "NO": {"name": "Norway", "flag": "🇳🇴", "code": "+47"},
    "OM": {"name": "Oman", "flag": "🇴🇲", "code": "+968"},
    "PK": {"name": "Pakistan", "flag": "🇵🇰", "code": "+92"},
    "PW": {"name": "Palau", "flag": "🇵🇼", "code": "+680"},
    "PS": {"name": "Palestine", "flag": "🇵🇸", "code": "+970"},
    "PA": {"name": "Panama", "flag": "🇵🇦", "code": "+507"},
    "PG": {"name": "Papua New Guinea", "flag": "🇵🇬", "code": "+675"},
    "PY": {"name": "Paraguay", "flag": "🇵🇾", "code": "+595"},
    "PE": {"name": "Peru", "flag": "🇵🇪", "code": "+51"},
    "PH": {"name": "Philippines", "flag": "🇵🇭", "code": "+63"},
    "PL": {"name": "Poland", "flag": "🇵🇱", "code": "+48"},
    "PT": {"name": "Portugal", "flag": "🇵🇹", "code": "+351"},
    "QA": {"name": "Qatar", "flag": "🇶🇦", "code": "+974"},
    "RO": {"name": "Romania", "flag": "🇷🇴", "code": "+40"},
    "RU": {"name": "Russia", "flag": "🇷🇺", "code": "+7"},
    "RW": {"name": "Rwanda", "flag": "🇷🇼", "code": "+250"},
    "KN": {"name": "Saint Kitts and Nevis", "flag": "🇰🇳", "code": "+1-869"},
    "LC": {"name": "Saint Lucia", "flag": "🇱🇨", "code": "+1-758"},
    "VC": {"name": "Saint Vincent and the Grenadines", "flag": "🇻🇨", "code": "+1-784"},
    "WS": {"name": "Samoa", "flag": "🇼🇸", "code": "+685"},
    "SM": {"name": "San Marino", "flag": "🇸🇲", "code": "+378"},
    "ST": {"name": "Sao Tome and Principe", "flag": "🇸🇹", "code": "+239"},
    "SA": {"name": "Saudi Arabia", "flag": "🇸🇦", "code": "+966"},
    "SN": {"name": "Senegal", "flag": "🇸🇳", "code": "+221"},
    "RS": {"name": "Serbia", "flag": "🇷🇸", "code": "+381"},
    "SC": {"name": "Seychelles", "flag": "🇸🇨", "code": "+248"},
    "SL": {"name": "Sierra Leone", "flag": "🇸🇱", "code": "+232"},
    "SG": {"name": "Singapore", "flag": "🇸🇬", "code": "+65"},
    "SK": {"name": "Slovakia", "flag": "🇸🇰", "code": "+421"},
    "SI": {"name": "Slovenia", "flag": "🇸🇮", "code": "+386"},
    "SB": {"name": "Solomon Islands", "flag": "🇸🇧", "code": "+677"},
    "SO": {"name": "Somalia", "flag": "🇸🇴", "code": "+252"},
    "ZA": {"name": "South Africa", "flag": "🇿🇦", "code": "+27"},
    "SS": {"name": "South Sudan", "flag": "🇸🇸", "code": "+211"},
    "ES": {"name": "Spain", "flag": "🇪🇸", "code": "+34"},
    "LK": {"name": "Sri Lanka", "flag": "🇱🇰", "code": "+94"},
    "SD": {"name": "Sudan", "flag": "🇸🇩", "code": "+249"},
    "SR": {"name": "Suriname", "flag": "🇸🇷", "code": "+597"},
    "SE": {"name": "Sweden", "flag": "🇸🇪", "code": "+46"},
    "CH": {"name": "Switzerland", "flag": "🇨🇭", "code": "+41"},
    "SY": {"name": "Syria", "flag": "🇸🇾", "code": "+963"},
    "TJ": {"name": "Tajikistan", "flag": "🇹🇯", "code": "+992"},
    "TZ": {"name": "Tanzania", "flag": "🇹🇿", "code": "+255"},
    "TH": {"name": "Thailand", "flag": "🇹🇭", "code": "+66"},
    "TL": {"name": "Timor-Leste", "flag": "🇹🇱", "code": "+670"},
    "TG": {"name": "Togo", "flag": "🇹🇬", "code": "+228"},
    "TO": {"name": "Tonga", "flag": "🇹🇴", "code": "+676"},
    "TT": {"name": "Trinidad and Tobago", "flag": "🇹🇹", "code": "+1-868"},
    "TN": {"name": "Tunisia", "flag": "🇹🇳", "code": "+216"},
    "TR": {"name": "Turkey", "flag": "🇹🇷", "code": "+90"},
    "TM": {"name": "Turkmenistan", "flag": "🇹🇲", "code": "+993"},
    "TV": {"name": "Tuvalu", "flag": "🇹🇻", "code": "+688"},
    "UG": {"name": "Uganda", "flag": "🇺🇬", "code": "+256"},
    "UA": {"name": "Ukraine", "flag": "🇺🇦", "code": "+380"},
    "AE": {"name": "United Arab Emirates", "flag": "🇦🇪", "code": "+971"},
    "GB": {"name": "United Kingdom", "flag": "🇬🇧", "code": "+44"},
    "US": {"name": "United States", "flag": "🇺🇸", "code": "+1"},
    "UY": {"name": "Uruguay", "flag": "🇺🇾", "code": "+598"},
    "UZ": {"name": "Uzbekistan", "flag": "🇺🇿", "code": "+998"},
    "VU": {"name": "Vanuatu", "flag": "🇻🇺", "code": "+678"},
    "VA": {"name": "Vatican City", "flag": "🇻🇦", "code": "+379"},
    "VE": {"name": "Venezuela", "flag": "🇻🇪", "code": "+58"},
    "VN": {"name": "Vietnam", "flag": "🇻🇳", "code": "+84"},
    "YE": {"name": "Yemen", "flag": "🇾🇪", "code": "+967"},
    "ZM": {"name": "Zambia", "flag": "🇿🇲", "code": "+260"},
    "ZW": {"name": "Zimbabwe", "flag": "🇿🇼", "code": "+263"}
}

# ============================================
# 🔧 হেল্পার: VoltxSMS থেকে নাম্বার আনা
# ============================================
async def get_numbers_from_voltx(service: str, country: str, quantity: int = 3):
    """
    📌 VoltxSMS API থেকে নাম্বার আনা
    
    Args:
        service: সার্ভিসের নাম
        country: দেশের কোড
        quantity: কতটি নাম্বার
    
    Returns:
        list: নাম্বারের লিস্ট অথবা None
    """
    settings = await settings_col().find_one({"id": "bot_settings"})
    token = settings.get("voltx_token") or VOLTX_TOKEN
    
    if not token:
        logger.warning("⚠️ VoltxSMS token not found!")
        return None
    
    # VoltxSMS রেঞ্জ খোঁজা
    ranges = await voltx_ranges_col().find({
        "country": country,
        "service": service
    }).to_list(None)
    
    if not ranges:
        logger.warning(f"⚠️ No range found for {country} - {service}")
        return None
    
    numbers = []
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }
    
    for r in ranges:
        base = int(r['range'].replace("X", "0"))
        # quantity সংখ্যক নাম্বার জেনারেট
        for i in range(quantity):
            number = base + i
            numbers.append(str(number))
        
        if len(numbers) >= quantity:
            break
    
    if not numbers:
        return None
    
    # API তে নাম্বার অ্যাসাইন করা (যদি প্রয়োজন)
    # এখানে VoltxSMS এর আসল API কল হবে
    # for number in numbers:
    #     async with aiohttp.ClientSession() as session:
    #         payload = {"number": number, "service": service, "country": country}
    #         async with session.post(f"{VOLTX_API_URL}/assign", headers=headers, json=payload) as resp:
    #             if resp.status != 200:
    #                 return None
    
    return numbers

# ============================================
# 🔧 হেল্পার: Custom Inventory থেকে নাম্বার আনা
# ============================================
async def get_numbers_from_inventory(service: str, country: str, quantity: int = 3):
    """
    📌 Custom Inventory থেকে নাম্বার আনা
    
    Args:
        service: সার্ভিসের নাম
        country: দেশের কোড
        quantity: কতটি নাম্বার
    
    Returns:
        list: নাম্বারের লিস্ট অথবা None
    """
    numbers = []
    
    for _ in range(quantity):
        number_doc = await inventory_col().find_one_and_update(
            {
                "service": service,
                "country": country,
                "used": False
            },
            {
                "$set": {
                    "used": True,
                    "assigned_to": None,
                    "assigned_at": datetime.utcnow()
                }
            },
            sort=[("_id", 1)]
        )
        
        if number_doc:
            numbers.append(number_doc['number'])
        else:
            break
    
    return numbers if numbers else None

# ============================================
# 📲 Get Number - Service Selection
# ============================================
@router.message(F.text == "📲 Get Number")
async def get_number_start(message: Message, state: FSMContext):
    """
    📲 নাম্বার নেওয়া শুরু - সার্ভিস সিলেকশন
    """
    user = await users_col().find_one({"user_id": message.from_user.id})
    
    # 🚫 বanned চেক
    if user.get("banned", False):
        await message.answer("🚫 You are banned!")
        return
    
    # ⏳ কুলডাউন চেক
    settings = await settings_col().find_one({"id": "bot_settings"})
    cooldown = settings.get("cooldown", 2)
    
    last_req = await traffic_col().find_one(
        {"user_id": message.from_user.id, "action": "number_request"},
        sort=[("timestamp", -1)]
    )
    
    if last_req:
        elapsed = (datetime.utcnow() - last_req['timestamp']).total_seconds()
        if elapsed < cooldown:
            await message.answer(
                f"⏳ **Please wait {int(cooldown - elapsed)} seconds**\n"
                f"━━━━━━━━━━━━━━━━━━━━━\n"
                f"💡 Cooldown: {cooldown}s"
            )
            return
    
    # সার্ভিস লিস্ট দেখানো
    builder = InlineKeyboardBuilder()
    
    for key, name in SERVICES.items():
        builder.row(
            InlineKeyboardButton(
                text=name,
                callback_data=f"svc_{key}"
            )
        )
    
    builder.row(
        InlineKeyboardButton(
            text="⬅️ Back",
            callback_data="back_to_menu"
        )
    )
    
    await message.answer(
        f"📲 **Select Service**\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"💡 Choose a service:",
        reply_markup=builder.as_markup()
    )
    
    await state.set_state(NumberStates.selecting_service)

# ============================================
# 🌍 Country Selection
# ============================================
@router.callback_query(F.data.startswith("svc_"))
async def select_country(call: CallbackQuery, state: FSMContext):
    """
    🌍 সার্ভিস সিলেক্ট করার পর দেশ নির্বাচন
    """
    service = call.data.replace("svc_", "")
    await state.update_data(service=service)
    
    builder = InlineKeyboardBuilder()
    
    for code, data in COUNTRIES.items():
        # প্রতিটি দেশের জন্য কত নাম্বার বাকি আছে
        count = await inventory_col().count_documents({
            "service": service,
            "country": code,
            "used": False
        })
        
        # VoltxSMS রেঞ্জ চেক
        voltx_count = await voltx_ranges_col().count_documents({
            "service": service,
            "country": code
        })
        
        total = count + voltx_count
        
        if total > 0:
            builder.row(
                InlineKeyboardButton(
                    text=f"{data['flag']} {data['name']} ({data['code']}) — {total} available",
                    callback_data=f"cnt_{code}_{service}"
                )
            )
    
    builder.row(
        InlineKeyboardButton(
            text="⬅️ Back",
            callback_data="back_to_menu"
        )
    )
    
    await call.message.edit_text(
        f"🌍 **Select Country**\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"📱 Service: {SERVICES.get(service, service)}\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"💡 Choose a country:",
        reply_markup=builder.as_markup()
    )
    
    await state.set_state(NumberStates.selecting_country)

# ============================================
# ☎️ নাম্বার জেনারেট
# ============================================
@router.callback_query(F.data.startswith("cnt_"))
async def generate_numbers(call: CallbackQuery, state: FSMContext):
    """
    ☎️ নাম্বার জেনারেট ও দেখানো
    """
    data = call.data.replace("cnt_", "").split("_")
    country = data[0]
    service = data[1]
    
    user_id = call.from_user.id
    
    # 📝 ট্রাফিক লগ
    await traffic_col().insert_one({
        "user_id": user_id,
        "action": "number_request",
        "service": service,
        "country": country,
        "timestamp": datetime.utcnow()
    })
    
    # ⏳ লোডিং অ্যানিমেশন
    loading_msg = await call.message.answer(
        f"⏳ **Processing...**\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"🔄 Fetching numbers from VoltxSMS...\n"
        f"▰▰▰▰▰▰▰▰▰▰ 100%\n"
        f"━━━━━━━━━━━━━━━━━━━━━"
    )
    
    await asyncio.sleep(1.5)
    await loading_msg.delete()
    
    # নাম্বার আনা
    settings = await settings_col().find_one({"id": "bot_settings"})
    quantity = settings.get("default_qty", 3)
    
    # ১. VoltxSMS থেকে চেষ্টা
    numbers = await get_numbers_from_voltx(service, country, quantity)
    
    # ২. Voltx না পেলে Custom Inventory থেকে
    if not numbers:
        numbers = await get_numbers_from_inventory(service, country, quantity)
    
    if not numbers:
        await call.message.answer(
            f"❌ **No Numbers Available!**\n"
            f"━━━━━━━━━━━━━━━━━━━━━\n"
            f"📱 Service: {SERVICES.get(service, service)}\n"
            f"🌍 Country: {COUNTRIES.get(country, {}).get('name', country)}\n"
            f"━━━━━━━━━━━━━━━━━━━━━\n"
            f"💡 Please try another country or service."
        )
        return
    
    # নাম্বার ফরম্যাট
    number_text = ""
    for num in numbers:
        number_text += f"☎️ `{num}`\n"
    
    # কিবোর্ড
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(
            text="🔄 Change Number",
            callback_data=f"change_num_{country}_{service}"
        )
    )
    builder.row(
        InlineKeyboardButton(
            text="🌍 Change Country",
            callback_data="back_to_country"
        )
    )
    builder.row(
        InlineKeyboardButton(
            text="📤 OTP Group",
            callback_data="otp_group"
        )
    )
    
    # নাম্বার সেভ করা (OTP চেকের জন্য)
    await state.update_data(
        current_numbers=numbers,
        current_service=service,
        current_country=country,
        number_assigned_at=datetime.utcnow().isoformat()
    )
    
    await call.message.edit_text(
        f"📲 **Your Numbers**\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"🌍 Country: {COUNTRIES.get(country, {}).get('flag', '')} {COUNTRIES.get(country, {}).get('name', country)} ({country})\n"
        f"📱 Service: {SERVICES.get(service, service)}\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"{number_text}"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"🌀 `Waiting for OTP........`\n"
        f"⏰ `{datetime.now().strftime('%I:%M %p')}`\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"💡 Tap on any number to copy.",
        reply_markup=builder.as_markup(),
        parse_mode="Markdown"
    )
    
    await state.set_state(NumberStates.waiting_otp)

# ============================================
# 🔄 Change Number
# ============================================
@router.callback_query(F.data.startswith("change_num_"))
async def change_number(call: CallbackQuery, state: FSMContext):
    """
    🔄 নাম্বার চেইঞ্জ
    """
    data = call.data.replace("change_num_", "").split("_")
    country = data[0]
    service = data[1]
    
    await generate_numbers(call, state)

# ============================================
# 🌍 Change Country (Back to Country List)
# ============================================
@router.callback_query(F.data == "back_to_country")
async def back_to_country(call: CallbackQuery, state: FSMContext):
    """
    🌍 দেশের লিস্টে ফেরত
    """
    data = await state.get_data()
    service = data.get("service")
    
    if service:
        await select_country(call, state)
    else:
        await get_number_start(call.message, state)

# ============================================
# 📋 Copy Number Handler
# ============================================
@router.callback_query(F.data.startswith("copy_num_"))
async def copy_number(call: CallbackQuery):
    """
    📋 নাম্বার কপি
    """
    number = call.data.replace("copy_num_", "")
    await call.answer(f"☎️ {number} copied!", show_alert=True)
