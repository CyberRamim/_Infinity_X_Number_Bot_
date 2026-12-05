import requests
import time
import json
import random
import sqlite3
import os
import re
import html
import threading
import firebase_admin
from firebase_admin import credentials, firestore
from http.server import HTTPServer, BaseHTTPRequestHandler

# ══════════════════════════════════════════════════════
#  𝗜𝗻𝗳𝗶𝗻𝗶𝘁𝘆 ✘ 𝗡𝘂𝗺𝗯𝗲𝗿 𝗕𝗼𝘁 — CONFIGURATION
# ══════════════════════════════════════════════════════
BOT_TOKEN = "8845004776:AAF0L_YknjkXtZzA-3kIaW67gGQWAbxiy1w"
ADMIN_ID = 5124171378
BASE_URL = f"https://api.telegram.org/bot{BOT_TOKEN}/"
BOT_USERNAME = ""

# 2oo9 API
API_2OO9_BASE = "https://api.2oo9.cloud/MXS47FLFX0U/tnevs/@public/api"
API_2OO9_KEY_DEFAULT = "MKO4SK0FZOS"

# V4SMS API & Radar Feed
API_V4_BASE = "https://hashinur.site/v1.php"
API_V4_KEY_DEFAULT = "v4u_e4be878bc87adb0c800f7f13742ba086ed03a36020d191f7"
RADAR_FEED_URL = "https://hashinur.site/radar_feed"
RADAR_COOKIE_DEFAULT = ""

# Global states
current_db_mode = "sqlite"
db_firebase = None
waiting_for_firebase = False
user_states = {}

# User & Cooldown States
user_cache = {}
user_active_sessions = {}   # {"number": user_id}
user_cooldowns = {}

# Voltx Auto System States
voltx_auto_mode = True
voltx_keys = [API_2OO9_KEY_DEFAULT]

# V4 SMS Auto System States
v4_auto_mode = True
v4_keys = [API_V4_KEY_DEFAULT]
v4_cookie = RADAR_COOKIE_DEFAULT
v4_radar_since = 0
v4_active_requests = {}     # {str(request_id): {"user_id": uid, "number": num, "service": srv, "created_at": ts, "expires_at": ts}}
v4_dynamic_data = {}        # {service: {"emoji": emoji, "ranges": {range_str: {"last_seen": ts, "hits": count}}}}

force_join_status = False
force_join_channels = []

# OTP Forwarding States
otp_forward_groups = []
otp_button_link = "https://t.me/your_default_bot"
recent_success_otps = set()
global_forwarded_sigs = set()
group_sent_otps = set()

voltx_dynamic_data = {}
recent_traffic = []
daily_stats = {"date": "", "numbers": 0, "otps": 0}
daily_user_otps = {"date": "", "users": {}}

# ── Countdown Tracker: {msg_key: (chat_id, msg_id, expire_time, number_list, sid_short, country_line, provider, c_code)} ──
active_number_countdowns = {}

# Caching Variables
cached_services_kb = {"voltx": None, "v4": None}
cached_countries_kb = {"voltx": {}, "v4": {}}
cached_leaderboard_text = ""

# ══════════════════════════════════════════════════════
#  STYLISH FONTS & UNICODE EMOJI PALETTE
# ══════════════════════════════════════════════════════

# Bold Mathematical font map (A-Z, a-z, 0-9)
_BOLD_MAP = {
    'A':'𝗔','B':'𝗕','C':'𝗖','D':'𝗗','E':'𝗘','F':'𝗙','G':'𝗚','H':'𝗛','I':'𝗜','J':'𝗝',
    'K':'𝗞','L':'𝗟','M':'𝗠','N':'𝗡','O':'𝗢','P':'𝗣','Q':'𝗤','R':'𝗥','S':'𝗦','T':'𝗧',
    'U':'𝗨','V':'𝗩','W':'𝗪','X':'𝗫','Y':'𝗬','Z':'𝗭',
    'a':'𝗮','b':'𝗯','c':'𝗰','d':'𝗱','e':'𝗲','f':'𝗳','g':'𝗴','h':'𝗵','i':'𝗶','j':'𝗷',
    'k':'𝗸','l':'𝗹','m':'𝗺','n':'𝗻','o':'𝗼','p':'𝗽','q':'𝗾','r':'𝗿','s':'𝘀','t':'𝘁',
    'u':'𝘂','v':'𝘃','w':'𝘄','x':'𝘅','y':'𝘆','z':'𝘇',
    '0':'𝟬','1':'𝟭','2':'𝟮','3':'𝟯','4':'𝟰','5':'𝟱','6':'𝟲','7':'𝟳','8':'𝟴','9':'𝟵'
}

def sb(text):
    """Convert text to stylish bold unicode font."""
    return ''.join(_BOLD_MAP.get(c, c) for c in str(text))

# ── Service Emoji Map (all standard unicode, no premium IDs) ──
SERVICE_EMOJI = {
    "Facebook":   "📘",
    "WhatsApp":   "💬",
    "Telegram":   "✈️",
    "Instagram":  "📸",
    "Google":     "🔍",
    "Microsoft":  "🪟",
    "TikTok":     "🎵",
    "Bkash":      "🏦",
    "Binance":    "💱",
    "Snapchat":   "👻",
    "Uber":       "🚗",
    "Discord":    "🎮",
    "Amazon":     "🛒",
    "Viber":      "💜",
    "Twitter":    "🐦",
    "Netflix":    "🎬",
    "Spotify":    "🎧",
    "Foodpanda":  "🐼",
    "Pathao":     "🛵",
    "ChatGPT":    "🤖",
    "Imo":        "💭",
    "Other":      "📶",
}

# ── General UI Emoji (unicode only) ──
E = {
    "fire":     "🔥",
    "star":     "⭐",
    "crown":    "👑",
    "gem":      "💎",
    "rocket":   "🚀",
    "check":    "✅",
    "cross":    "❌",
    "warn":     "⚠️",
    "bell":     "🔔",
    "lock":     "🔐",
    "key":      "🔑",
    "link":     "🔗",
    "globe":    "🌐",
    "chart":    "📈",
    "trophy":   "🏆",
    "gift":     "🎁",
    "money":    "💵",
    "wallet":   "💰",
    "card":     "💳",
    "phone":    "📱",
    "id":       "🆔",
    "user":     "👤",
    "users":    "👥",
    "shield":   "🛡️",
    "gear":     "⚙️",
    "signal":   "📶",
    "timer":    "⏱️",
    "clock":    "⌛",
    "refresh":  "🔄",
    "back":     "◀️",
    "next":     "▶️",
    "up":       "⬆️",
    "down":     "⬇️",
    "plus":     "➕",
    "minus":    "➖",
    "ban":      "🚫",
    "invite":   "👥",
    "live":     "🔴",
    "num":      "🔢",
    "msg":      "💬",
    "traffic":  "📊",
    "lightning":"⚡",
    "infinite": "♾️",
    "pin":      "📌",
    "pencil":   "✏️",
    "trash":    "🗑️",
    "recycle":  "♻️",
    "ok":       "🆗",
    "new":      "🆕",
    "expire":   "💨",
    "success":  "🎉",
    "cancel":   "🚫",
    "info":     "ℹ️",
    "scan":     "🔎",
    "power":    "⚡",
    "flag":     "🏳️",
    "leader":   "🥇",
    "rank2":    "🥈",
    "rank3":    "🥉",
    "sparkle":  "✨",
    "diamond":  "🔷",
    "dot":      "▪️",
    "arrow":    "➤",
    "transfer": "📤",
    "inbox":    "📥",
    "copy":     "📋",
    "number":   "🔢",
    "otp":      "🔐",
    "active":   "🟢",
    "inactive": "🔴",
    "approve":  "✅",
    "reject":   "❌",
    "balance":  "💰",
    "withdraw": "💸",
    "percent":  "📊",
}

# ══════════════════════════════════════════════════════
#  COUNTRY DATA (code → flag emoji + name + short)
# ══════════════════════════════════════════════════════
COUNTRY_DATA = {
    "1":   ("🇺🇸", "United States",   "US"),
    "7":   ("🇷🇺", "Russia",          "RU"),
    "20":  ("🇪🇬", "Egypt",           "EG"),
    "27":  ("🇿🇦", "South Africa",    "ZA"),
    "30":  ("🇬🇷", "Greece",          "GR"),
    "31":  ("🇳🇱", "Netherlands",     "NL"),
    "32":  ("🇧🇪", "Belgium",         "BE"),
    "33":  ("🇫🇷", "France",          "FR"),
    "34":  ("🇪🇸", "Spain",           "ES"),
    "36":  ("🇭🇺", "Hungary",         "HU"),
    "39":  ("🇮🇹", "Italy",           "IT"),
    "40":  ("🇷🇴", "Romania",         "RO"),
    "41":  ("🇨🇭", "Switzerland",     "CH"),
    "43":  ("🇦🇹", "Austria",         "AT"),
    "44":  ("🇬🇧", "United Kingdom",  "UK"),
    "45":  ("🇩🇰", "Denmark",         "DK"),
    "46":  ("🇸🇪", "Sweden",          "SE"),
    "47":  ("🇳🇴", "Norway",          "NO"),
    "48":  ("🇵🇱", "Poland",          "PL"),
    "49":  ("🇩🇪", "Germany",         "DE"),
    "51":  ("🇵🇪", "Peru",            "PE"),
    "52":  ("🇲🇽", "Mexico",          "MX"),
    "53":  ("🇨🇺", "Cuba",            "CU"),
    "54":  ("🇦🇷", "Argentina",       "AR"),
    "55":  ("🇧🇷", "Brazil",          "BR"),
    "56":  ("🇨🇱", "Chile",           "CL"),
    "57":  ("🇨🇴", "Colombia",        "CO"),
    "58":  ("🇻🇪", "Venezuela",       "VE"),
    "60":  ("🇲🇾", "Malaysia",        "MY"),
    "61":  ("🇦🇺", "Australia",       "AU"),
    "62":  ("🇮🇩", "Indonesia",       "ID"),
    "63":  ("🇵🇭", "Philippines",     "PH"),
    "64":  ("🇳🇿", "New Zealand",     "NZ"),
    "65":  ("🇸🇬", "Singapore",       "SG"),
    "66":  ("🇹🇭", "Thailand",        "TH"),
    "79":  ("🇷🇺", "Russia",          "RU"),
    "81":  ("🇯🇵", "Japan",           "JP"),
    "82":  ("🇰🇷", "South Korea",     "KR"),
    "84":  ("🇻🇳", "Vietnam",         "VN"),
    "86":  ("🇨🇳", "China",           "CN"),
    "90":  ("🇹🇷", "Turkey",          "TR"),
    "91":  ("🇮🇳", "India",           "IN"),
    "92":  ("🇵🇰", "Pakistan",        "PK"),
    "93":  ("🇦🇫", "Afghanistan",     "AF"),
    "94":  ("🇱🇰", "Sri Lanka",       "LK"),
    "95":  ("🇲🇲", "Myanmar",         "MM"),
    "98":  ("🇮🇷", "Iran",            "IR"),
    "212": ("🇲🇦", "Morocco",         "MA"),
    "213": ("🇩🇿", "Algeria",         "DZ"),
    "216": ("🇹🇳", "Tunisia",         "TN"),
    "218": ("🇱🇾", "Libya",           "LY"),
    "220": ("🇬🇲", "Gambia",          "GM"),
    "221": ("🇸🇳", "Senegal",         "SN"),
    "222": ("🇲🇷", "Mauritania",      "MR"),
    "223": ("🇲🇱", "Mali",            "ML"),
    "224": ("🇬🇳", "Guinea",          "GN"),
    "225": ("🇨🇮", "Ivory Coast",     "CI"),
    "226": ("🇧🇫", "Burkina Faso",    "BF"),
    "227": ("🇳🇪", "Niger",           "NE"),
    "228": ("🇹🇬", "Togo",            "TG"),
    "229": ("🇧🇯", "Benin",           "BJ"),
    "230": ("🇲🇺", "Mauritius",       "MU"),
    "231": ("🇱🇷", "Liberia",         "LR"),
    "232": ("🇸🇱", "Sierra Leone",    "SL"),
    "233": ("🇬🇭", "Ghana",           "GH"),
    "234": ("🇳🇬", "Nigeria",         "NG"),
    "235": ("🇹🇩", "Chad",            "TD"),
    "236": ("🇨🇫", "CAR",             "CF"),
    "237": ("🇨🇲", "Cameroon",        "CM"),
    "238": ("🇨🇻", "Cape Verde",      "CV"),
    "239": ("🇸🇹", "Sao Tome",        "ST"),
    "240": ("🇬🇶", "Equatorial Guinea","GQ"),
    "241": ("🇬🇦", "Gabon",           "GA"),
    "242": ("🇨🇬", "Congo",           "CG"),
    "243": ("🇨🇩", "DR Congo",        "CD"),
    "244": ("🇦🇴", "Angola",          "AO"),
    "245": ("🇬🇼", "Guinea-Bissau",   "GW"),
    "248": ("🇸🇨", "Seychelles",      "SC"),
    "249": ("🇸🇩", "Sudan",           "SD"),
    "250": ("🇷🇼", "Rwanda",          "RW"),
    "251": ("🇪🇹", "Ethiopia",        "ET"),
    "252": ("🇸🇴", "Somalia",         "SO"),
    "253": ("🇩🇯", "Djibouti",        "DJ"),
    "254": ("🇰🇪", "Kenya",           "KE"),
    "255": ("🇹🇿", "Tanzania",        "TZ"),
    "256": ("🇺🇬", "Uganda",          "UG"),
    "257": ("🇧🇮", "Burundi",         "BI"),
    "258": ("🇲🇿", "Mozambique",      "MZ"),
    "260": ("🇿🇲", "Zambia",          "ZM"),
    "261": ("🇲🇬", "Madagascar",      "MG"),
    "263": ("🇿🇼", "Zimbabwe",        "ZW"),
    "264": ("🇳🇦", "Namibia",         "NA"),
    "265": ("🇲🇼", "Malawi",          "MW"),
    "266": ("🇱🇸", "Lesotho",         "LS"),
    "267": ("🇧🇼", "Botswana",        "BW"),
    "268": ("🇸🇿", "Eswatini",        "SZ"),
    "298": ("🇫🇴", "Faroe Islands",   "FO"),
    "299": ("🇬🇱", "Greenland",       "GL"),
    "350": ("🇬🇮", "Gibraltar",       "GI"),
    "351": ("🇵🇹", "Portugal",        "PT"),
    "352": ("🇱🇺", "Luxembourg",      "LU"),
    "353": ("🇮🇪", "Ireland",         "IE"),
    "354": ("🇮🇸", "Iceland",         "IS"),
    "355": ("🇦🇱", "Albania",         "AL"),
    "356": ("🇲🇹", "Malta",           "MT"),
    "357": ("🇨🇾", "Cyprus",          "CY"),
    "358": ("🇫🇮", "Finland",         "FI"),
    "359": ("🇧🇬", "Bulgaria",        "BG"),
    "370": ("🇱🇹", "Lithuania",       "LT"),
    "371": ("🇱🇻", "Latvia",          "LV"),
    "372": ("🇪🇪", "Estonia",         "EE"),
    "373": ("🇲🇩", "Moldova",         "MD"),
    "374": ("🇦🇲", "Armenia",         "AM"),
    "375": ("🇧🇾", "Belarus",         "BY"),
    "376": ("🇦🇩", "Andorra",         "AD"),
    "377": ("🇲🇨", "Monaco",          "MC"),
    "378": ("🇸🇲", "San Marino",      "SM"),
    "380": ("🇺🇦", "Ukraine",         "UA"),
    "381": ("🇷🇸", "Serbia",          "RS"),
    "382": ("🇲🇪", "Montenegro",      "ME"),
    "383": ("🇽🇰", "Kosovo",          "XK"),
    "385": ("🇭🇷", "Croatia",         "HR"),
    "386": ("🇸🇮", "Slovenia",        "SI"),
    "387": ("🇧🇦", "Bosnia",          "BA"),
    "389": ("🇲🇰", "North Macedonia", "MK"),
    "420": ("🇨🇿", "Czechia",         "CZ"),
    "421": ("🇸🇰", "Slovakia",        "SK"),
    "423": ("🇱🇮", "Liechtenstein",   "LI"),
    "500": ("🇫🇰", "Falkland Islands","FK"),
    "501": ("🇧🇿", "Belize",          "BZ"),
    "502": ("🇬🇹", "Guatemala",       "GT"),
    "503": ("🇸🇻", "El Salvador",     "SV"),
    "504": ("🇭🇳", "Honduras",        "HN"),
    "505": ("🇳🇮", "Nicaragua",       "NI"),
    "506": ("🇨🇷", "Costa Rica",      "CR"),
    "507": ("🇵🇦", "Panama",          "PA"),
    "509": ("🇭🇹", "Haiti",           "HT"),
    "591": ("🇧🇴", "Bolivia",         "BO"),
    "592": ("🇬🇾", "Guyana",          "GY"),
    "593": ("🇪🇨", "Ecuador",         "EC"),
    "595": ("🇵🇾", "Paraguay",        "PY"),
    "597": ("🇸🇷", "Suriname",        "SR"),
    "598": ("🇺🇾", "Uruguay",         "UY"),
    "673": ("🇧🇳", "Brunei",          "BN"),
    "674": ("🇳🇷", "Nauru",           "NR"),
    "675": ("🇵🇬", "Papua New Guinea","PG"),
    "676": ("🇹🇴", "Tonga",           "TO"),
    "677": ("🇸🇧", "Solomon Islands", "SB"),
    "678": ("🇻🇺", "Vanuatu",         "VU"),
    "679": ("🇫🇯", "Fiji",            "FJ"),
    "680": ("🇵🇼", "Palau",           "PW"),
    "682": ("🇨🇰", "Cook Islands",    "CK"),
    "683": ("🇳🇺", "Niue",            "NU"),
    "685": ("🇼🇸", "Samoa",           "WS"),
    "686": ("🇰🇮", "Kiribati",        "KI"),
    "688": ("🇹🇻", "Tuvalu",          "TV"),
    "689": ("🇵🇫", "French Polynesia","PF"),
    "691": ("🇫🇲", "Micronesia",      "FM"),
    "692": ("🇲🇭", "Marshall Islands","MH"),
    "850": ("🇰🇵", "North Korea",     "KP"),
    "852": ("🇭🇰", "Hong Kong",       "HK"),
    "853": ("🇲🇴", "Macau",           "MO"),
    "855": ("🇰🇭", "Cambodia",        "KH"),
    "856": ("🇱🇦", "Laos",            "LA"),
    "880": ("🇧🇩", "Bangladesh",      "BD"),
    "886": ("🇹🇼", "Taiwan",          "TW"),
    "960": ("🇲🇻", "Maldives",        "MV"),
    "961": ("🇱🇧", "Lebanon",         "LB"),
    "962": ("🇯🇴", "Jordan",          "JO"),
    "963": ("🇸🇾", "Syria",           "SY"),
    "964": ("🇮🇶", "Iraq",            "IQ"),
    "965": ("🇰🇼", "Kuwait",          "KW"),
    "966": ("🇸🇦", "Saudi Arabia",    "SA"),
    "967": ("🇾🇪", "Yemen",           "YE"),
    "968": ("🇴🇲", "Oman",            "OM"),
    "970": ("🇵🇸", "Palestine",       "PS"),
    "971": ("🇦🇪", "UAE",             "AE"),
    "972": ("🇮🇱", "Israel",          "IL"),
    "973": ("🇧🇭", "Bahrain",         "BH"),
    "974": ("🇶🇦", "Qatar",           "QA"),
    "975": ("🇧🇹", "Bhutan",          "BT"),
    "976": ("🇲🇳", "Mongolia",        "MN"),
    "977": ("🇳🇵", "Nepal",           "NP"),
    "992": ("🇹🇯", "Tajikistan",      "TJ"),
    "993": ("🇹🇲", "Turkmenistan",    "TM"),
    "994": ("🇦🇿", "Azerbaijan",      "AZ"),
    "995": ("🇬🇪", "Georgia",         "GE"),
    "996": ("🇰🇬", "Kyrgyzstan",      "KG"),
    "998": ("🇺🇿", "Uzbekistan",      "UZ"),
}

_COUNTRY_NAME_TO_CODE = {
    name.lower(): code for code, (_, name, _) in COUNTRY_DATA.items()
}
_COUNTRY_NAME_TO_CODE.update({
    "cote d'ivoire": "225",
    "côte d'ivoire": "225",
    "uk": "44",
    "usa": "1",
    "united states of america": "1",
    "dr congo": "243",
    "congo dr": "243",
    "lao": "856",
    "laos": "856",
    "macedonia": "389",
    "czech republic": "420",
})

def get_country_info(range_str):
    """Returns (dial_code, flag_emoji, full_name, short_code)."""
    raw_s = str(range_str or "").strip()
    if raw_s.lower() in _COUNTRY_NAME_TO_CODE:
        code = _COUNTRY_NAME_TO_CODE[raw_s.lower()]
        flag, name, short = COUNTRY_DATA[code]
        return code, flag, name, short

    clean = raw_s.replace("X", "").replace("x", "").replace("+", "").strip()
    for code in sorted(COUNTRY_DATA.keys(), key=len, reverse=True):
        if clean.startswith(code):
            flag, name, short = COUNTRY_DATA[code]
            return code, flag, name, short
    prefix = clean[:3] if clean else "00"
    return prefix, "🏳️", f"Unknown (+{prefix})", "??"

# ══════════════════════════════════════════════════════
#  PREMIUM APPS & SERVICE KEYWORDS
# ══════════════════════════════════════════════════════
PREMIUM_APPS = {
    "Facebook":   {"emoji": "📘"},
    "WhatsApp":   {"emoji": "💬"},
    "Telegram":   {"emoji": "✈️"},
    "Instagram":  {"emoji": "📸"},
    "Google":     {"emoji": "🔍"},
    "Microsoft":  {"emoji": "🪟"},
    "TikTok":     {"emoji": "🎵"},
    "Bkash":      {"emoji": "🏦"},
    "Binance":    {"emoji": "💱"},
    "Snapchat":   {"emoji": "👻"},
    "Uber":       {"emoji": "🚗"},
    "Discord":    {"emoji": "🎮"},
    "Amazon":     {"emoji": "🛒"},
    "Viber":      {"emoji": "💜"},
    "Twitter":    {"emoji": "🐦"},
    "Netflix":    {"emoji": "🎬"},
    "Spotify":    {"emoji": "🎧"},
    "Foodpanda":  {"emoji": "🐼"},
    "Pathao":     {"emoji": "🛵"},
    "ChatGPT":    {"emoji": "🤖"},
    "Imo":        {"emoji": "💭"},
    "Other":      {"emoji": "📶"},
}

SERVICE_SMS_KEYWORDS = {
    "Facebook":  ["facebook", "fb code", "fb", "meta"],
    "WhatsApp":  ["whats", "whatsapp", "whatsapp code"],
    "Telegram":  ["telegram", "tg code"],
    "Instagram": ["instagram", "ig code"],
    "Google":    ["google", "googl"],
    "Microsoft": ["microsoft", "micro", "microsof", "xbox"],
    "TikTok":    ["tiktok", "tik tok"],
    "Bkash":     ["bkash"],
    "Binance":   ["binance", "bnb"],
    "Snapchat":  ["snapchat", "snap"],
    "Uber":      ["uber"],
    "Discord":   ["discord"],
    "Amazon":    ["amazon", "aws"],
    "Viber":     ["viber"],
    "Twitter":   ["twitter", "x.com"],
    "Netflix":   ["netflix"],
    "Spotify":   ["spotify"],
    "Foodpanda": ["foodpanda", "panda"],
    "Pathao":    ["pathao"],
    "ChatGPT":   ["openai", "chatgpt"],
    "Imo":       ["imo code", "imo"],
}

# ══════════════════════════════════════════════════════
#  BOT SETTINGS (DXA / RAMIM CONTROL)
# ══════════════════════════════════════════════════════
bot_settings = {
    "withdraw_on":       True,
    "min_withdraw":      10.0,
    "support_link":      "",
    "w_group":           "",
    "auto_br_on":        False,
    "auto_br_interval":  60,
    "cooldown":          5,
    "num_req":           1,
    "w_methods":         ["bKash", "Nagad"],
    "otp_default_rate":  0.5,
    "otp_service_rates": {},
    "main_channel_link": "",
    "number_expire_min": 30,
    "refer_reward":      0.2,
}

BOT_DATA_FILE   = "bot_data.json"
USERS_LIST_FILE = "users_list.json"

# ══════════════════════════════════════════════════════
#  HELPER UTILITIES
# ══════════════════════════════════════════════════════
def get_api_key():
    return random.choice(voltx_keys) if voltx_keys else API_2OO9_KEY_DEFAULT

def get_v4_api_key():
    return random.choice(v4_keys) if v4_keys else API_V4_KEY_DEFAULT

def get_otp_reward(service_name):
    rates = bot_settings.get("otp_service_rates", {})
    val = rates.get(service_name, bot_settings.get("otp_default_rate", 0.5))
    return float(val)

def update_daily_stat(key, amount=1):
    global daily_stats
    today = time.strftime("%Y-%m-%d")
    if daily_stats.get("date") != today:
        daily_stats = {"date": today, "numbers": 0, "otps": 0}
    daily_stats[key] = daily_stats.get(key, 0) + amount

def detect_service(message_text, raw_sid=""):
    msg_lower = str(message_text).lower()
    sid_lower = str(raw_sid).lower()
    for service, keywords in SERVICE_SMS_KEYWORDS.items():
        for kw in keywords:
            if re.search(rf'\b{re.escape(kw)}\b', msg_lower) or kw in msg_lower:
                return service
    for service in PREMIUM_APPS.keys():
        if service.lower() in sid_lower:
            return service
    return "Other"

def get_service_display(service_name):
    """Returns (emoji, short_name)."""
    emoji = SERVICE_EMOJI.get(service_name, "📶")
    short = service_name.upper()
    return emoji, short

def extract_otp_code(message_text, explicit_otp=""):
    if explicit_otp and str(explicit_otp).strip():
        return str(explicit_otp).strip()
    match = re.search(r'\b(\d{3}[\s-]?\d{3,4}|\d{4,8})\b', str(message_text))
    if match:
        return match.group(1)
    return "COPY"

def format_countdown(seconds_left):
    """Format seconds → MM:SS."""
    if seconds_left <= 0:
        return "00:00"
    m = int(seconds_left) // 60
    s = int(seconds_left) % 60
    return f"{m:02d}:{s:02d}"

def register_v4_range_hit(service_name, raw_range_or_num, hits_add=1, ts=None):
    global v4_dynamic_data
    current_time = ts if ts is not None else int(time.time())
    clean_r = re.sub(r'[^0-9xX+]', '', str(raw_range_or_num or "")).lstrip("+")
    if not clean_r:
        return
    detected_sid = detect_service("", service_name)
    if detected_sid == "Other" and service_name and service_name.title() in PREMIUM_APPS:
        detected_sid = service_name.title()
    emoji = PREMIUM_APPS.get(detected_sid, PREMIUM_APPS["Other"])["emoji"]

    if detected_sid not in v4_dynamic_data:
        v4_dynamic_data[detected_sid] = {"emoji": emoji, "ranges": {}}
    if clean_r not in v4_dynamic_data[detected_sid]["ranges"]:
        v4_dynamic_data[detected_sid]["ranges"][clean_r] = {"last_seen": current_time, "hits": 0}
    v4_dynamic_data[detected_sid]["ranges"][clean_r]["last_seen"] = current_time
    v4_dynamic_data[detected_sid]["ranges"][clean_r]["hits"] += max(1, int(hits_add))

# ══════════════════════════════════════════════════════
#  LOCAL STORAGE MANAGERS
# ══════════════════════════════════════════════════════
def load_local_data():
    global recent_traffic, voltx_dynamic_data, voltx_keys, force_join_status
    global force_join_channels, voltx_auto_mode, otp_forward_groups, otp_button_link
    global recent_success_otps, bot_settings, user_active_sessions, daily_stats, daily_user_otps
    global v4_auto_mode, v4_keys, v4_cookie, v4_radar_since, v4_active_requests, v4_dynamic_data
    if os.path.exists(BOT_DATA_FILE):
        try:
            with open(BOT_DATA_FILE, "r") as f:
                data = json.load(f)
                recent_traffic       = data.get("recent_traffic", [])
                voltx_dynamic_data   = data.get("voltx_dynamic_data", {})
                loaded_keys          = data.get("voltx_keys", [])
                voltx_keys           = loaded_keys if loaded_keys else [API_2OO9_KEY_DEFAULT]
                voltx_auto_mode      = data.get("voltx_auto_mode", True)

                loaded_v4_keys       = data.get("v4_keys", [])
                v4_keys              = loaded_v4_keys if loaded_v4_keys else ([API_V4_KEY_DEFAULT] if API_V4_KEY_DEFAULT else [])
                v4_auto_mode         = data.get("v4_auto_mode", True)
                v4_cookie            = data.get("v4_cookie", RADAR_COOKIE_DEFAULT)
                v4_radar_since       = data.get("v4_radar_since", 0)
                v4_active_requests   = data.get("v4_active_requests", {})
                v4_dynamic_data      = data.get("v4_dynamic_data", {})

                force_join_status    = data.get("force_join_status", False)
                force_join_channels  = data.get("force_join_channels", [])
                otp_forward_groups   = data.get("otp_forward_groups", [])
                otp_button_link      = data.get("otp_button_link", "https://t.me/your_default_bot")
                recent_success_otps  = set(data.get("recent_success_otps", []))
                loaded_settings      = data.get("bot_settings", {})
                for k, v in loaded_settings.items():
                    bot_settings[k] = v
                daily_stats          = data.get("daily_stats", {"date": "", "numbers": 0, "otps": 0})
                daily_user_otps      = data.get("daily_user_otps", {"date": "", "users": {}})
                user_active_sessions = data.get("user_active_sessions", {})
        except Exception as e:
            print(f"Error loading local data: {e}")

def save_local_data():
    try:
        with open(BOT_DATA_FILE, "w") as f:
            json.dump({
                "recent_traffic":        recent_traffic,
                "voltx_dynamic_data":    voltx_dynamic_data,
                "voltx_keys":            voltx_keys,
                "voltx_auto_mode":       voltx_auto_mode,
                "v4_keys":               v4_keys,
                "v4_auto_mode":          v4_auto_mode,
                "v4_cookie":             v4_cookie,
                "v4_radar_since":        v4_radar_since,
                "v4_active_requests":    v4_active_requests,
                "v4_dynamic_data":       v4_dynamic_data,
                "force_join_status":     force_join_status,
                "force_join_channels":   force_join_channels,
                "otp_forward_groups":    otp_forward_groups,
                "otp_button_link":       otp_button_link,
                "recent_success_otps":   list(recent_success_otps),
                "global_forwarded_sigs": list(global_forwarded_sigs),
                "bot_settings":          bot_settings,
                "user_active_sessions":  user_active_sessions,
                "daily_stats":           daily_stats,
                "daily_user_otps":       daily_user_otps,
            }, f)
    except Exception as e:
        print(f"Error saving local data: {e}")

    if current_db_mode == "firebase" and db_firebase:
        try:
            db_firebase.collection('settings').document('bot_config').set({
                "bot_settings":        bot_settings,
                "force_join_status":   force_join_status,
                "force_join_channels": force_join_channels,
                "otp_forward_groups":  otp_forward_groups,
                "otp_button_link":     otp_button_link,
                "voltx_keys":          voltx_keys,
                "voltx_auto_mode":     voltx_auto_mode,
                "v4_keys":             v4_keys,
                "v4_auto_mode":        v4_auto_mode,
                "v4_cookie":           v4_cookie,
            }, merge=True)
        except:
            pass

cached_user_list = set()

def add_to_broadcast_list(user_id):
    global cached_user_list
    if not cached_user_list and os.path.exists(USERS_LIST_FILE):
        try:
            with open(USERS_LIST_FILE, "r") as f:
                cached_user_list = set(json.load(f))
        except:
            pass
    if user_id not in cached_user_list:
        cached_user_list.add(user_id)
        try:
            with open(USERS_LIST_FILE, "w") as f:
                json.dump(list(cached_user_list), f)
        except:
            pass

def get_all_user_ids():
    global user_cache
    users = set()
    for uid in user_cache.keys():
        users.add(int(uid))
    if os.path.exists(USERS_LIST_FILE):
        try:
            with open(USERS_LIST_FILE, "r") as f:
                for u in json.load(f):
                    users.add(int(u))
        except:
            pass
    return list(users)

# ══════════════════════════════════════════════════════
#  TELEGRAM API WRAPPERS
# ══════════════════════════════════════════════════════
def get_bot_info():
    try:
        res = requests.get(BASE_URL + "getMe").json()
        if res.get("ok"):
            return res["result"]["username"]
    except:
        pass
    return ""

def set_bot_commands():
    commands = [{"command": "start", "description": "Start the bot or refresh menu"}]
    try:
        requests.post(BASE_URL + "setMyCommands", json={"commands": commands})
    except:
        pass

def send_message(chat_id, text, reply_markup=None, parse_mode="HTML"):
    payload = {"chat_id": chat_id, "text": text, "parse_mode": parse_mode}
    if reply_markup:
        payload["reply_markup"] = reply_markup
    try:
        return requests.post(BASE_URL + "sendMessage", json=payload).json()
    except:
        return None

def edit_message(chat_id, message_id, text, reply_markup=None, parse_mode="HTML"):
    payload = {"chat_id": chat_id, "message_id": message_id, "text": text, "parse_mode": parse_mode}
    if reply_markup:
        payload["reply_markup"] = reply_markup
    try:
        requests.post(BASE_URL + "editMessageText", json=payload)
    except:
        pass

def answer_callback_query(callback_query_id, text="", show_alert=False):
    payload = {"callback_query_id": callback_query_id, "text": text, "show_alert": show_alert}
    try:
        requests.post(BASE_URL + "answerCallbackQuery", json=payload)
    except:
        pass

def delete_message(chat_id, message_id):
    try:
        requests.post(BASE_URL + "deleteMessage", json={"chat_id": chat_id, "message_id": message_id})
    except:
        pass

def copy_message(chat_id, from_chat_id, message_id, reply_markup=None):
    payload = {"chat_id": chat_id, "from_chat_id": from_chat_id, "message_id": message_id}
    if reply_markup:
        payload["reply_markup"] = reply_markup
    try:
        return requests.post(BASE_URL + "copyMessage", json=payload).json()
    except:
        return None

def get_chat_details(chat_identifier):
    chat_identifier = str(chat_identifier).strip()
    if chat_identifier.startswith("https://t.me/"):
        chat_identifier = "@" + chat_identifier.split("/")[-1]
    elif not chat_identifier.startswith("@") and not chat_identifier.startswith("-100"):
        chat_identifier = "@" + chat_identifier
    res = requests.get(BASE_URL + "getChat", params={"chat_id": chat_identifier}).json()
    if res.get("ok"):
        chat = res["result"]
        chat_data = {
            "id":           chat["id"],
            "username":     "@" + chat["username"] if "username" in chat else "",
            "title":        chat.get("title", "Private Channel"),
            "invite_link":  chat.get("invite_link", ""),
        }
        if not chat_data["invite_link"]:
            inv = requests.post(BASE_URL + "exportChatInviteLink", json={"chat_id": chat["id"]}).json()
            if inv.get("ok"):
                chat_data["invite_link"] = inv["result"]
        return chat_data
    return None

def is_user_joined(user_id):
    if not force_join_status or not force_join_channels:
        return True
    if user_id == ADMIN_ID:
        return True
    for ch in force_join_channels:
        try:
            res = requests.get(BASE_URL + "getChatMember",
                               params={"chat_id": ch["id"], "user_id": user_id}).json()
            if res.get("ok"):
                if res["result"]["status"] in ["left", "kicked"]:
                    return False
            else:
                return False
        except:
            return False
    return True

# ══════════════════════════════════════════════════════
#  OTP FORWARDING PIPELINE
# ══════════════════════════════════════════════════════
group_msg_history = []

def generate_otp_display(service_name, raw_number, message_text, explicit_otp="", provider="voltx"):
    """
    OTP display for group forwarding:
     🇨🇲 • 𝗖𝗠 • 𝗙𝗔𝗖𝗘𝗕𝗢𝗢𝗞 • 📘
    🔻 𝗡𝗨𝗠 ➙ 𝟮𝟯𝟳✦✦✦𝟯𝟱𝟮 🔻
    """
    code, flag, country_name, short = get_country_info(raw_number)
    srv_emoji, srv_short = get_service_display(service_name)

    raw_str = str(raw_number).replace("+", "")
    if "X" in raw_str.upper() or len(raw_str) < 6:
        last_3 = str(random.randint(100, 999))
    else:
        last_3 = raw_str[-3:]
    first_3 = raw_str[:3]
    masked = f"{first_3}✦✦✦{last_3}"

    text = (
        f"{flag} • <b>{sb(short)}</b> • <b>{sb(srv_short)}</b> • {srv_emoji}\n"
        f"🔻 <b>{sb('NUM')} ➙ {sb(masked)}</b> 🔻"
    )

    otp = extract_otp_code(message_text, explicit_otp)
    clean_range = str(raw_number).lstrip("+")[:5] if len(str(raw_number).lstrip("+")) >= 5 else str(raw_number).lstrip("+")
    deep_link = f"https://t.me/{BOT_USERNAME}?start=alloc_{provider}_{clean_range}_{service_name.lower()}"
    main_channel_link = bot_settings.get("main_channel_link", "")

    row1 = []
    if main_channel_link:
        row1.append({"text": "📢 CHANNEL", "url": main_channel_link})
    row1.append({"text": f"🔐 {otp}", "copy_text": {"text": otp}})

    markup = {
        "inline_keyboard": [
            row1,
            [{"text": "❇️ SAME NUMBER", "url": deep_link}],
        ]
    }
    return text, markup

def deliver_to_inbox(user_id, service_name, raw_number, msg_text, current_balance, reward, explicit_otp=""):
    """OTP received — personal inbox delivery."""
    code, flag, country_name, short = get_country_info(raw_number)
    srv_emoji, srv_short = get_service_display(service_name)
    clean_num = str(raw_number).lstrip('+')

    text = (
        f"⚜️ ━━━━━━━━━━━━━━━━━ ⚜️\n"
        f"{srv_emoji} <b>{sb(srv_short)}</b> ➜ {flag} <b>{sb(short)}</b>\n"
        f"📱 <code>+{html.escape(clean_num)}</code>\n"
        f"⚜️ ━━━━━━━━━━━━━━━━━ ⚜️\n"
        f"➕ <b>ADDED</b>   ➜  <b>+{reward:.2f} TK</b>\n"
        f"💰 <b>BALANCE</b> ➜  <b>{current_balance:.2f} TK</b>\n"
        f"🔻 ━━━━━━━━━━━━━━━━━ 🔻"
    )
    otp = extract_otp_code(msg_text, explicit_otp)
    markup = {"inline_keyboard": [[{"text": f"🔐 {otp}", "copy_text": {"text": otp}}]]}
    send_message(user_id, text, reply_markup=markup)

def send_otp_to_groups(formatted_text, markup):
    global otp_forward_groups, group_msg_history
    if not otp_forward_groups:
        return False
    sent_any = False
    for group_id in otp_forward_groups:
        resp = send_message(group_id, formatted_text, reply_markup=markup)
        if resp and resp.get("ok"):
            sent_any = True
            msg_id = resp.get("result", {}).get("message_id")
            if msg_id:
                group_msg_history.append((group_id, msg_id))
                if len(group_msg_history) > 50:
                    old_gid, old_mid = group_msg_history.pop(0)
                    try:
                        requests.post(f"{BASE_URL}deleteMessage",
                                      data={"chat_id": old_gid, "message_id": old_mid})
                    except:
                        pass
        time.sleep(0.5)
    return sent_any

def credit_and_deliver_otp(owner_id, detected_service, raw_number, msg_text, explicit_otp=""):
    reward = get_otp_reward(detected_service)
    update_user_stats(owner_id, reward, 0)
    u = get_user(owner_id)
    user_balance = u.get("balance", 0.0) if u else 0.0
    deliver_to_inbox(owner_id, detected_service, raw_number, msg_text, user_balance, reward, explicit_otp)
    today_date = time.strftime("%Y-%m-%d")
    if daily_user_otps.get("date") != today_date:
        daily_user_otps["date"] = today_date
        daily_user_otps["users"] = {}
    uid_str = str(owner_id)
    daily_user_otps["users"][uid_str] = daily_user_otps["users"].get(uid_str, 0) + 1

# ══════════════════════════════════════════════════════
#  2OO9 API & BACKGROUND LISTENERS (VOLTXSMS)
# ══════════════════════════════════════════════════════
def fetch_live_access():
    headers = {"mauthapi": get_api_key()}
    try:
        res = requests.get(f"{API_2OO9_BASE}/liveaccess", headers=headers, timeout=10)
        data = res.json()
        if data.get("meta", {}).get("code") == 200:
            return data.get("data", {}).get("services", [])
    except:
        pass
    return []

def fetch_live_number(rid):
    headers = {"mauthapi": get_api_key(), "Content-Type": "application/json"}
    try:
        res = requests.post(f"{API_2OO9_BASE}/getnum",
                            headers=headers, json={"rid": str(rid)}, timeout=10)
        data = res.json()
        if data.get("meta", {}).get("code") == 200:
            return data.get("data", {})
    except:
        pass
    return None

def get_number_expire_minutes():
    """Check 2oo9 API for number expiry duration, fallback to setting."""
    try:
        headers = {"mauthapi": get_api_key()}
        res = requests.get(f"{API_2OO9_BASE}/info", headers=headers, timeout=5)
        data = res.json()
        mins = data.get("data", {}).get("expire_minutes", None)
        if mins:
            return int(mins)
    except:
        pass
    return int(bot_settings.get("number_expire_min", 30))

def voltx_console_listener():
    global recent_traffic, voltx_dynamic_data
    cycle_count = 0
    while True:
        try:
            if not voltx_auto_mode or not voltx_keys:
                time.sleep(3)
                continue
            headers = {"mauthapi": get_api_key()}
            res = requests.get(f"{API_2OO9_BASE}/console", headers=headers, timeout=10)
            data = res.json()
            if data.get("meta", {}).get("code") == 200:
                hits = data.get("data", {}).get("hits", [])
                new_traffic, seen_signatures = [], set()
                current_time = int(time.time())

                for h in hits:
                    sig = f"{h.get('time', 0)}_{h.get('range', '')}"
                    if sig not in seen_signatures:
                        h['local_receive_time'] = current_time
                        new_traffic.append(h)
                        seen_signatures.add(sig)

                        raw_sid   = h.get("sid") or "Unknown"
                        raw_msg   = h.get("message") or ""
                        raw_range = str(h.get("range", "")).replace("X", "")

                        if raw_range:
                            detected_sid = detect_service(raw_msg, raw_sid)
                            app_info = PREMIUM_APPS.get(detected_sid, PREMIUM_APPS["Other"])
                            emoji = app_info["emoji"]

                            if detected_sid not in voltx_dynamic_data:
                                voltx_dynamic_data[detected_sid] = {
                                    "emoji": emoji, "ranges": {}
                                }
                            if raw_range not in voltx_dynamic_data[detected_sid]["ranges"]:
                                voltx_dynamic_data[detected_sid]["ranges"][raw_range] = {
                                    "last_seen": current_time, "hits": 0
                                }
                            voltx_dynamic_data[detected_sid]["ranges"][raw_range]["last_seen"] = current_time
                            voltx_dynamic_data[detected_sid]["ranges"][raw_range]["hits"] += 1

                            sig2 = f"{raw_range}_{raw_msg}"
                            if sig2 not in global_forwarded_sigs and sig2 not in recent_success_otps:
                                global_forwarded_sigs.add(sig2)
                                if otp_forward_groups:
                                    fmt, mkp = generate_otp_display(detected_sid, raw_range, raw_msg, provider="voltx")
                                    send_otp_to_groups(fmt, mkp)

                fifteen_mins_ago = current_time - 900
                for h in recent_traffic:
                    if h.get('local_receive_time', 0) >= fifteen_mins_ago:
                        sig = f"{h.get('time', 0)}_{h.get('range', '')}"
                        if sig not in seen_signatures:
                            new_traffic.append(h)
                            seen_signatures.add(sig)

                new_traffic.sort(key=lambda x: x.get('local_receive_time', 0), reverse=True)
                recent_traffic = new_traffic

                to_del_svc = []
                for sid, s_data in voltx_dynamic_data.items():
                    to_del_r = [r for r, rd in s_data["ranges"].items()
                                if current_time - rd["last_seen"] > 300]
                    for r in to_del_r:
                        del s_data["ranges"][r]
                    if not s_data["ranges"]:
                        to_del_svc.append(sid)
                for sid in to_del_svc:
                    del voltx_dynamic_data[sid]

                cycle_count += 1
                if cycle_count % 3 == 0:
                    save_local_data()
        except:
            pass
        time.sleep(3)

def voltx_sms_listener():
    global recent_success_otps, otp_forward_groups, user_active_sessions
    while True:
        try:
            if not voltx_auto_mode or not voltx_keys:
                time.sleep(3)
                continue
            headers = {"mauthapi": get_api_key(), "Content-Type": "application/json"}
            res = requests.get(f"{API_2OO9_BASE}/success-otp", headers=headers, timeout=15)
            if res.status_code == 200:
                data = res.json()
                otps = []
                if isinstance(data, dict):
                    if "data" in data and isinstance(data["data"], list):
                        otps = data["data"]
                    elif "data" in data and isinstance(data["data"], dict):
                        if "otps" in data["data"]:
                            otps = data["data"]["otps"]
                        elif "hits" in data["data"]:
                            otps = data["data"]["hits"]
                    elif "otps" in data:
                        otps = data["otps"]
                    elif "hits" in data:
                        otps = data["hits"]
                elif isinstance(data, list):
                    otps = data

                for otp_data in reversed(otps):
                    msg_text   = str(otp_data.get("message", otp_data.get("sms", otp_data.get("code", ""))))
                    raw_number = str(otp_data.get("number", otp_data.get("phone", "")))
                    raw_service = str(otp_data.get("sid", otp_data.get("service", "Unknown")))
                    if not msg_text or not raw_number:
                        continue

                    sig = f"{raw_number}_{msg_text}"
                    detected_service = detect_service(msg_text, raw_service)

                    if sig not in global_forwarded_sigs:
                        global_forwarded_sigs.add(sig)
                        if otp_forward_groups:
                            fmt, mkp = generate_otp_display(detected_service, raw_number, msg_text, provider="voltx")
                            send_otp_to_groups(fmt, mkp)

                    if sig not in recent_success_otps:
                        recent_success_otps.add(sig)
                        owner_id = None
                        last_8 = raw_number[-8:] if len(raw_number) > 8 else raw_number
                        for active_num, uid in list(user_active_sessions.items()):
                            if active_num.endswith(last_8):
                                owner_id = uid
                                del user_active_sessions[active_num]
                                break

                        if owner_id:
                            credit_and_deliver_otp(owner_id, detected_service, raw_number, msg_text)

                        update_daily_stat("otps", 1)
                        save_local_data()
                        time.sleep(1)

            if len(recent_success_otps) > 2000:
                recent_success_otps = set(list(recent_success_otps)[-1000:])
                save_local_data()
        except:
            pass
        time.sleep(3)

# ══════════════════════════════════════════════════════
#  V4 SMS API & RADAR AUTO-DETECT LISTENERS
# ══════════════════════════════════════════════════════
def v4_api_call(params):
    key = get_v4_api_key()
    if not key:
        return None
    headers = {"X-API-Key": key}
    try:
        res = requests.get(API_V4_BASE, params=params, headers=headers, timeout=12)
        if res.status_code == 200:
            return res.json()
    except:
        pass
    return None

def fetch_v4_number(preferred_country_code="", preferred_service=""):
    attempts = 4 if preferred_country_code and preferred_country_code != "auto" else 1
    fallback_data = None
    for _ in range(attempts):
        data = v4_api_call({"action": "getnum"})
        if data and data.get("ok"):
            num = str(data.get("number", "")).lstrip("+")
            if num:
                srv = preferred_service if preferred_service else "Other"
                register_v4_range_hit(srv, num[:5] if len(num) >= 5 else num, hits_add=1)
                if not preferred_country_code or preferred_country_code == "auto" or num.startswith(str(preferred_country_code)):
                    return data
                if not fallback_data:
                    fallback_data = data
        time.sleep(0.25)
    return fallback_data

def v4_radar_and_otp_listener():
    """
    Auto-detects active ranges & services from V4 radar_feed & v1.php feed/otp_batch,
    forwards OTPs to group, and delivers personal OTP rewards to user inbox.
    """
    global v4_radar_since, v4_active_requests, v4_dynamic_data, recent_traffic
    global recent_success_otps, global_forwarded_sigs, user_active_sessions
    cycle_count = 0

    while True:
        try:
            if not v4_auto_mode or (not v4_keys and not v4_cookie):
                time.sleep(4)
                continue

            current_time = int(time.time())

            # 1) Radar feed (hashinur.site/radar_feed) auto-range & service detection
            if v4_cookie:
                try:
                    r_headers = {
                        "User-Agent": "Mozilla/5.0 (Linux; Android 10; K) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Mobile Safari/537.36",
                        "Referer": "https://hashinur.site/radar",
                        "Cookie": v4_cookie,
                    }
                    r_resp = requests.get(RADAR_FEED_URL, params={"since": v4_radar_since}, headers=r_headers, timeout=12)
                    if r_resp.status_code == 200:
                        r_data = r_resp.json()
                        if isinstance(r_data, dict) and r_data.get("ok"):
                            if isinstance(r_data.get("since"), int) and r_data["since"] > v4_radar_since:
                                v4_radar_since = r_data["since"]

                            stats = r_data.get("stats", {}) if isinstance(r_data.get("stats"), dict) else {}
                            top_plat = str(stats.get("top_platform") or "Facebook")
                            platforms = stats.get("platforms", []) if isinstance(stats.get("platforms"), list) else []
                            countries = stats.get("countries", []) if isinstance(stats.get("countries"), list) else []

                            active_plats = [str(p.get("label")) for p in platforms if isinstance(p, dict) and p.get("label")]
                            if not active_plats:
                                active_plats = [top_plat]

                            for c in countries:
                                if not isinstance(c, dict):
                                    continue
                                label = str(c.get("label") or "").strip()
                                val = int(c.get("value") or 1)
                                if not label:
                                    continue
                                code, _, _, _ = get_country_info(label)
                                range_tag = f"{code}XXX" if code and code != "00" else label
                                for plat in active_plats:
                                    det_srv = detect_service(plat, plat)
                                    if det_srv == "Other":
                                        det_srv = plat.title() if plat.title() in PREMIUM_APPS else "Facebook"
                                    register_v4_range_hit(det_srv, range_tag, hits_add=max(1, val), ts=current_time)

                            items = r_data.get("items", []) if isinstance(r_data.get("items"), list) else []
                            for it in items:
                                if not isinstance(it, dict):
                                    continue
                                raw_num = str(it.get("number") or it.get("phone") or it.get("range") or "").replace("+", "").strip()
                                raw_msg = str(it.get("sms") or it.get("message") or it.get("text") or "")
                                raw_sid = str(it.get("platform") or it.get("service") or it.get("sid") or top_plat)
                                det_srv = detect_service(raw_msg, raw_sid)
                                if raw_num:
                                    register_v4_range_hit(det_srv, raw_num[:6], hits_add=1, ts=current_time)
                                    recent_traffic.insert(0, {
                                        "time": current_time,
                                        "local_receive_time": current_time,
                                        "sid": det_srv,
                                        "message": raw_msg,
                                        "range": raw_num.replace("X", ""),
                                    })
                                if raw_num and (raw_msg or it.get("otp")):
                                    sig2 = f"{raw_num}_{raw_msg or it.get('otp')}"
                                    if sig2 not in global_forwarded_sigs and sig2 not in recent_success_otps:
                                        global_forwarded_sigs.add(sig2)
                                        if otp_forward_groups:
                                            fmt, mkp = generate_otp_display(
                                                det_srv, raw_num, raw_msg,
                                                explicit_otp=str(it.get("otp") or ""), provider="v4"
                                            )
                                            send_otp_to_groups(fmt, mkp)
                except:
                    pass

            # 2) V4 API feed & active request_ids OTP tracking
            if v4_keys:
                feed_res = v4_api_call({"action": "feed", "since": 0, "limit": 50})
                if feed_res and isinstance(feed_res, dict):
                    events = []
                    for k in ("events", "data", "feed", "items"):
                        if isinstance(feed_res.get(k), list):
                            events = feed_res[k]
                            break
                    for ev in events:
                        if not isinstance(ev, dict):
                            continue
                        raw_num = str(ev.get("number") or ev.get("phone") or "").lstrip("+")
                        msg_text = str(ev.get("sms") or ev.get("message") or ev.get("text") or "")
                        explicit_otp = str(ev.get("otp") or ev.get("code") or "")
                        raw_sid = str(ev.get("service") or ev.get("sid") or "")
                        det_srv = detect_service(msg_text, raw_sid)
                        if raw_num:
                            register_v4_range_hit(det_srv, raw_num[:5], hits_add=1, ts=current_time)
                        if raw_num and (msg_text or explicit_otp):
                            sig = f"{raw_num}_{msg_text or explicit_otp}"
                            if sig not in global_forwarded_sigs:
                                global_forwarded_sigs.add(sig)
                                if otp_forward_groups:
                                    fmt, mkp = generate_otp_display(
                                        det_srv, raw_num, msg_text or explicit_otp,
                                        explicit_otp=explicit_otp, provider="v4"
                                    )
                                    send_otp_to_groups(fmt, mkp)
                            if sig not in recent_success_otps:
                                recent_success_otps.add(sig)
                                owner_id = None
                                last_8 = raw_num[-8:] if len(raw_num) > 8 else raw_num
                                for active_num, uid in list(user_active_sessions.items()):
                                    if active_num.endswith(last_8):
                                        owner_id = uid
                                        del user_active_sessions[active_num]
                                        break
                                if owner_id:
                                    credit_and_deliver_otp(
                                        owner_id, det_srv, raw_num,
                                        msg_text or explicit_otp, explicit_otp=explicit_otp
                                    )
                                update_daily_stat("otps", 1)

                active_ids = []
                for req_id, req_info in list(v4_active_requests.items()):
                    if current_time > req_info.get("expires_at", current_time + 900) + 60:
                        del v4_active_requests[req_id]
                    else:
                        active_ids.append(str(req_id))

                if active_ids:
                    batch_ids = active_ids[:50]
                    batch_res = v4_api_call({"action": "otp_batch", "request_ids": ",".join(batch_ids)})
                    results_list = []
                    if batch_res and isinstance(batch_res, dict):
                        for k in ("results", "data", "items"):
                            if isinstance(batch_res.get(k), list):
                                results_list = batch_res[k]
                                break
                        if not results_list and isinstance(batch_res.get("results"), dict):
                            for rk, rv in batch_res["results"].items():
                                if isinstance(rv, dict):
                                    rv.setdefault("request_id", rk)
                                    results_list.append(rv)

                    if not results_list:
                        for rid in batch_ids[:10]:
                            single_res = v4_api_call({"action": "otp", "request_id": rid})
                            if single_res and isinstance(single_res, dict):
                                results_list.append(single_res)

                    for item in results_list:
                        if not isinstance(item, dict):
                            continue
                        rid = str(item.get("request_id", ""))
                        status = str(item.get("status", "")).lower()
                        req_info = v4_active_requests.get(rid)
                        if status == "expired" and rid in v4_active_requests:
                            del v4_active_requests[rid]
                            continue
                        if status == "success":
                            raw_num = str(item.get("number") or (req_info.get("number") if req_info else "")).lstrip("+")
                            explicit_otp = str(item.get("otp") or "")
                            sms_text = str(item.get("sms") or item.get("message") or explicit_otp)
                            pref_srv = req_info.get("service", "") if req_info else ""
                            det_srv = detect_service(sms_text, pref_srv)
                            if det_srv == "Other" and pref_srv and pref_srv != "Other":
                                det_srv = pref_srv
                            if raw_num:
                                register_v4_range_hit(det_srv, raw_num[:5], hits_add=1, ts=current_time)
                            sig = f"{raw_num}_{sms_text or explicit_otp}"
                            if sig not in global_forwarded_sigs and raw_num:
                                global_forwarded_sigs.add(sig)
                                if otp_forward_groups:
                                    fmt, mkp = generate_otp_display(
                                        det_srv, raw_num, sms_text,
                                        explicit_otp=explicit_otp, provider="v4"
                                    )
                                    send_otp_to_groups(fmt, mkp)
                            if sig not in recent_success_otps:
                                recent_success_otps.add(sig)
                                owner_id = req_info.get("user_id") if req_info else None
                                if not owner_id and raw_num:
                                    last_8 = raw_num[-8:] if len(raw_num) > 8 else raw_num
                                    for active_num, uid in list(user_active_sessions.items()):
                                        if active_num.endswith(last_8):
                                            owner_id = uid
                                            break
                                if raw_num and raw_num in user_active_sessions:
                                    del user_active_sessions[raw_num]
                                if owner_id:
                                    credit_and_deliver_otp(
                                        owner_id, det_srv, raw_num, sms_text, explicit_otp=explicit_otp
                                    )
                                update_daily_stat("otps", 1)
                            if rid in v4_active_requests:
                                del v4_active_requests[rid]

            to_del_svc = []
            for sid, s_data in v4_dynamic_data.items():
                to_del_r = [r for r, rd in s_data["ranges"].items()
                            if current_time - rd["last_seen"] > 600]
                for r in to_del_r:
                    del s_data["ranges"][r]
                if not s_data["ranges"]:
                    to_del_svc.append(sid)
            for sid in to_del_svc:
                del v4_dynamic_data[sid]

            cycle_count += 1
            if cycle_count % 3 == 0:
                save_local_data()
        except:
            pass
        time.sleep(4)

# ══════════════════════════════════════════════════════
#  COUNTDOWN THREAD — live timer on number messages
# ══════════════════════════════════════════════════════
def countdown_thread():
    """
    Every 1 second, update all active number messages with live countdown.
    When expired → edit message to 'NUMBER EXPIRED' and remove.
    """
    global active_number_countdowns
    while True:
        try:
            now = time.time()
            expired_keys = []
            for key, info in list(active_number_countdowns.items()):
                chat_id, msg_id, expire_time, number_lines, sid_short, country_line, provider, c_code = info
                remaining = expire_time - now

                if remaining <= 0:
                    expire_text = f"🚫 <b>{sb('NUMBER EXPIRED')}</b>\n"
                    edit_message(chat_id, msg_id, expire_text, reply_markup=None)
                    expired_keys.append(key)
                else:
                    timer_str = format_countdown(remaining)
                    updated_text = build_number_msg(
                        sid_short, country_line, number_lines, timer_str
                    )
                    otp_link = otp_button_link
                    markup = build_number_keyboard(sid_short, number_lines, otp_link, provider=provider, c_code=c_code)
                    edit_message(chat_id, msg_id, updated_text, reply_markup=markup)

            for key in expired_keys:
                del active_number_countdowns[key]
        except:
            pass
        time.sleep(1)

def build_number_msg(sid_short, country_line, number_lines, timer_str):
    clean_text = re.sub(r'<[^>]+>', '', country_line)
    vis_len = 0
    for c in clean_text:
        if ord(c) > 0x1F000:
            vis_len += 2
        else:
            vis_len += 1

    total_width = 24
    pad_left = max(0, (total_width - vis_len) // 2)
    pad_left += 3
    padded_country = (" " * pad_left) + country_line

    return (
        f"⚜️ ━━━━━━━━━━━━━━━━━ ⚜️\n"
        f"        ⏱️ {sb('ACTIVE')} ➙ <b>[{sb(timer_str)}]</b>\n"
        f"{padded_country}\n"
        f"⚜️ ━━━━━━━━━━━━━━━━━ ⚜️\n"
        f"       🔻 <b>{sb('Tap The Number')}</b> 🔻"
    )

def build_number_keyboard(sid_short, number_lines, otp_link, provider="voltx", c_code=""):
    kb = {"inline_keyboard": []}
    for n in number_lines:
        kb["inline_keyboard"].append([
            {"text": f" +{n}", "copy_text": {"text": f"+{n}"}}
        ])
    change_cb = f"same_num_{provider}_{sid_short}_{c_code}" if c_code else f"same_num_{provider}_{sid_short}"
    kb["inline_keyboard"].append([
        {"text": "♻️ CHANGE", "callback_data": change_cb},
        {"text": "📩 OTP GROUP", "url": otp_link},
    ])
    kb["inline_keyboard"].append([
        {"text": "🆗 CANCEL", "callback_data": "cancel_number"},
    ])
    return kb

# ══════════════════════════════════════════════════════
#  HYBRID DATABASE
# ══════════════════════════════════════════════════════
def init_sqlite():
    conn = sqlite3.connect("bot_database.db")
    cursor = conn.cursor()
    cursor.execute(
        "CREATE TABLE IF NOT EXISTS users "
        "(user_id INTEGER PRIMARY KEY, first_name TEXT DEFAULT 'User', "
        "balance REAL DEFAULT 0.0, total_invites INTEGER DEFAULT 0, "
        "total_otps INTEGER DEFAULT 0)"
    )
    for col in ["first_name TEXT DEFAULT 'User'", "total_otps INTEGER DEFAULT 0"]:
        try:
            cursor.execute(f"ALTER TABLE users ADD COLUMN {col}")
        except sqlite3.OperationalError:
            pass
    conn.commit()
    conn.close()

def migrate_sqlite_to_firebase():
    global db_firebase, user_cache
    if not db_firebase:
        return
    try:
        conn = sqlite3.connect("bot_database.db")
        cursor = conn.cursor()
        cursor.execute("SELECT user_id, first_name, balance, total_invites FROM users")
        rows = cursor.fetchall()
        if not rows:
            conn.close()
            return
        count = 0
        batch = db_firebase.batch()
        for row in rows:
            uid, fname, bal, inv = row
            doc_ref = db_firebase.collection('users').document(str(uid))
            batch.set(doc_ref, {
                "user_id": uid, "first_name": fname,
                "balance": firestore.Increment(bal),
                "total_invites": firestore.Increment(inv),
            }, merge=True)
            count += 1
            if count % 400 == 0:
                batch.commit()
                batch = db_firebase.batch()
        if count % 400 != 0:
            batch.commit()
        cursor.execute("DELETE FROM users")
        conn.commit()
        conn.close()
        user_cache.clear()
    except Exception as e:
        print(f"Migration Error: {e}")

def init_firebase_from_file():
    global current_db_mode, db_firebase, bot_settings, force_join_status
    global force_join_channels, otp_forward_groups, otp_button_link, voltx_keys, voltx_auto_mode
    global v4_keys, v4_auto_mode, v4_cookie
    if os.path.exists("temp_firebase.json"):
        try:
            if not firebase_admin._apps:
                firebase_admin.initialize_app(credentials.Certificate("temp_firebase.json"))
            db_firebase = firestore.client()
            current_db_mode = "firebase"
            print("✅ Firebase Auto-Connected!")
            doc = db_firebase.collection('settings').document('bot_config').get()
            if doc.exists:
                data = doc.to_dict()
                if "bot_settings" in data:        bot_settings.update(data["bot_settings"])
                if "force_join_status" in data:   force_join_status = data["force_join_status"]
                if "force_join_channels" in data: force_join_channels = data["force_join_channels"]
                if "otp_forward_groups" in data:  otp_forward_groups = data["otp_forward_groups"]
                if "otp_button_link" in data:     otp_button_link = data["otp_button_link"]
                if "voltx_keys" in data:          voltx_keys = data["voltx_keys"]
                if "voltx_auto_mode" in data:     voltx_auto_mode = data["voltx_auto_mode"]
                if "v4_keys" in data:             v4_keys = data["v4_keys"]
                if "v4_auto_mode" in data:        v4_auto_mode = data["v4_auto_mode"]
                if "v4_cookie" in data:           v4_cookie = data["v4_cookie"]
                print("✅ Settings synced from Firebase!")
            try:
                local_users = set()
                if os.path.exists(USERS_LIST_FILE):
                    with open(USERS_LIST_FILE, "r") as f:
                        local_users = set(json.load(f))
                docs = db_firebase.collection('users').select([]).stream()
                fb_users = set(int(doc.id) for doc in docs)
                combined = local_users.union(fb_users)
                if len(combined) > len(local_users):
                    with open(USERS_LIST_FILE, "w") as f:
                        json.dump(list(combined), f)
                    print(f"✅ Synced {len(fb_users)} users on startup!")
            except Exception as e:
                print(f"Startup Sync Error: {e}")
        except Exception as e:
            print(f"❌ Firebase Auto-Connect Error: {e}")

def get_user(user_id):
    global user_cache
    if user_id in user_cache:
        return user_cache[user_id]
    if current_db_mode == "firebase" and db_firebase:
        doc = db_firebase.collection('users').document(str(user_id)).get()
        if doc.exists:
            d = doc.to_dict()
            user_cache[user_id] = d
            return d
        return None
    else:
        conn = sqlite3.connect("bot_database.db")
        cursor = conn.cursor()
        cursor.execute(
            "SELECT first_name, balance, total_invites FROM users WHERE user_id = ?",
            (user_id,)
        )
        row = cursor.fetchone()
        conn.close()
        if row:
            d = {"user_id": user_id, "first_name": row[0],
                 "balance": row[1], "total_invites": row[2]}
            user_cache[user_id] = d
            return d
        return None

def add_user(user_id, first_name="User"):
    global user_cache
    add_to_broadcast_list(user_id)
    if user_id in user_cache and user_cache[user_id]["first_name"] == first_name:
        return
    if current_db_mode == "firebase" and db_firebase:
        doc_ref = db_firebase.collection('users').document(str(user_id))
        if not doc_ref.get().exists:
            new_data = {"user_id": user_id, "first_name": first_name,
                        "balance": 0.0, "total_invites": 0}
            doc_ref.set(new_data)
            user_cache[user_id] = new_data
        else:
            doc_ref.update({"first_name": first_name})
            if user_id in user_cache:
                user_cache[user_id]["first_name"] = first_name
    else:
        conn = sqlite3.connect("bot_database.db")
        cursor = conn.cursor()
        cursor.execute(
            "INSERT OR IGNORE INTO users (user_id, first_name, balance, total_invites) "
            "VALUES (?, ?, 0.0, 0)",
            (user_id, first_name)
        )
        cursor.execute("UPDATE users SET first_name = ? WHERE user_id = ?", (first_name, user_id))
        conn.commit()
        conn.close()
        if user_id not in user_cache:
            user_cache[user_id] = {"user_id": user_id, "first_name": first_name,
                                   "balance": 0.0, "total_invites": 0}
        else:
            user_cache[user_id]["first_name"] = first_name

def update_user_stats(user_id, balance_add, invite_add):
    global user_cache
    bal_add = float(balance_add)
    inv_add = int(invite_add)
    if user_id not in user_cache:
        get_user(user_id)
    if user_id in user_cache:
        user_cache[user_id]["balance"] = round(
            user_cache[user_id]["balance"] + bal_add, 2
        )
        user_cache[user_id]["total_invites"] += inv_add
    if current_db_mode == "firebase" and db_firebase:
        db_firebase.collection('users').document(str(user_id)).update({
            "balance": firestore.Increment(bal_add),
            "total_invites": firestore.Increment(inv_add),
        })
    else:
        conn = sqlite3.connect("bot_database.db")
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE users SET balance = balance + ?, total_invites = total_invites + ? "
            "WHERE user_id = ?",
            (bal_add, inv_add, user_id)
        )
        conn.commit()
        conn.close()

def get_total_users():
    return len(get_all_user_ids())

def get_top_users(limit=5):
    if current_db_mode == "firebase" and db_firebase:
        docs = db_firebase.collection('users').order_by(
            'balance', direction=firestore.Query.DESCENDING
        ).limit(limit).stream()
        return [(d.to_dict().get("user_id"), d.to_dict().get("first_name", "User"),
                 d.to_dict().get("balance")) for d in docs]
    else:
        conn = sqlite3.connect("bot_database.db")
        cursor = conn.cursor()
        cursor.execute(
            "SELECT user_id, first_name, balance FROM users "
            "ORDER BY balance DESC LIMIT ?", (limit,)
        )
        rows = cursor.fetchall()
        conn.close()
        return rows

# ══════════════════════════════════════════════════════
#  AUTO CACHE THREAD
# ══════════════════════════════════════════════════════
def _build_menus_for_provider(provider_prefix, dynamic_dict):
    service_hits = [
        (sid, s_data, sum(r["hits"] for r in s_data["ranges"].values()))
        for sid, s_data in dynamic_dict.items()
    ]
    top_services = sorted(service_hits, key=lambda x: x[2], reverse=True)[:15]

    new_srv_kb = {"inline_keyboard": []}
    row = []
    for sid, data, hits in top_services:
        safe_sid = html.escape(str(sid))
        emoji = SERVICE_EMOJI.get(detect_service("", sid), "📶")
        row.append({
            "text": f"{emoji} {safe_sid}",
            "callback_data": f"srv_{provider_prefix}_{safe_sid[:15]}"
        })
        if len(row) == 2:
            new_srv_kb["inline_keyboard"].append(row)
            row = []
    if row:
        new_srv_kb["inline_keyboard"].append(row)
    new_srv_kb["inline_keyboard"].append([
        {"text": "◀️ PROVIDERS", "callback_data": "back_to_providers"},
        {"text": "❌ CLOSE", "callback_data": "close_panel"},
    ])

    new_cnt_kb = {}
    for sid, data, hits in top_services:
        safe_sid_short = html.escape(str(sid))[:15]
        country_map = {}
        for r, r_data in data["ranges"].items():
            code, flag, name, short = get_country_info(r)
            if not re.match(r'^\d+$', str(code)):
                continue
            key = (code, flag, name, short)
            if key not in country_map:
                country_map[key] = 0
            country_map[key] += r_data["hits"]

        top_countries = sorted(
            country_map.items(), key=lambda x: x[1], reverse=True
        )[:15]
        std_service = detect_service("", sid)
        rate = get_otp_reward(std_service)

        cnt_kb = {"inline_keyboard": []}
        for (code, flag, cname, cshort), _ in top_countries:
            display = f"Other (+{code})" if "Unknown" in cname else cname
            btn_text = f"{flag} {display} ➙ {rate:.2f} TK"
            cnt_kb["inline_keyboard"].append([
                {"text": btn_text, "callback_data": f"cc_{provider_prefix}_{safe_sid_short}_{code}"}
            ])
        cnt_kb["inline_keyboard"].append(
            [{"text": "◀️ BACK", "callback_data": f"back_to_services_{provider_prefix}"}]
        )
        new_cnt_kb[safe_sid_short] = cnt_kb

    return new_srv_kb, new_cnt_kb

def auto_cache_menu_thread():
    global cached_services_kb, cached_countries_kb, cached_leaderboard_text, daily_user_otps
    while True:
        try:
            if voltx_auto_mode and voltx_dynamic_data:
                v_srv, v_cnt = _build_menus_for_provider("voltx", voltx_dynamic_data)
                cached_services_kb["voltx"] = v_srv
                cached_countries_kb["voltx"] = v_cnt
            elif not voltx_auto_mode:
                cached_services_kb["voltx"] = None
                cached_countries_kb["voltx"] = {}

            if v4_auto_mode and v4_dynamic_data:
                v4_srv, v4_cnt = _build_menus_for_provider("v4", v4_dynamic_data)
                cached_services_kb["v4"] = v4_srv
                cached_countries_kb["v4"] = v4_cnt
            elif not v4_auto_mode:
                cached_services_kb["v4"] = None
                cached_countries_kb["v4"] = {}

            # Leaderboard caching
            today = time.strftime("%Y-%m-%d")
            if daily_user_otps.get("date") != today:
                daily_user_otps["date"] = today
                daily_user_otps["users"] = {}

            top_users = sorted(
                daily_user_otps["users"].items(), key=lambda x: x[1], reverse=True
            )[:5]
            rank_emojis = ["🥇", "🥈", "🥉", "4️⃣", "5️⃣"]
            lb_msg = (
                f"━━━━━━━━━━━━━━━━━\n"
                f"🏆 <b>{sb('TOP 5 LEADERBOARD')}</b> — <i>TODAY</i>\n"
                f"━━━━━━━━━━━━━━━━━\n"
            )
            if not top_users:
                lb_msg += "<i>⭐ No OTPs received today yet.</i>\n"
            else:
                for idx, (uid_str, otp_count) in enumerate(top_users):
                    u_data = get_user(int(uid_str))
                    fname = u_data["first_name"] if u_data else "User"
                    re_emoji = rank_emojis[idx] if idx < len(rank_emojis) else "🔹"
                    lb_msg += (
                        f"{re_emoji} <a href='tg://user?id={uid_str}'>"
                        f"{html.escape(str(fname))}</a> — "
                        f"<b>{otp_count} OTP</b>\n"
                    )
            lb_msg += "━━━━━━━━━━━━━━━━━"
            cached_leaderboard_text = lb_msg

        except Exception:
            pass
        time.sleep(5)

# ══════════════════════════════════════════════════════
#  KEYBOARD BUILDERS
# ══════════════════════════════════════════════════════
def get_main_keyboard(user_id):
    keyboard_layout = [
        [
            {"text": "☎️ GET NUMBER"},
            {"text": "📊 TRAFFIC"},
        ],
        [
            {"text": "👥 INVITE"},
            {"text": "💰 WALLET"},
        ],
        [
            {"text": "🏆 LEADERBOARD"},
        ],
    ]
    if user_id == ADMIN_ID:
        keyboard_layout.append([{"text": "👹 OWNER PANEL"}])
    return {"keyboard": keyboard_layout, "resize_keyboard": True}

def get_provider_select_keyboard():
    return {
        "inline_keyboard": [
            [
                {"text": "⚡ VOLTXSMS", "callback_data": "provider_voltx"},
                {"text": "🚀 V4 SMS", "callback_data": "provider_v4"},
            ],
            [{"text": "❌ CLOSE", "callback_data": "close_panel"}],
        ]
    }

def get_admin_inline_keyboard():
    db_status = "🗄️ SQLITE ACTIVE" if current_db_mode == "sqlite" else "🔥 FIREBASE ACTIVE"
    return {
        "inline_keyboard": [
            [
                {"text": "⚡ VOLTX SETTINGS", "callback_data": "manage_voltx"},
                {"text": "🚀 V4 SMS SETTINGS", "callback_data": "manage_v4"},
            ],
            [
                {"text": "📣 BROADCAST", "callback_data": "broadcast_menu"},
                {"text": "🔗 FORCE JOIN", "callback_data": "manage_fj"},
            ],
            [
                {"text": "🔐 OTP GROUP", "callback_data": "manage_otp_group"},
                {"text": "👥 USER CONTROL", "callback_data": "user_control"},
            ],
            [{"text": "🛡️ RAMIM CONTROL", "callback_data": "dxa_control"}],
            [{"text": "🔥 UPLOAD FIREBASE", "callback_data": "upload_firebase"}],
            [{"text": db_status, "callback_data": "db_status"}],
            [{"text": "❌ CLOSE", "callback_data": "close_panel"}],
        ]
    }

def get_otp_group_keyboard():
    kb = {"inline_keyboard": []}
    link_display = otp_button_link if otp_button_link else "Not Set"
    if len(link_display) > 28:
        link_display = link_display[:28] + "…"
    kb["inline_keyboard"].append(
        [{"text": f"🔗 Link: {link_display}", "callback_data": "edit_otp_link"}]
    )
    mc_link = bot_settings.get("main_channel_link", "")
    mc_display = mc_link if mc_link else "Not Set"
    if len(mc_display) > 28:
        mc_display = mc_display[:28] + "…"
    kb["inline_keyboard"].append(
        [{"text": f"📢 Main Channel: {mc_display}", "callback_data": "edit_main_channel"}]
    )
    if otp_forward_groups:
        grp = otp_forward_groups[0]
        kb["inline_keyboard"].append(
            [{"text": f"🗑️ Delete Group: {grp}", "callback_data": "del_otp_group_0"}]
        )
    kb["inline_keyboard"].append(
        [{"text": "➕ Set Forward Group", "callback_data": "add_otp_group"}]
    )
    kb["inline_keyboard"].append(
        [{"text": "◀️ BACK", "callback_data": "back_to_admin"}]
    )
    return kb

def get_force_join_keyboard():
    kb = {"inline_keyboard": []}
    status_text = "✅ STATUS: ON" if force_join_status else "❌ STATUS: OFF"
    kb["inline_keyboard"].append(
        [{"text": status_text, "callback_data": "toggle_fj"}]
    )
    for idx, ch in enumerate(force_join_channels):
        name = ch.get("username", ch.get("title", f"Channel {idx}"))
        kb["inline_keyboard"].append(
            [{"text": f"🗑️ Delete: {name}", "callback_data": f"del_fj_{idx}"}]
        )
    kb["inline_keyboard"].append(
        [{"text": "➕ Add Channel", "callback_data": "add_fj"}]
    )
    kb["inline_keyboard"].append(
        [{"text": "◀️ BACK", "callback_data": "back_to_admin"}]
    )
    return kb

def get_force_join_alert_keyboard():
    kb = {"inline_keyboard": []}
    for ch in force_join_channels:
        name = ch.get("title", ch.get("username", "Our Channel"))
        url = ch.get("invite_link", "")
        if not url and ch.get("username"):
            url = f"https://t.me/{ch['username'].replace('@', '')}"
        kb["inline_keyboard"].append(
            [{"text": f"🔗 JOIN {name}", "url": url}]
        )
    kb["inline_keyboard"].append(
        [{"text": "✅ VERIFY", "callback_data": "check_fj_joined"}]
    )
    return kb

def get_voltx_keys_keyboard():
    kb = {"inline_keyboard": []}
    status_text = "✅ VOLTX AUTO: ON" if voltx_auto_mode else "❌ VOLTX AUTO: OFF"
    kb["inline_keyboard"].append(
        [{"text": status_text, "callback_data": "toggle_vk"}]
    )
    for idx, key in enumerate(voltx_keys):
        masked = f"{key[:4]}…{key[-4:]}" if len(key) > 8 else key
        kb["inline_keyboard"].append(
            [{"text": f"🗑️ Delete: {masked}", "callback_data": f"del_vk_{idx}"}]
        )
    kb["inline_keyboard"].append(
        [{"text": "➕ Add Voltx Key", "callback_data": "add_vk"}]
    )
    kb["inline_keyboard"].append(
        [{"text": "◀️ BACK", "callback_data": "back_to_admin"}]
    )
    return kb

def get_v4_keys_keyboard():
    kb = {"inline_keyboard": []}
    status_text = "✅ V4 SMS AUTO: ON" if v4_auto_mode else "❌ V4 SMS AUTO: OFF"
    kb["inline_keyboard"].append(
        [{"text": status_text, "callback_data": "toggle_v4"}]
    )
    cookie_stat = "SET ✅" if v4_cookie else "NOT SET ❌"
    kb["inline_keyboard"].append(
        [{"text": f"🍪 Radar Cookie: {cookie_stat}", "callback_data": "edit_v4_cookie"}]
    )
    for idx, key in enumerate(v4_keys):
        masked = f"{key[:6]}…{key[-4:]}" if len(key) > 10 else key
        kb["inline_keyboard"].append(
            [{"text": f"🗑️ Delete: {masked}", "callback_data": f"del_v4k_{idx}"}]
        )
    kb["inline_keyboard"].append(
        [{"text": "➕ Add V4 API Key", "callback_data": "add_v4k"}]
    )
    kb["inline_keyboard"].append(
        [{"text": "🧪 Test V4 Key (whoami)", "callback_data": "test_v4k"}]
    )
    kb["inline_keyboard"].append(
        [{"text": "◀️ BACK", "callback_data": "back_to_admin"}]
    )
    return kb

def dxa_control_keyboard():
    grp = bot_settings.get("w_group", "")
    grp_status = grp if grp else "NOT SET"
    return {"inline_keyboard": [
        [
            {"text": f"💸 MIN WITHDRAW: {bot_settings['min_withdraw']}", "callback_data": "dxa_min_w"},
            {"text": "💰 OTP CONTROL", "callback_data": "dxa_otp_control"},
        ],
        [
            {"text": f"🎁 REFER REWARD: {bot_settings.get('refer_reward', 0.2)}", "callback_data": "dxa_ref_r"},
            {"text": f"⏱️ COOLDOWN: {bot_settings['cooldown']}s", "callback_data": "dxa_cool"},
        ],
        [
            {"text": f"🔢 NUM/REQ: {bot_settings['num_req']}", "callback_data": "dxa_num_req"},
            {"text": "💳 W. METHODS", "callback_data": "manage_w_methods"},
        ],
        [{"text": f"📤 W. GROUP: {grp_status}", "callback_data": "dxa_w_group"}],
        [{"text": "◀️ BACK", "callback_data": "back_to_admin"}],
    ]}

def dxa_otp_control_keyboard():
    kb = {"inline_keyboard": [
        [{"text": f"💰 Default Rate: {float(bot_settings['otp_default_rate']):.2f} TK", "callback_data": "dxa_def_rate"}],
        [{"text": "✏️ Set Service Rate", "callback_data": "dxa_srv_rate"}],
    ]}
    for srv_name, rate in bot_settings.get("otp_service_rates", {}).items():
        emoji = SERVICE_EMOJI.get(srv_name, "📶")
        kb["inline_keyboard"].append(
            [{"text": f"🗑️ {emoji} {srv_name} ({float(rate):.2f} TK)", "callback_data": f"del_srv_rate_{srv_name}"}]
        )
    kb["inline_keyboard"].append(
        [{"text": "◀️ BACK", "callback_data": "dxa_control"}]
    )
    return kb

def dxa_manage_w_methods_keyboard():
    kb = {"inline_keyboard": []}
    for idx, method in enumerate(bot_settings.get("w_methods", [])):
        kb["inline_keyboard"].append(
            [{"text": f"🗑️ Delete: {method}", "callback_data": f"del_w_method_{idx}"}]
        )
    kb["inline_keyboard"].append([{"text": "➕ Add Method", "callback_data": "add_w_method"}])
    kb["inline_keyboard"].append([{"text": "◀️ BACK", "callback_data": "dxa_control"}])
    return kb

def get_user_control_keyboard():
    return {"inline_keyboard": [
        [{"text": "👤 USER PROFILE", "callback_data": "uc_profile"}],
        [{"text": "◀️ BACK", "callback_data": "back_to_admin"}],
    ]}

def get_user_profile_keyboard(target_uid):
    return {"inline_keyboard": [
        [{"text": "💵 BALANCE", "callback_data": f"uc_balance_{target_uid}"}],
        [{"text": "◀️ BACK", "callback_data": "user_control"}],
    ]}

def get_upload_firebase_keyboard():
    return {"inline_keyboard": [
        [{"text": "❌ CANCEL", "callback_data": "back_to_admin"}]
    ]}

def get_back_only_keyboard():
    return {"inline_keyboard": [
        [{"text": "◀️ BACK", "callback_data": "back_to_admin"}]
    ]}

def get_leaderboard_keyboard():
    return {"inline_keyboard": [
        [{"text": "🔄 REFRESH", "callback_data": "refresh_leaderboard"}]
    ]}

# ══════════════════════════════════════════════════════
#  CONTENT BUILDERS
# ══════════════════════════════════════════════════════
def get_owner_panel_text():
    today = time.strftime("%Y-%m-%d")
    if daily_stats.get("date") != today:
        daily_stats["date"] = today
        daily_stats["numbers"] = 0
        daily_stats["otps"] = 0
    v_stat = "🟢 ON" if voltx_auto_mode else "🔴 OFF"
    v4_stat = "🟢 ON" if v4_auto_mode else "🔴 OFF"
    return (
        f"━━━━━━━━━━━━━━━━━\n"
        f"👹 <b>{sb('OWNER ZONE')}</b>\n"
        f"━━━━━━━━━━━━━━━━━\n"
        f"👥 <b>TOTAL USERS</b>   ➜  <b>{get_total_users()}</b>\n"
        f"📱 <b>TODAY NUMBERS</b> ➜  <b>{daily_stats['numbers']}</b>\n"
        f"🔐 <b>TODAY OTPs</b>    ➜  <b>{daily_stats['otps']}</b>\n"
        f"⚡ <b>VOLTX</b>: {v_stat}  |  🚀 <b>V4</b>: {v4_stat}\n"
        f"━━━━━━━━━━━━━━━━━"
    )

def get_leaderboard_text():
    global cached_leaderboard_text
    if cached_leaderboard_text:
        return cached_leaderboard_text
    return "⏳ <b>Loading leaderboard…</b>"

def get_live_traffic_content():
    markup = {"inline_keyboard": [
        [{"text": "🔄 REFRESH", "callback_data": "refresh_traffic"}]
    ]}
    if not recent_traffic:
        return (
            f"━━━━━━━━━━━━━━━━━\n"
            f"📊 <b>{sb('15M LIVE TRAFFIC')}</b>\n"
            f"━━━━━━━━━━━━━━━━━\n"
            f"<i>No traffic data available.</i>\n"
            f"━━━━━━━━━━━━━━━━━"
        ), markup

    service_counts = {}
    for h in recent_traffic:
        raw_sid = h.get("sid") or "Unknown"
        raw_msg = h.get("message") or ""
        detected = detect_service(raw_msg, raw_sid)
        emoji = SERVICE_EMOJI.get(detected, "📶")
        if detected not in service_counts:
            service_counts[detected] = {"count": 0, "emoji": emoji}
        service_counts[detected]["count"] += 1

    sorted_svc = sorted(
        service_counts.items(), key=lambda x: x[1]["count"], reverse=True
    )[:6]

    msg = (
        f"━━━━━━━━━━━━━━━━━\n"
        f"📊 <b>{sb('15M LIVE TRAFFIC')}</b>\n"
        f"━━━━━━━━━━━━━━━━━\n"
    )
    for i, (sid, data) in enumerate(sorted_svc):
        msg += f"{data['emoji']} <b>{html.escape(str(sid))}</b> ➜ 🔥 {data['count']} OTP\n"
        if i < len(sorted_svc) - 1:
            msg += "— — — — — — — — —\n"
    msg += "━━━━━━━━━━━━━━━━━"
    return msg, markup

def get_services_content(provider="voltx"):
    global cached_services_kb
    if provider == "voltx":
        if not voltx_auto_mode:
            return "❌ <b>VOLTXSMS is currently OFF.</b>", get_provider_select_keyboard()
        if cached_services_kb.get("voltx"):
            return f"📱 <b>{sb('SELECT SERVICE')}</b>", cached_services_kb["voltx"]
        return "⏳ <b>Loading… please try again shortly.</b>", get_provider_select_keyboard()

    elif provider == "v4":
        if not v4_auto_mode:
            return "❌ <b>V4 SMS is currently OFF.</b>", get_provider_select_keyboard()
        if cached_services_kb.get("v4"):
            return f"📱 <b>{sb('SELECT SERVICE')}</b>", cached_services_kb["v4"]
        return "⏳ <b>Loading… please try again shortly.</b>", get_provider_select_keyboard()

    return "⏳ <b>Loading… please try again shortly.</b>", None

def get_countries_content(provider, sid_short):
    global cached_countries_kb
    p_map = cached_countries_kb.get(provider, {})
    if sid_short in p_map:
        return f"🌍 <b>{sb('SELECT COUNTRY')}</b>", p_map[sid_short], None
    return None, None, "❌ No active countries for this service. (Out of Stock)"

def get_number_allocation_content(provider, sid_short, c_code, user_id=None):
    global voltx_auto_mode, voltx_dynamic_data, v4_auto_mode, v4_dynamic_data, v4_active_requests
    global user_active_sessions, bot_settings, otp_button_link

    req_count = bot_settings.get("num_req", 1)
    fetched_numbers = []
    full_sid = sid_short
    expire_seconds = None

    if provider == "v4":
        if not v4_auto_mode:
            return (
                "❌ <b>V4 SMS is currently OFF.</b>",
                {"inline_keyboard": [[{"text": "◀️ BACK", "callback_data": f"srv_v4_{sid_short}"}]]}
            )
        target_ranges = []
        for sid, data in v4_dynamic_data.items():
            if sid.lower().startswith(sid_short.lower()):
                full_sid = sid
                for r, r_data in data["ranges"].items():
                    code, _, _, _ = get_country_info(r)
                    if c_code.startswith(code) or code.startswith(c_code):
                        target_ranges.append((code, r_data["hits"]))
                break
        target_ranges.sort(key=lambda x: x[1], reverse=True)
        best_code = target_ranges[0][0] if target_ranges else c_code

        for _ in range(req_count):
            v4_data = fetch_v4_number(preferred_country_code=best_code, preferred_service=full_sid)
            if v4_data and v4_data.get("ok"):
                full_number = str(v4_data.get("number", "")).lstrip('+')
                req_id = str(v4_data.get("request_id", ""))
                exp_sec = int(v4_data.get("expires_in_seconds", 900))
                if not expire_seconds:
                    expire_seconds = exp_sec
                _, _, cname, _ = get_country_info(full_number)
                fetched_numbers.append((full_number, cname, "V4SMS"))
                if user_id and full_number:
                    user_active_sessions[str(full_number)] = user_id
                if req_id:
                    v4_active_requests[req_id] = {
                        "user_id": user_id,
                        "number": full_number,
                        "service": full_sid,
                        "created_at": int(time.time()),
                        "expires_at": int(time.time()) + exp_sec,
                    }
    else:
        target_ranges = []
        if voltx_auto_mode:
            for sid, data in voltx_dynamic_data.items():
                if sid.lower().startswith(sid_short.lower()):
                    full_sid = sid
                    for r, r_data in data["ranges"].items():
                        if c_code.startswith(r) or r.startswith(c_code):
                            target_ranges.append((r, r_data["hits"]))
                    break
            target_ranges.sort(key=lambda x: x[1], reverse=True)
            best_ranges = [x[0] for x in target_ranges[:3]]
        else:
            services_data = fetch_live_access()
            for s in services_data:
                sid_val = s.get('sid') or ""
                if sid_val.lower().startswith(sid_short.lower()):
                    full_sid = sid_val
                    for r in s.get('ranges', []):
                        clean_r = str(r).replace("X", "")
                        if c_code.startswith(clean_r) or clean_r.startswith(c_code):
                            if clean_r not in target_ranges:
                                target_ranges.append(clean_r)
                    break
            best_ranges = target_ranges[:3]

        if not best_ranges:
            best_ranges = [c_code]

        for _ in range(req_count):
            selected_rid = random.choice(best_ranges)
            num_data = fetch_live_number(selected_rid)
            if num_data:
                full_number = str(num_data.get("full_number", "")).lstrip('+')
                country = str(num_data.get("country", "Unknown"))
                operator = str(num_data.get("operator", "Unknown"))
                fetched_numbers.append((full_number, country, operator))
                if user_id and full_number:
                    user_active_sessions[str(full_number)] = user_id

    if not fetched_numbers:
        return (
            "❌ <b>Out of stock in these ranges. Please try again.</b>",
            {"inline_keyboard": [[{"text": "◀️ BACK", "callback_data": f"srv_{provider}_{sid_short}"}]]}
        )

    update_daily_stat("numbers", len(fetched_numbers))
    save_local_data()

    srv_emoji, srv_short = get_service_display(full_sid)
    code, flag, country_name, cshort = get_country_info(c_code)

    country_line = f"{flag} {sb(country_name.upper())} • {sb(srv_short)} {srv_emoji}"

    if not expire_seconds:
        expire_seconds = get_number_expire_minutes() * 60
    expire_time = time.time() + expire_seconds
    timer_str = format_countdown(expire_seconds)

    number_list = [f[0] for f in fetched_numbers]
    msg = build_number_msg(sid_short, country_line, number_list, timer_str)
    markup = build_number_keyboard(sid_short, number_list, otp_button_link, provider=provider, c_code=c_code)

    return msg, markup, expire_time, number_list, country_line

# ══════════════════════════════════════════════════════
#  BROADCAST WORKER
# ══════════════════════════════════════════════════════
def broadcast_worker(from_chat_id, message_id, target_msg_id):
    users = get_all_user_ids()
    success_count = 0
    for uid in users:
        try:
            res = copy_message(uid, from_chat_id, message_id)
            if res and res.get("ok"):
                success_count += 1
            time.sleep(0.05)
        except:
            pass
    send_message(
        from_chat_id,
        f"✅ <b>Broadcast Completed!</b>\nSent to <b>{success_count}</b> / <b>{len(users)}</b> users."
    )
    if target_msg_id:
        edit_message(from_chat_id, target_msg_id,
                     get_owner_panel_text(), reply_markup=get_admin_inline_keyboard())

# ══════════════════════════════════════════════════════
#  MESSAGE HANDLER
# ══════════════════════════════════════════════════════
def handle_message(message):
    global waiting_for_firebase, current_db_mode, db_firebase, user_states
    global voltx_keys, v4_keys, v4_cookie, force_join_channels, otp_forward_groups, otp_button_link, bot_settings

    if message.get("chat", {}).get("type") != "private":
        return

    chat_id    = message["chat"]["id"]
    user_id    = message["from"]["id"]
    text       = message.get("text", "")
    message_id = message["message_id"]
    first_name = message["from"].get("first_name", "User")

    # Admin BACK button
    if text == "🔙 BACK" and user_id == ADMIN_ID:
        send_message(chat_id, "❌ <b>Action Cancelled!</b>",
                     reply_markup=get_main_keyboard(user_id))
        if user_id in user_states:
            del user_states[user_id]
        send_message(chat_id, get_owner_panel_text(), reply_markup=get_admin_inline_keyboard())
        return

    # Chat shared (group selection)
    if "chat_shared" in message:
        shared_chat_id = message["chat_shared"]["chat_id"]
        if user_id == ADMIN_ID and user_id in user_states:
            state_data = user_states[user_id]
            state = state_data.get("state")
            target_msg_id = state_data.get("msg_id")
            send_message(chat_id, "✅ <b>Selected!</b>", reply_markup=get_main_keyboard(user_id))

            if state == "waiting_otp_group":
                otp_forward_groups.clear()
                otp_forward_groups.append(str(shared_chat_id))
                inv = requests.post(BASE_URL + "exportChatInviteLink",
                                    json={"chat_id": shared_chat_id}).json()
                if inv.get("ok"):
                    otp_button_link = inv["result"]
                save_local_data()
                if target_msg_id:
                    edit_message(chat_id, target_msg_id,
                                 "🔐 <b>OTP GROUP MANAGEMENT</b>",
                                 reply_markup=get_otp_group_keyboard())
                del user_states[user_id]
                return

            elif state == "waiting_dxa_w_group":
                bot_settings["w_group"] = str(shared_chat_id)
                save_local_data()
                if target_msg_id:
                    edit_message(chat_id, target_msg_id,
                                 "🛡️ <b>RAMIM CONTROL PANEL</b>",
                                 reply_markup=dxa_control_keyboard())
                del user_states[user_id]
                return

            elif state == "waiting_fj_channel":
                chat_details = get_chat_details(str(shared_chat_id))
                if chat_details:
                    force_join_channels.append(chat_details)
                    save_local_data()
                    if target_msg_id:
                        edit_message(chat_id, target_msg_id,
                                     "🔗 <b>FORCE JOIN SYSTEM</b>",
                                     reply_markup=get_force_join_keyboard())
                else:
                    if target_msg_id:
                        edit_message(chat_id, target_msg_id,
                                     "❌ <b>Failed! Make sure bot is admin in that channel.</b>",
                                     reply_markup=get_back_only_keyboard())
                del user_states[user_id]
                return

    # Force join check
    if not is_user_joined(user_id):
        fj_msg = (
            f"━━━━━━━━━━━━━━━━━\n"
            f"🔥 <b>{sb('ACCESS REQUIRED')}</b>\n"
            f"━━━━━━━━━━━━━━━━━\n"
            f"🔗 <b>Join all channels below to use this bot.</b>\n"
            f"✅ <b>Then click VERIFY.</b>"
        )
        send_message(chat_id, fj_msg, reply_markup=get_force_join_alert_keyboard())
        return

    # Clear state on main menu buttons
    if text in ["☎️ GET NUMBER", "📊 TRAFFIC", "👥 INVITE", "💰 WALLET", "🏆 LEADERBOARD", "👹 OWNER PANEL"]:
        if user_id in user_states:
            del user_states[user_id]

    # Admin input states
    if user_id == ADMIN_ID and user_id in user_states:
        state_data = user_states[user_id]
        if isinstance(state_data, dict):
            state = state_data.get("state")
            target_msg_id = state_data.get("msg_id")
        else:
            state = state_data
            target_msg_id = None

        if state == "waiting_vk_key":
            voltx_keys.append(text.strip())
            save_local_data()
            if target_msg_id:
                edit_message(chat_id, target_msg_id, "🔑 <b>VOLTX KEY SYSTEM</b>",
                             reply_markup=get_voltx_keys_keyboard())
            del user_states[user_id]
            delete_message(chat_id, message_id)
            return

        elif state == "waiting_v4_key":
            v4_keys.append(text.strip())
            save_local_data()
            if target_msg_id:
                edit_message(chat_id, target_msg_id, "🚀 <b>V4 SMS SETTINGS</b>",
                             reply_markup=get_v4_keys_keyboard())
            del user_states[user_id]
            delete_message(chat_id, message_id)
            return

        elif state == "waiting_v4_cookie":
            v4_cookie = text.strip()
            save_local_data()
            if target_msg_id:
                edit_message(chat_id, target_msg_id, "🚀 <b>V4 SMS SETTINGS</b>",
                             reply_markup=get_v4_keys_keyboard())
            del user_states[user_id]
            delete_message(chat_id, message_id)
            return

        elif state == "waiting_otp_link":
            if text.startswith("http"):
                otp_button_link = text.strip()
                save_local_data()
                if target_msg_id:
                    edit_message(chat_id, target_msg_id, "🔐 <b>OTP GROUP MANAGEMENT</b>",
                                 reply_markup=get_otp_group_keyboard())
            else:
                if target_msg_id:
                    edit_message(chat_id, target_msg_id,
                                 "❌ <b>Invalid URL. Must start with http/https.</b>",
                                 reply_markup=get_back_only_keyboard())
            del user_states[user_id]
            delete_message(chat_id, message_id)
            return

        elif state == "waiting_main_channel_link":
            if text.startswith("http"):
                bot_settings["main_channel_link"] = text.strip()
                save_local_data()
                if target_msg_id:
                    edit_message(chat_id, target_msg_id, "🔐 <b>OTP GROUP MANAGEMENT</b>",
                                 reply_markup=get_otp_group_keyboard())
            else:
                if target_msg_id:
                    edit_message(chat_id, target_msg_id,
                                 "❌ <b>Invalid URL. Must start with http/https.</b>",
                                 reply_markup=get_back_only_keyboard())
            del user_states[user_id]
            delete_message(chat_id, message_id)
            return

        elif state == "waiting_broadcast":
            if target_msg_id:
                edit_message(chat_id, target_msg_id, "⏳ <b>Broadcasting…</b>")
            threading.Thread(
                target=broadcast_worker,
                args=(chat_id, message_id, target_msg_id), daemon=True
            ).start()
            del user_states[user_id]
            return

        elif state == "waiting_firebase":
            try:
                if "document" in message:
                    file_id = message["document"]["file_id"]
                    file_info = requests.get(BASE_URL + f"getFile?file_id={file_id}").json()
                    file_path = file_info["result"]["file_path"]
                    file_url = f"https://api.telegram.org/file/bot{BOT_TOKEN}/{file_path}"
                    text = requests.get(file_url).text
                text = text.replace("\u201c", '"').replace("\u201d", '"').replace("\u2018", "'").replace("\u2019", "'")
                firebase_cred = json.loads(text)
                with open("temp_firebase.json", "w") as f:
                    json.dump(firebase_cred, f)
                try:
                    if not firebase_admin._apps:
                        firebase_admin.initialize_app(credentials.Certificate("temp_firebase.json"))
                    db_firebase = firestore.client()
                    current_db_mode = "firebase"
                    waiting_for_firebase = False
                    try:
                        local_users = set()
                        if os.path.exists(USERS_LIST_FILE):
                            with open(USERS_LIST_FILE, "r") as lf:
                                local_users = set(json.load(lf))
                        docs = db_firebase.collection('users').select([]).stream()
                        fb_users = set(int(doc.id) for doc in docs)
                        combined = local_users.union(fb_users)
                        if len(combined) > len(local_users):
                            with open(USERS_LIST_FILE, "w") as lf:
                                json.dump(list(combined), lf)
                    except Exception as e:
                        print(f"User Sync Error: {e}")
                    try:
                        config_ref = db_firebase.collection('settings').document('bot_config')
                        doc = config_ref.get()
                        if not doc.exists:
                            config_ref.set({
                                "bot_settings": bot_settings,
                                "force_join_status": force_join_status,
                                "force_join_channels": force_join_channels,
                                "otp_forward_groups": otp_forward_groups,
                                "otp_button_link": otp_button_link,
                                "voltx_keys": voltx_keys,
                                "voltx_auto_mode": voltx_auto_mode,
                                "v4_keys": v4_keys,
                                "v4_auto_mode": v4_auto_mode,
                                "v4_cookie": v4_cookie,
                            })
                        else:
                            data = doc.to_dict()
                            if "bot_settings" in data:        bot_settings.update(data["bot_settings"])
                            if "force_join_status" in data:   force_join_status = data["force_join_status"]
                            if "force_join_channels" in data: force_join_channels = data["force_join_channels"]
                            if "otp_forward_groups" in data:  otp_forward_groups = data["otp_forward_groups"]
                            if "otp_button_link" in data:     otp_button_link = data["otp_button_link"]
                            if "voltx_keys" in data:          voltx_keys = data["voltx_keys"]
                            if "voltx_auto_mode" in data:     voltx_auto_mode = data["voltx_auto_mode"]
                            if "v4_keys" in data:             v4_keys = data["v4_keys"]
                            if "v4_auto_mode" in data:        v4_auto_mode = data["v4_auto_mode"]
                            if "v4_cookie" in data:           v4_cookie = data["v4_cookie"]
                            save_local_data()
                    except:
                        pass
                    if target_msg_id:
                        edit_message(chat_id, target_msg_id,
                                     "⏳ <b>Syncing SQLite → Firebase…</b>")
                    migrate_sqlite_to_firebase()
                    if target_msg_id:
                        edit_message(chat_id, target_msg_id,
                                     get_owner_panel_text(),
                                     reply_markup=get_admin_inline_keyboard())
                    send_message(chat_id, "✅ <b>Firebase connected & synced!</b>")
                except Exception as e:
                    if target_msg_id:
                        edit_message(chat_id, target_msg_id,
                                     f"❌ <b>Firebase failed:</b>\n<code>{html.escape(str(e))}</code>",
                                     reply_markup=get_back_only_keyboard())
            except Exception:
                if target_msg_id:
                    edit_message(chat_id, target_msg_id,
                                 "⚠️ <b>Invalid JSON. Upload the .json file directly.</b>",
                                 reply_markup=get_back_only_keyboard())
            del user_states[user_id]
            delete_message(chat_id, message_id)
            return

        elif isinstance(state, str) and state.startswith("waiting_withdraw_amount_"):
            method = state[24:]
            user_data = get_user(user_id)
            bal = user_data.get("balance", 0)
            min_w = bot_settings.get("min_withdraw", 10.0)
            try:
                amount = float(text.strip())
                if amount < min_w:
                    if target_msg_id:
                        edit_message(chat_id, target_msg_id,
                                     f"❌ <b>Minimum withdraw is {min_w} BDT.</b>",
                                     reply_markup=get_back_only_keyboard())
                elif amount > bal:
                    if target_msg_id:
                        edit_message(chat_id, target_msg_id,
                                     f"❌ <b>Insufficient balance! You have {bal:.2f} BDT.</b>",
                                     reply_markup=get_back_only_keyboard())
                else:
                    user_states[user_id] = {
                        "state": f"waiting_withdraw_number_{method}_{amount}",
                        "msg_id": target_msg_id,
                    }
                    if target_msg_id:
                        edit_message(chat_id, target_msg_id,
                                     f"✅ <b>Amount:</b> {amount:.2f} BDT\n"
                                     f"💳 <b>Method:</b> {method}\n"
                                     f"📱 <b>Send your {method} account number:</b>",
                                     reply_markup=get_back_only_keyboard())
            except ValueError:
                if target_msg_id:
                    edit_message(chat_id, target_msg_id,
                                 "❌ <b>Invalid amount. Numbers only.</b>",
                                 reply_markup=get_back_only_keyboard())
            delete_message(chat_id, message_id)
            return

        elif isinstance(state, str) and state.startswith("waiting_withdraw_number_"):
            parts = state.split("_")
            method = parts[3]
            amount = float(parts[4])
            user_data = get_user(user_id)
            bal = user_data.get("balance", 0)
            if bal < amount:
                if target_msg_id:
                    edit_message(chat_id, target_msg_id, "❌ <b>Insufficient balance!</b>",
                                 reply_markup=get_main_keyboard(user_id))
            else:
                account_number = text.strip()
                update_user_stats(user_id, -amount, 0)
                w_group = bot_settings.get("w_group", "")
                if w_group:
                    w_msg = (
                        f"━━━━━━━━━━━━━━━━━\n"
                        f"🆕 <b>{sb('NEW WITHDRAW REQUEST')}</b>\n"
                        f"━━━━━━━━━━━━━━━━━\n"
                        f"👤 <b>User:</b> <a href='tg://user?id={user_id}'>{html.escape(first_name)}</a>\n"
                        f"🆔 <b>ID:</b> <code>{user_id}</code>\n"
                        f"💵 <b>Amount:</b> <b>{amount:.2f} BDT</b>\n"
                        f"💳 <b>Method:</b> {method}\n"
                        f"📱 <b>Number:</b> <code>{account_number}</code>\n"
                        f"━━━━━━━━━━━━━━━━━"
                    )
                    w_markup = {"inline_keyboard": [[
                        {"text": "✅ APPROVE", "callback_data": f"admin_w_approve_{user_id}_{amount}_{account_number}"},
                        {"text": "❌ REJECT",  "callback_data": f"admin_w_reject_{user_id}_{amount}_{account_number}"},
                    ]]}
                    send_message(w_group, w_msg, reply_markup=w_markup)
                success_msg = (
                    f"━━━━━━━━━━━━━━━━━\n"
                    f"🎉 <b>{sb('WITHDRAW SUBMITTED')}</b>\n"
                    f"━━━━━━━━━━━━━━━━━\n"
                    f"💵 <b>Amount:</b> {amount:.2f} BDT\n"
                    f"💳 <b>Method:</b> {method}\n"
                    f"📱 <b>Number:</b> <code>{account_number}</code>\n"
                    f"━━━━━━━━━━━━━━━━━"
                )
                if target_msg_id:
                    delete_message(chat_id, target_msg_id)
                send_message(chat_id, success_msg, reply_markup=get_main_keyboard(user_id))
            del user_states[user_id]
            delete_message(chat_id, message_id)
            return

        elif state == "waiting_dxa_ref_r":
            try:
                bot_settings["refer_reward"] = float(text.strip())
                save_local_data()
                if target_msg_id:
                    edit_message(chat_id, target_msg_id, "🛡️ <b>RAMIM CONTROL</b>",
                                 reply_markup=dxa_control_keyboard())
            except ValueError:
                pass
            del user_states[user_id]
            delete_message(chat_id, message_id)
            return

        elif state == "waiting_dxa_min_w":
            try:
                bot_settings["min_withdraw"] = float(text.strip())
                save_local_data()
                if target_msg_id:
                    edit_message(chat_id, target_msg_id, "🛡️ <b>RAMIM CONTROL</b>",
                                 reply_markup=dxa_control_keyboard())
            except ValueError:
                pass
            del user_states[user_id]
            delete_message(chat_id, message_id)
            return

        elif state == "waiting_dxa_cool":
            try:
                bot_settings["cooldown"] = int(text.strip())
                save_local_data()
                if target_msg_id:
                    edit_message(chat_id, target_msg_id, "🛡️ <b>RAMIM CONTROL</b>",
                                 reply_markup=dxa_control_keyboard())
            except ValueError:
                pass
            del user_states[user_id]
            delete_message(chat_id, message_id)
            return

        elif state == "waiting_dxa_num_req":
            try:
                bot_settings["num_req"] = int(text.strip())
                save_local_data()
                if target_msg_id:
                    edit_message(chat_id, target_msg_id, "🛡️ <b>RAMIM CONTROL</b>",
                                 reply_markup=dxa_control_keyboard())
            except ValueError:
                pass
            del user_states[user_id]
            delete_message(chat_id, message_id)
            return

        elif state == "waiting_w_method":
            bot_settings["w_methods"].append(text.strip())
            save_local_data()
            if target_msg_id:
                edit_message(chat_id, target_msg_id, "💳 <b>WITHDRAW METHODS</b>",
                             reply_markup=dxa_manage_w_methods_keyboard())
            del user_states[user_id]
            delete_message(chat_id, message_id)
            return

        elif state == "waiting_dxa_def_rate":
            try:
                bot_settings["otp_default_rate"] = float(text.strip())
                save_local_data()
                if target_msg_id:
                    edit_message(chat_id, target_msg_id, "💰 <b>OTP REWARD CONTROL</b>",
                                 reply_markup=dxa_otp_control_keyboard())
            except ValueError:
                pass
            del user_states[user_id]
            delete_message(chat_id, message_id)
            return

        elif state == "waiting_dxa_srv_rate":
            try:
                parts = text.split("-")
                srv_name = parts[0].strip()
                srv_rate = float(parts[1].strip())
                bot_settings["otp_service_rates"][srv_name] = srv_rate
                save_local_data()
                if target_msg_id:
                    edit_message(chat_id, target_msg_id, "💰 <b>OTP REWARD CONTROL</b>",
                                 reply_markup=dxa_otp_control_keyboard())
            except Exception:
                send_message(chat_id,
                             "❌ Invalid format. Use: <code>ServiceName - Rate</code>\n"
                             "Example: <code>Telegram - 5.0</code>")
            del user_states[user_id]
            delete_message(chat_id, message_id)
            return

        elif state == "waiting_uc_id":
            try:
                target_uid = int(text.strip())
                target_data = get_user(target_uid)
                if target_data:
                    msg = (
                        f"━━━━━━━━━━━━━━━━━\n"
                        f"👤 <b>{sb('USER PROFILE')}</b>\n"
                        f"━━━━━━━━━━━━━━━━━\n"
                        f"<b>Name:</b> {html.escape(target_data['first_name'])}\n"
                        f"<b>ID:</b> <code>{target_uid}</code>\n"
                        f"<b>Balance:</b> {target_data['balance']:.2f} BDT\n"
                        f"<b>Invites:</b> {target_data['total_invites']}\n"
                        f"━━━━━━━━━━━━━━━━━"
                    )
                    if target_msg_id:
                        edit_message(chat_id, target_msg_id, msg,
                                     reply_markup=get_user_profile_keyboard(target_uid))
                else:
                    if target_msg_id:
                        edit_message(chat_id, target_msg_id,
                                     "❌ <b>User not found!</b>",
                                     reply_markup=get_user_control_keyboard())
            except ValueError:
                if target_msg_id:
                    edit_message(chat_id, target_msg_id,
                                 "❌ <b>Invalid User ID!</b>",
                                 reply_markup=get_user_control_keyboard())
            del user_states[user_id]
            delete_message(chat_id, message_id)
            return

        elif isinstance(state, str) and state.startswith("waiting_uc_balance_"):
            target_uid = int(state[19:])
            try:
                amount_to_add = float(text.strip())
                update_user_stats(target_uid, amount_to_add, 0)
                target_data = get_user(target_uid)
                msg = (
                    f"✅ <b>Balance Updated!</b>\n\n"
                    f"👤 <b>Name:</b> {html.escape(target_data['first_name'])}\n"
                    f"💵 <b>New Balance:</b> {target_data['balance']:.2f} BDT"
                )
                if target_msg_id:
                    edit_message(chat_id, target_msg_id, msg,
                                 reply_markup=get_user_profile_keyboard(target_uid))
            except ValueError:
                if target_msg_id:
                    edit_message(chat_id, target_msg_id,
                                 "❌ <b>Invalid amount! Use numbers (e.g. 50 or -10).</b>",
                                 reply_markup=get_user_profile_keyboard(target_uid))
            del user_states[user_id]
            delete_message(chat_id, message_id)
            return

    # ── Non-admin user withdraw input states ──
    if user_id in user_states:
        state_data = user_states[user_id]
        state = state_data.get("state") if isinstance(state_data, dict) else state_data
        target_msg_id = state_data.get("msg_id") if isinstance(state_data, dict) else None

        if isinstance(state, str) and state.startswith("waiting_withdraw_amount_"):
            method = state[24:]
            user_data = get_user(user_id)
            bal = user_data.get("balance", 0)
            min_w = bot_settings.get("min_withdraw", 10.0)
            try:
                amount = float(text.strip())
                if amount < min_w:
                    if target_msg_id:
                        edit_message(chat_id, target_msg_id,
                                     f"❌ <b>Minimum withdraw is {min_w} BDT.</b>",
                                     reply_markup={"inline_keyboard": [[{"text": "❌ CLOSE", "callback_data": "close_panel"}]]})
                elif amount > bal:
                    if target_msg_id:
                        edit_message(chat_id, target_msg_id,
                                     f"❌ <b>Insufficient balance! You have {bal:.2f} BDT.</b>",
                                     reply_markup={"inline_keyboard": [[{"text": "❌ CLOSE", "callback_data": "close_panel"}]]})
                else:
                    user_states[user_id] = {
                        "state": f"waiting_withdraw_number_{method}_{amount}",
                        "msg_id": target_msg_id,
                    }
                    if target_msg_id:
                        edit_message(chat_id, target_msg_id,
                                     f"✅ <b>Amount:</b> {amount:.2f} BDT\n"
                                     f"💳 <b>Method:</b> {method}\n"
                                     f"📱 <b>Send your {method} account number:</b>",
                                     reply_markup={"inline_keyboard": [[{"text": "❌ CLOSE", "callback_data": "close_panel"}]]})
            except ValueError:
                if target_msg_id:
                    edit_message(chat_id, target_msg_id,
                                 "❌ <b>Invalid amount. Numbers only.</b>",
                                 reply_markup={"inline_keyboard": [[{"text": "❌ CLOSE", "callback_data": "close_panel"}]]})
            delete_message(chat_id, message_id)
            return

        elif isinstance(state, str) and state.startswith("waiting_withdraw_number_"):
            parts = state.split("_")
            method = parts[3]
            amount = float(parts[4])
            user_data = get_user(user_id)
            bal = user_data.get("balance", 0)
            if bal < amount:
                if target_msg_id:
                    edit_message(chat_id, target_msg_id, "❌ <b>Insufficient balance!</b>")
            else:
                account_number = text.strip()
                update_user_stats(user_id, -amount, 0)
                w_group = bot_settings.get("w_group", "")
                if w_group:
                    w_msg = (
                        f"━━━━━━━━━━━━━━━━━\n"
                        f"🆕 <b>{sb('NEW WITHDRAW REQUEST')}</b>\n"
                        f"━━━━━━━━━━━━━━━━━\n"
                        f"👤 <b>User:</b> <a href='tg://user?id={user_id}'>{html.escape(first_name)}</a>\n"
                        f"🆔 <b>ID:</b> <code>{user_id}</code>\n"
                        f"💵 <b>Amount:</b> <b>{amount:.2f} BDT</b>\n"
                        f"💳 <b>Method:</b> {method}\n"
                        f"📱 <b>Number:</b> <code>{account_number}</code>\n"
                        f"━━━━━━━━━━━━━━━━━"
                    )
                    w_markup = {"inline_keyboard": [[
                        {"text": "✅ APPROVE", "callback_data": f"admin_w_approve_{user_id}_{amount}_{account_number}"},
                        {"text": "❌ REJECT",  "callback_data": f"admin_w_reject_{user_id}_{amount}_{account_number}"},
                    ]]}
                    send_message(w_group, w_msg, reply_markup=w_markup)
                success_msg = (
                    f"━━━━━━━━━━━━━━━━━\n"
                    f"🎉 <b>{sb('WITHDRAW SUBMITTED')}</b>\n"
                    f"━━━━━━━━━━━━━━━━━\n"
                    f"💵 <b>Amount:</b> {amount:.2f} BDT\n"
                    f"💳 <b>Method:</b> {method}\n"
                    f"📱 <b>Number:</b> <code>{account_number}</code>\n"
                    f"━━━━━━━━━━━━━━━━━"
                )
                if target_msg_id:
                    delete_message(chat_id, target_msg_id)
                send_message(chat_id, success_msg, reply_markup=get_main_keyboard(user_id))
            del user_states[user_id]
            delete_message(chat_id, message_id)
            return

    # ── Main menu flow ──
    is_new_user = (get_user(user_id) is None)
    add_user(user_id, first_name)
    user_data = get_user(user_id)

    # /start
    if text.startswith("/start"):
        parts = text.split()
        if len(parts) > 1:
            param = parts[1]
            if param.startswith("alloc_"):
                try:
                    tokens = param.split("_")
                    if len(tokens) >= 4 and tokens[1] in ("voltx", "v4"):
                        provider = tokens[1]
                        req_range = tokens[2]
                        req_sid = "_".join(tokens[3:])
                    else:
                        provider = "voltx"
                        _, req_range, req_sid = param.split("_", 2)

                    last_req = user_cooldowns.get(user_id, 0)
                    now = time.time()
                    cd = bot_settings.get("cooldown", 0)
                    if now - last_req < cd:
                        send_message(
                            chat_id,
                            f"⌛ <b>Please wait {int(cd - (now - last_req))}s before requesting again.</b>"
                        )
                        return
                    user_cooldowns[user_id] = now
                    wait_msg = send_message(
                        chat_id,
                        f"⏳ <b>Fetching number for {req_sid.title().replace('_', ' ')}…</b>"
                    )
                    result = get_number_allocation_content(provider, req_sid, req_range, user_id=user_id)
                    if len(result) == 5:
                        msg, markup, expire_time, number_list, country_line = result
                    else:
                        msg, markup = result
                        expire_time, number_list, country_line = None, [], ""
                    if wait_msg and "result" in wait_msg:
                        wm_id = wait_msg["result"]["message_id"]
                        edit_message(chat_id, wm_id, msg, reply_markup=markup)
                        if expire_time and number_list:
                            key = f"{chat_id}_{wm_id}"
                            active_number_countdowns[key] = (
                                chat_id, wm_id, expire_time, number_list, req_sid, country_line, provider, req_range
                            )
                    else:
                        sent = send_message(chat_id, msg, reply_markup=markup)
                        if sent and expire_time and number_list:
                            sm_id = sent.get("result", {}).get("message_id")
                            if sm_id:
                                key = f"{chat_id}_{sm_id}"
                                active_number_countdowns[key] = (
                                    chat_id, sm_id, expire_time, number_list, req_sid, country_line, provider, req_range
                                )
                    return
                except Exception:
                    pass
            else:
                try:
                    inviter_id = int(param)
                    if is_new_user and inviter_id != user_id and get_user(inviter_id):
                        ref_amount = bot_settings.get("refer_reward", 0.2)
                        update_user_stats(inviter_id, ref_amount, 1)
                        send_message(
                            inviter_id,
                            f"🎉 <b>New Referral!</b>\nYou received <b>{ref_amount} BDT</b>!"
                        )
                except ValueError:
                    pass

        welcome = (
            f"⚜️ ━━━━━━━━━━━━━━━━━ ⚜️\n"
            f"♾️ <b>{sb('Infinity')} ✘ {sb('Number Bot')}</b>\n"
            f"⚜️ ━━━━━━━━━━━━━━━━━ ⚜️\n"
            f"👾 <b>{sb('Welcome')} • {html.escape(str(first_name))}</b>\n"
            f"🔻 <b>{sb('Get Premium Numbers')}</b> 🔻"
        )
        send_message(chat_id, welcome, reply_markup=get_main_keyboard(user_id))

    elif text == "☎️ GET NUMBER":
        select_txt = (
            f"⚜️ ━━━━━━━━━━━━━━━━━ ⚜️\n"
            f"☎️ <b>{sb('SELECT SERVER')}</b>\n"
            f"⚜️ ━━━━━━━━━━━━━━━━━ ⚜️\n"
            f"🔻 <b>{sb('Choose A Server Below')}</b> 🔻"
        )
        send_message(chat_id, select_txt, reply_markup=get_provider_select_keyboard())

    elif text == "📊 TRAFFIC":
        msg, markup = get_live_traffic_content()
        send_message(chat_id, msg, reply_markup=markup)

    elif text == "👥 INVITE":
        invite_link = f"https://t.me/{BOT_USERNAME}?start={user_id}"
        ref_reward = bot_settings.get("refer_reward", 0.2)
        msg = (
            f"━━━━━━━━━━━━━━━━━\n"
            f"👥 <b>{sb('REFERRAL PROGRAM')}</b>\n"
            f"━━━━━━━━━━━━━━━━━\n"
            f"🔗 <b>Your Invite Link:</b>\n"
            f"<code>{invite_link}</code>\n"
            f"— — — — — — — — —\n"
            f"🎁 <b>PER INVITE:</b>  <b>{ref_reward} TK</b>\n"
            f"📊 <b>TOTAL INVITES:</b>  <b>{user_data['total_invites']}</b>\n"
            f"━━━━━━━━━━━━━━━━━"
        )
        send_message(chat_id, msg, reply_markup={"inline_keyboard": [[
            {"text": "📋 COPY LINK", "copy_text": {"text": invite_link}}
        ]]})

    elif text == "💰 WALLET":
        wallet_txt = (
            f"━━━━━━━━━━━━━━━━━\n"
            f"💰 <b>{sb('YOUR WALLET')}</b>\n"
            f"━━━━━━━━━━━━━━━━━\n"
            f"👤 <b>NAME</b>    ➜  {html.escape(str(first_name))}\n"
            f"🆔 <b>ID</b>      ➜  <code>{user_id}</code>\n"
            f"💵 <b>BALANCE</b> ➜  <b>{user_data['balance']:.2f} BDT</b>\n"
            f"━━━━━━━━━━━━━━━━━\n"
            f"💳 <b>WITHDRAW METHODS:</b>"
        )
        kb = {"inline_keyboard": []}
        for method in bot_settings.get("w_methods", []):
            kb["inline_keyboard"].append([
                {"text": f"💸 {method}", "callback_data": f"user_withdraw_{method}"}
            ])
        send_message(chat_id, wallet_txt, reply_markup=kb)

    elif text == "🏆 LEADERBOARD":
        send_message(chat_id, get_leaderboard_text(), reply_markup=get_leaderboard_keyboard())

    elif text == "👹 OWNER PANEL":
        if user_id == ADMIN_ID:
            send_message(chat_id, get_owner_panel_text(), reply_markup=get_admin_inline_keyboard())
        else:
            send_message(chat_id, "⚠️ <b>Access Denied!</b>")

# ══════════════════════════════════════════════════════
#  CALLBACK HANDLER
# ══════════════════════════════════════════════════════
def handle_callback(callback_query):
    global user_states, voltx_auto_mode, v4_auto_mode, current_db_mode, force_join_status
    global force_join_channels, voltx_keys, v4_keys, v4_cookie, otp_forward_groups, bot_settings

    query_id   = callback_query["id"]
    user_id    = callback_query["from"]["id"]
    data       = callback_query["data"]
    chat_id    = callback_query["message"]["chat"]["id"]
    message_id = callback_query["message"]["message_id"]

    # Force join check
    if data == "check_fj_joined":
        if is_user_joined(user_id):
            delete_message(chat_id, message_id)
            send_message(chat_id, "✅ <b>Verified! You can now use the bot.</b>",
                         reply_markup=get_main_keyboard(user_id))
        else:
            answer_callback_query(query_id, "❌ You haven't joined all channels!", show_alert=True)
        return

    if not is_user_joined(user_id):
        answer_callback_query(query_id, "⚠️ Join channels first!", show_alert=True)
        return

    if data == "refresh_traffic":
        msg, markup = get_live_traffic_content()
        edit_message(chat_id, message_id, msg, reply_markup=markup)
        answer_callback_query(query_id, "🔄 Refreshed!")
        return

    if data == "back_to_providers":
        select_txt = (
            f"⚜️ ━━━━━━━━━━━━━━━━━ ⚜️\n"
            f"☎️ <b>{sb('SELECT SERVER')}</b>\n"
            f"⚜️ ━━━━━━━━━━━━━━━━━ ⚜️\n"
            f"🔻 <b>{sb('Choose A Server Below')}</b> 🔻"
        )
        edit_message(chat_id, message_id, select_txt, reply_markup=get_provider_select_keyboard())
        answer_callback_query(query_id)
        return

    if data == "provider_voltx":
        msg, markup = get_services_content("voltx")
        edit_message(chat_id, message_id, msg, reply_markup=markup)
        answer_callback_query(query_id)
        return

    if data == "provider_v4":
        msg, markup = get_services_content("v4")
        edit_message(chat_id, message_id, msg, reply_markup=markup)
        answer_callback_query(query_id)
        return

    if data.startswith("back_to_services_"):
        provider = data[17:]
        msg, markup = get_services_content(provider)
        edit_message(chat_id, message_id, msg, reply_markup=markup)
        answer_callback_query(query_id)
        return

    if data == "back_to_services":
        msg, markup = get_services_content("voltx")
        edit_message(chat_id, message_id, msg, reply_markup=markup)
        answer_callback_query(query_id)
        return

    if data == "cancel_number":
        key = f"{chat_id}_{message_id}"
        if key in active_number_countdowns:
            del active_number_countdowns[key]
        delete_message(chat_id, message_id)
        answer_callback_query(query_id, "🆗 Cancelled!")
        return

    if data.startswith("same_num_"):
        parts = data.split("_")
        if len(parts) >= 5 and parts[2] in ("voltx", "v4"):
            provider = parts[2]
            sid_short = parts[3]
            c_code = parts[4]
            last_req = user_cooldowns.get(user_id, 0)
            now = time.time()
            cd = bot_settings.get("cooldown", 0)
            if now - last_req < cd:
                answer_callback_query(query_id, f"⌛ Wait {int(cd - (now - last_req))}s", show_alert=True)
                return
            user_cooldowns[user_id] = now
            answer_callback_query(query_id, "♻️ Getting new number…")
            edit_message(chat_id, message_id, "⏳ <b>Fetching new number…</b>")
            result = get_number_allocation_content(provider, sid_short, c_code, user_id=user_id)
            if len(result) == 5:
                msg, markup, expire_time, number_list, country_line = result
            else:
                msg, markup = result
                expire_time, number_list, country_line = None, [], ""
            edit_message(chat_id, message_id, msg, reply_markup=markup)
            if expire_time and number_list:
                key = f"{chat_id}_{message_id}"
                active_number_countdowns[key] = (
                    chat_id, message_id, expire_time, number_list, sid_short, country_line, provider, c_code
                )
        else:
            answer_callback_query(query_id, "♻️ Select service…")
            msg, markup = get_services_content("voltx")
            edit_message(chat_id, message_id, msg, reply_markup=markup)
        return

    if data.startswith("srv_"):
        parts = data.split("_", 2)
        if len(parts) == 3 and parts[1] in ("voltx", "v4"):
            provider, sid_short = parts[1], parts[2]
        else:
            provider, sid_short = "voltx", data[4:]
        msg, markup, err = get_countries_content(provider, sid_short)
        if err:
            answer_callback_query(query_id, err, show_alert=True)
        else:
            edit_message(chat_id, message_id, msg, reply_markup=markup)
            answer_callback_query(query_id)
        return

    if data.startswith("cc_"):
        parts = data.split("_")
        if len(parts) >= 4 and parts[1] in ("voltx", "v4"):
            provider = parts[1]
            sid_short = parts[2]
            c_code = parts[3]
        else:
            provider = "voltx"
            sid_short = parts[1]
            c_code = parts[2]

        last_req = user_cooldowns.get(user_id, 0)
        now = time.time()
        cd = bot_settings.get("cooldown", 0)
        if now - last_req < cd:
            answer_callback_query(
                query_id, f"⌛ Wait {int(cd - (now - last_req))}s", show_alert=True
            )
            return
        user_cooldowns[user_id] = now
        answer_callback_query(query_id, "⏳ Allocating number…")
        edit_message(chat_id, message_id, "⏳ <b>Fetching best range…</b>")
        result = get_number_allocation_content(provider, sid_short, c_code, user_id=user_id)
        if len(result) == 5:
            msg, markup, expire_time, number_list, country_line = result
        else:
            msg, markup = result
            expire_time, number_list, country_line = None, [], ""
        edit_message(chat_id, message_id, msg, reply_markup=markup)
        if expire_time and number_list:
            key = f"{chat_id}_{message_id}"
            active_number_countdowns[key] = (
                chat_id, message_id, expire_time, number_list, sid_short, country_line, provider, c_code
            )
        return

    if data == "refresh_leaderboard":
        edit_message(chat_id, message_id, get_leaderboard_text(),
                     reply_markup=get_leaderboard_keyboard())
        answer_callback_query(query_id, "🔄 Refreshed!")
        return

    # Withdraw user flow
    if data.startswith("user_withdraw_"):
        method = data[14:]
        user_data = get_user(user_id)
        bal = user_data.get("balance", 0)
        min_w = bot_settings.get("min_withdraw", 10.0)
        if bal < min_w:
            answer_callback_query(
                query_id,
                f"❌ Minimum withdraw: {min_w} BDT. Balance: {bal:.2f} BDT.",
                show_alert=True
            )
            return
        user_states[user_id] = {
            "state": f"waiting_withdraw_amount_{method}", "msg_id": message_id
        }
        edit_message(
            chat_id, message_id,
            f"💸 <b>WITHDRAW via {method}</b>\n\n"
            f"💵 <b>Balance:</b> {bal:.2f} BDT\n"
            f"💬 <b>Enter amount to withdraw:</b>",
            reply_markup={"inline_keyboard": [[{"text": "❌ CLOSE", "callback_data": "close_panel"}]]}
        )
        answer_callback_query(query_id)
        return

    if data == "close_panel":
        if user_id in user_states:
            del user_states[user_id]
        answer_callback_query(query_id, "Closed")
        delete_message(chat_id, message_id)
        return

    # ── Admin-only below ──
    if user_id != ADMIN_ID:
        answer_callback_query(query_id, "⚠️ Access Denied!", show_alert=True)
        return

    # Withdraw approve/reject
    if data.startswith("admin_w_approve_") or data.startswith("admin_w_reject_"):
        parts = data.split("_")
        action = parts[2]
        req_user_id = int(parts[3])
        amount = float(parts[4])
        acc_number = parts[5]
        masked = f"{acc_number[:3]}***{acc_number[-3:]}" if len(acc_number) >= 6 else acc_number
        msg_text = callback_query.get("message", {}).get("text", "")
        fname_match = re.search(r"User:\s*(.+)", msg_text)
        req_first_name = fname_match.group(1).strip() if fname_match else "User"
        method_match = re.search(r"Method:\s*(.+)", msg_text)
        req_method = method_match.group(1).strip() if method_match else "Unknown"

        if action == "approve":
            send_message(
                req_user_id,
                f"🎉 <b>Withdrawal Approved!</b>\n"
                f"<b>{amount:.2f} BDT</b> sent to <code>{masked}</code>."
            )
            btn_text = "✅ APPROVED BY ADMIN"
        else:
            update_user_stats(req_user_id, amount, 0)
            send_message(
                req_user_id,
                f"⚠️ <b>Withdrawal Rejected!</b>\n"
                f"<b>{amount:.2f} BDT</b> to <code>{masked}</code> was rejected and refunded."
            )
            btn_text = "❌ REJECTED BY ADMIN"

        updated_msg = (
            f"━━━━━━━━━━━━━━━━━\n"
            f"📋 <b>{sb('WITHDRAW PROCESSED')}</b>\n"
            f"━━━━━━━━━━━━━━━━━\n"
            f"👤 <b>User:</b> <a href='tg://user?id={req_user_id}'>{html.escape(req_first_name)}</a>\n"
            f"🆔 <b>ID:</b> <code>{req_user_id}</code>\n"
            f"💵 <b>Amount:</b> {amount:.2f} BDT\n"
            f"💳 <b>Method:</b> {req_method}\n"
            f"📱 <b>Number:</b> <code>{masked}</code>\n"
            f"━━━━━━━━━━━━━━━━━"
        )
        edit_message(chat_id, message_id, updated_msg,
                     reply_markup={"inline_keyboard": [
                         [{"text": btn_text, "callback_data": "ignore_action"}]
                     ]})
        answer_callback_query(query_id, f"Request {action.title()}d!")
        return

    # ── Voltx Manager ──
    if data == "manage_voltx":
        edit_message(chat_id, message_id, "⚡ <b>VOLTX KEY SYSTEM</b>",
                     reply_markup=get_voltx_keys_keyboard())
        answer_callback_query(query_id)
    elif data == "toggle_vk":
        voltx_auto_mode = not voltx_auto_mode
        save_local_data()
        edit_message(chat_id, message_id, "⚡ <b>VOLTX KEY SYSTEM</b>",
                     reply_markup=get_voltx_keys_keyboard())
        answer_callback_query(query_id, f"Voltx: {'ON ✅' if voltx_auto_mode else 'OFF ❌'}")
    elif data == "add_vk":
        user_states[user_id] = {"state": "waiting_vk_key", "msg_id": message_id}
        edit_message(chat_id, message_id, "🔑 <b>Send the new Voltx API Key:</b>",
                     reply_markup=get_back_only_keyboard())
        answer_callback_query(query_id)
    elif data.startswith("del_vk_"):
        idx = int(data[7:])
        if idx < len(voltx_keys):
            if len(voltx_keys) > 1:
                voltx_keys.pop(idx)
                save_local_data()
                edit_message(chat_id, message_id, "⚡ <b>VOLTX KEY SYSTEM</b>",
                             reply_markup=get_voltx_keys_keyboard())
                answer_callback_query(query_id, "🗑️ Key Deleted!")
            else:
                answer_callback_query(query_id, "⚠️ Cannot delete the only key!", show_alert=True)

    # ── V4 SMS Manager ──
    elif data == "manage_v4":
        edit_message(chat_id, message_id, "🚀 <b>V4 SMS SETTINGS</b>",
                     reply_markup=get_v4_keys_keyboard())
        answer_callback_query(query_id)
    elif data == "toggle_v4":
        v4_auto_mode = not v4_auto_mode
        save_local_data()
        edit_message(chat_id, message_id, "🚀 <b>V4 SMS SETTINGS</b>",
                     reply_markup=get_v4_keys_keyboard())
        answer_callback_query(query_id, f"V4 SMS: {'ON ✅' if v4_auto_mode else 'OFF ❌'}")
    elif data == "add_v4k":
        user_states[user_id] = {"state": "waiting_v4_key", "msg_id": message_id}
        edit_message(chat_id, message_id, "🔑 <b>Send the new V4 SMS API Key:</b>",
                     reply_markup=get_back_only_keyboard())
        answer_callback_query(query_id)
    elif data.startswith("del_v4k_"):
        idx = int(data[8:])
        if idx < len(v4_keys):
            if len(v4_keys) > 1:
                v4_keys.pop(idx)
                save_local_data()
                edit_message(chat_id, message_id, "🚀 <b>V4 SMS SETTINGS</b>",
                             reply_markup=get_v4_keys_keyboard())
                answer_callback_query(query_id, "🗑️ V4 Key Deleted!")
            else:
                answer_callback_query(query_id, "⚠️ Cannot delete the only key!", show_alert=True)
    elif data == "edit_v4_cookie":
        user_states[user_id] = {"state": "waiting_v4_cookie", "msg_id": message_id}
        edit_message(
            chat_id, message_id,
            "🍪 <b>Send Radar Cookie string</b>\n"
            "<code>PHPSESSID=...; v4_remember=...</code>",
            reply_markup=get_back_only_keyboard()
        )
        answer_callback_query(query_id)
    elif data == "test_v4k":
        res = v4_api_call({"action": "whoami"})
        if res and res.get("ok"):
            answer_callback_query(query_id, "✅ V4 API Key is ACTIVE!", show_alert=True)
        else:
            answer_callback_query(query_id, "❌ V4 API Key invalid or not set!", show_alert=True)

    # ── Force Join Manager ──
    elif data == "manage_fj":
        edit_message(chat_id, message_id, "🔗 <b>FORCE JOIN SYSTEM</b>",
                     reply_markup=get_force_join_keyboard())
        answer_callback_query(query_id)
    elif data == "toggle_fj":
        force_join_status = not force_join_status
        save_local_data()
        edit_message(chat_id, message_id, "🔗 <b>FORCE JOIN SYSTEM</b>",
                     reply_markup=get_force_join_keyboard())
        answer_callback_query(query_id, f"Force Join: {'ON ✅' if force_join_status else 'OFF ❌'}")
    elif data == "add_fj":
        user_states[user_id] = {"state": "waiting_fj_channel", "msg_id": message_id}
        select_kb = {
            "keyboard": [
                [{"text": "Select Force Join Channel",
                  "request_chat": {"request_id": 3, "chat_is_channel": True}}],
                [{"text": "🔙 BACK"}],
            ],
            "resize_keyboard": True, "one_time_keyboard": True,
        }
        send_message(chat_id,
                     "📢 <b>Select Channel:</b>\n<i>(Bot must be admin there)</i>",
                     reply_markup=select_kb)
        answer_callback_query(query_id)
    elif data.startswith("del_fj_"):
        idx = int(data[7:])
        if idx < len(force_join_channels):
            force_join_channels.pop(idx)
        save_local_data()
        edit_message(chat_id, message_id, "🔗 <b>FORCE JOIN SYSTEM</b>",
                     reply_markup=get_force_join_keyboard())
        answer_callback_query(query_id, "🗑️ Channel Deleted!")

    # ── OTP Group Manager ──
    elif data == "manage_otp_group":
        edit_message(chat_id, message_id, "🔐 <b>OTP GROUP MANAGEMENT</b>",
                     reply_markup=get_otp_group_keyboard())
        answer_callback_query(query_id)
    elif data == "add_otp_group":
        user_states[user_id] = {"state": "waiting_otp_group", "msg_id": message_id}
        select_kb = {
            "keyboard": [
                [{"text": "Select OTP Group",
                  "request_chat": {"request_id": 1, "chat_is_channel": False}}],
                [{"text": "🔙 BACK"}],
            ],
            "resize_keyboard": True, "one_time_keyboard": True,
        }
        send_message(chat_id, "📥 <b>Select OTP Group:</b>", reply_markup=select_kb)
        answer_callback_query(query_id)
    elif data.startswith("del_otp_group_"):
        idx = int(data[14:])
        if idx < len(otp_forward_groups):
            otp_forward_groups.pop(idx)
        save_local_data()
        edit_message(chat_id, message_id, "🔐 <b>OTP GROUP MANAGEMENT</b>",
                     reply_markup=get_otp_group_keyboard())
        answer_callback_query(query_id, "🗑️ Group Deleted!")
    elif data == "edit_otp_link":
        user_states[user_id] = {"state": "waiting_otp_link", "msg_id": message_id}
        edit_message(chat_id, message_id,
                     "🔗 <b>Send the new URL for the OTP inline button:</b>",
                     reply_markup=get_back_only_keyboard())
        answer_callback_query(query_id)
    elif data == "edit_main_channel":
        user_states[user_id] = {"state": "waiting_main_channel_link", "msg_id": message_id}
        edit_message(chat_id, message_id,
                     "📢 <b>Send the URL for the MAIN CHANNEL button:</b>",
                     reply_markup=get_back_only_keyboard())
        answer_callback_query(query_id)

    # ── RAMIM Control ──
    elif data == "dxa_control":
        edit_message(chat_id, message_id, "🛡️ <b>RAMIM CONTROL PANEL</b>",
                     reply_markup=dxa_control_keyboard())
        answer_callback_query(query_id)
    elif data == "dxa_min_w":
        user_states[user_id] = {"state": "waiting_dxa_min_w", "msg_id": message_id}
        edit_message(chat_id, message_id,
                     "💸 <b>Enter new Minimum Withdraw Amount (e.g. 50):</b>",
                     reply_markup=get_back_only_keyboard())
        answer_callback_query(query_id)
    elif data == "dxa_ref_r":
        user_states[user_id] = {"state": "waiting_dxa_ref_r", "msg_id": message_id}
        edit_message(chat_id, message_id,
                     "🎁 <b>Enter new Referral Reward (e.g. 5.0):</b>",
                     reply_markup=get_back_only_keyboard())
        answer_callback_query(query_id)
    elif data == "dxa_otp_control":
        edit_message(chat_id, message_id, "💰 <b>OTP REWARD CONTROL</b>",
                     reply_markup=dxa_otp_control_keyboard())
        answer_callback_query(query_id)
    elif data == "dxa_def_rate":
        user_states[user_id] = {"state": "waiting_dxa_def_rate", "msg_id": message_id}
        edit_message(chat_id, message_id,
                     "💰 <b>Enter new Default OTP Rate (e.g. 0.5):</b>",
                     reply_markup=get_back_only_keyboard())
        answer_callback_query(query_id)
    elif data.startswith("del_srv_rate_"):
        srv_name = data[13:]
        if srv_name in bot_settings["otp_service_rates"]:
            del bot_settings["otp_service_rates"][srv_name]
            save_local_data()
        edit_message(chat_id, message_id, "💰 <b>OTP REWARD CONTROL</b>",
                     reply_markup=dxa_otp_control_keyboard())
        answer_callback_query(query_id, f"🗑️ Rate for {srv_name} deleted!")
    elif data == "dxa_srv_rate":
        user_states[user_id] = {"state": "waiting_dxa_srv_rate", "msg_id": message_id}
        edit_message(
            chat_id, message_id,
            "✏️ <b>Enter Specific Service Rate.</b>\n"
            "Format: <code>ServiceName - Rate</code>\n"
            "Example: <code>Telegram - 2.5</code>",
            reply_markup=get_back_only_keyboard()
        )
        answer_callback_query(query_id)
    elif data == "dxa_cool":
        user_states[user_id] = {"state": "waiting_dxa_cool", "msg_id": message_id}
        edit_message(chat_id, message_id,
                     "⏱️ <b>Enter new Cooldown (seconds, e.g. 10):</b>",
                     reply_markup=get_back_only_keyboard())
        answer_callback_query(query_id)
    elif data == "dxa_num_req":
        user_states[user_id] = {"state": "waiting_dxa_num_req", "msg_id": message_id}
        edit_message(chat_id, message_id,
                     "🔢 <b>How many numbers per request? (e.g. 3):</b>",
                     reply_markup=get_back_only_keyboard())
        answer_callback_query(query_id)
    elif data == "manage_w_methods":
        edit_message(chat_id, message_id, "💳 <b>WITHDRAW METHODS</b>",
                     reply_markup=dxa_manage_w_methods_keyboard())
        answer_callback_query(query_id)
    elif data == "add_w_method":
        user_states[user_id] = {"state": "waiting_w_method", "msg_id": message_id}
        edit_message(chat_id, message_id,
                     "💳 <b>Enter new Withdraw Method Name (e.g. bKash):</b>",
                     reply_markup=get_back_only_keyboard())
        answer_callback_query(query_id)
    elif data.startswith("del_w_method_"):
        idx = int(data[13:])
        if idx < len(bot_settings["w_methods"]):
            bot_settings["w_methods"].pop(idx)
        save_local_data()
        edit_message(chat_id, message_id, "💳 <b>WITHDRAW METHODS</b>",
                     reply_markup=dxa_manage_w_methods_keyboard())
        answer_callback_query(query_id, "🗑️ Method Deleted!")
    elif data == "dxa_w_group":
        user_states[user_id] = {"state": "waiting_dxa_w_group", "msg_id": message_id}
        select_kb = {
            "keyboard": [
                [{"text": "Select Withdraw Group",
                  "request_chat": {"request_id": 2, "chat_is_channel": False}}],
                [{"text": "🔙 BACK"}],
            ],
            "resize_keyboard": True, "one_time_keyboard": True,
        }
        send_message(chat_id, "📤 <b>Select Withdraw Group:</b>", reply_markup=select_kb)
        answer_callback_query(query_id)

    # ── Broadcast ──
    elif data == "broadcast_menu":
        user_states[user_id] = {"state": "waiting_broadcast", "msg_id": message_id}
        edit_message(
            chat_id, message_id,
            "📣 <b>BROADCAST SYSTEM</b>\n\nSend any message to broadcast to all users.",
            reply_markup=get_back_only_keyboard()
        )
        answer_callback_query(query_id)

    # ── Firebase Upload ──
    elif data == "upload_firebase":
        user_states[user_id] = {"state": "waiting_firebase", "msg_id": message_id}
        edit_message(
            chat_id, message_id,
            "🔥 <b>FIREBASE SETUP</b>\n\nSend the full JSON content of your Firebase Service Account file.",
            reply_markup=get_upload_firebase_keyboard()
        )
        answer_callback_query(query_id, "Send JSON Now")

    # ── User Control ──
    elif data == "user_control":
        msg = (
            f"━━━━━━━━━━━━━━━━━\n"
            f"👥 <b>{sb('USER CONTROL')}</b>\n"
            f"━━━━━━━━━━━━━━━━━\n"
            f"📊 <b>Total Users:</b> {get_total_users()}\n"
            f"━━━━━━━━━━━━━━━━━"
        )
        edit_message(chat_id, message_id, msg, reply_markup=get_user_control_keyboard())
        answer_callback_query(query_id)
    elif data == "uc_profile":
        user_states[user_id] = {"state": "waiting_uc_id", "msg_id": message_id}
        edit_message(chat_id, message_id,
                     "🆔 <b>Send the Telegram User ID to view profile:</b>",
                     reply_markup=get_back_only_keyboard())
        answer_callback_query(query_id)
    elif data.startswith("uc_balance_"):
        target_uid = int(data[11:])
        user_states[user_id] = {
            "state": f"waiting_uc_balance_{target_uid}", "msg_id": message_id
        }
        edit_message(
            chat_id, message_id,
            f"💵 <b>Send amount to Add or Subtract.</b>\n"
            f"<i>Examples: add 50 → type 50, deduct 10 → type -10</i>",
            reply_markup=get_back_only_keyboard()
        )
        answer_callback_query(query_id)
    elif data == "back_to_admin":
        if user_id in user_states:
            del user_states[user_id]
        edit_message(chat_id, message_id, get_owner_panel_text(),
                     reply_markup=get_admin_inline_keyboard())
        answer_callback_query(query_id)
    elif data == "db_status":
        answer_callback_query(
            query_id,
            f"Current DB: {current_db_mode.upper()}",
            show_alert=True
        )
    else:
        answer_callback_query(query_id, f"{data} clicked!", show_alert=True)

# ══════════════════════════════════════════════════════
#  RENDER HEALTH SERVER (keeps web service alive)
# ══════════════════════════════════════════════════════
class HealthHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header("Content-Type", "text/plain")
        self.end_headers()
        self.wfile.write(b"Infinity Bot Running")

    def log_message(self, format, *args):
        pass

def run_health_server():
    port = int(os.environ.get("PORT", 8080))
    server = HTTPServer(("0.0.0.0", port), HealthHandler)
    print(f"🌐 Health server running on port {port}")
    server.serve_forever()

def main():
    global BOT_USERNAME

    load_local_data()
    init_sqlite()
    init_firebase_from_file()

    BOT_USERNAME = get_bot_info()
    set_bot_commands()

    threading.Thread(target=voltx_console_listener, daemon=True).start()
    threading.Thread(target=voltx_sms_listener, daemon=True).start()
    threading.Thread(target=v4_radar_and_otp_listener, daemon=True).start()
    threading.Thread(target=auto_cache_menu_thread, daemon=True).start()
    threading.Thread(target=countdown_thread, daemon=True).start()
    threading.Thread(target=run_health_server, daemon=True).start()

    print(f"♾️ Infinity ✘ Number Bot @{BOT_USERNAME} — Running!")

    offset = None
    while True:
        try:
            res = requests.get(
                BASE_URL + "getUpdates",
                params={"timeout": 30, "offset": offset}
            ).json()
            if res.get("ok"):
                for update in res["result"]:
                    offset = update["update_id"] + 1
                    if "message" in update:
                        threading.Thread(
                            target=handle_message,
                            args=(update["message"],), daemon=True
                        ).start()
                    elif "callback_query" in update:
                        threading.Thread(
                            target=handle_callback,
                            args=(update["callback_query"],), daemon=True
                        ).start()
        except Exception:
            time.sleep(3)

if __name__ == "__main__":
    main()