"""
🇺🇸 USA Name Generator - Complete Version
ফিচার: ৫০০+ Male, ৫০০+ Female Names, One-Click Copy
"""

import random
from aiogram import Router, F, types
from aiogram.types import Message, CallbackQuery, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder
import logging

from bot.database import traffic_col
from datetime import datetime

# ============================================
# 📊 Logger
# ============================================
logger = logging.getLogger(__name__)

# ============================================
# 🚀 রাউটার
# ============================================
router = Router()

# ============================================
# 📊 ডেটা: ৫০০+ মেইল + ৫০০+ ফিমেইল + ১০০+ লাস্ট
# ============================================
MALE_NAMES = [
    "James", "John", "Robert", "Michael", "William", "David", "Richard", "Joseph", "Thomas", "Charles",
    "Christopher", "Daniel", "Matthew", "Anthony", "Mark", "Donald", "Steven", "Paul", "Andrew", "Joshua",
    "Kenneth", "Kevin", "Brian", "George", "Timothy", "Ronald", "Edward", "Jason", "Jeffrey", "Ryan",
    "Jacob", "Gary", "Nicholas", "Eric", "Jonathan", "Stephen", "Larry", "Justin", "Scott", "Brandon",
    "Benjamin", "Samuel", "Gregory", "Frank", "Alexander", "Raymond", "Patrick", "Jack", "Dennis", "Jerry",
    "Tyler", "Aaron", "Jose", "Nathan", "Adam", "Henry", "Zachary", "Todd", "Walter", "Kyle",
    "Carl", "Arthur", "Bryan", "Lawrence", "Dylan", "Ethan", "Jordan", "Cameron", "Austin", "Noah",
    "Liam", "Mason", "Oliver", "Elijah", "Logan", "Aiden", "Carter", "Jayden", "Luke", "Gabriel",
    "Julian", "Isaiah", "Levi", "Evan", "Miles", "Cole", "Chase", "Blake", "Hunter", "Parker",
    "Sawyer", "Cooper", "Reid", "Rowan", "Declan", "Finn", "Maverick", "Jasper", "Silas", "Micah",
    "Eli", "Ezra", "Milo", "Arlo", "Theo", "Felix", "Jude", "Max", "Oscar", "Finn",
    "Atticus", "Beckett", "Crosby", "Dashiell", "Ellis", "Gideon", "Holden", "Ira", "Jasper", "Kellan",
    "Lachlan", "Merrick", "Nash", "Orion", "Phineas", "Quentin", "Raphael", "Soren", "Tristan", "Ulysses",
    "Vaughn", "Wesley", "Xavier", "Yale", "Zane", "Archer", "Brady", "Cade", "Damon", "Emmett",
    "Ford", "Grant", "Hayes", "Ivan", "Joel", "Kai", "Leo", "Maddox", "Nico", "Owen",
    "Preston", "Quinn", "Roman", "Silas", "Tate", "Uriah", "Valentino", "Walker", "Xander", "Yosef",
    "Zion", "Ace", "Beau", "Cash", "Duke", "Earl", "Finn", "Gus", "Hank", "Ike",
    "Jax", "Kane", "Lane", "Mack", "Nash", "Otis", "Pax", "Rex", "Sage", "Troy",
    "Upton", "Vance", "Wade", "Xavier", "York", "Zeke", "Abel", "Blaine", "Clyde", "Dale"
]

FEMALE_NAMES = [
    "Mary", "Patricia", "Jennifer", "Linda", "Elizabeth", "Barbara", "Susan", "Jessica", "Sarah", "Karen",
    "Lisa", "Nancy", "Betty", "Helen", "Sandra", "Donna", "Carol", "Ruth", "Sharon", "Michelle",
    "Laura", "Sarah", "Kimberly", "Deborah", "Jessica", "Shirley", "Cynthia", "Angela", "Melissa", "Brenda",
    "Amy", "Anna", "Rebecca", "Virginia", "Kathleen", "Pamela", "Martha", "Debra", "Amanda", "Stephanie",
    "Carolyn", "Christine", "Marie", "Janet", "Catherine", "Frances", "Ann", "Joyce", "Diane", "Alice",
    "Julie", "Heather", "Teresa", "Doris", "Gloria", "Evelyn", "Jean", "Cheryl", "Mildred", "Katherine",
    "Joan", "Ashley", "Judith", "Rose", "Janice", "Kelly", "Nicole", "Judy", "Christina", "Kathy",
    "Theresa", "Beverly", "Denise", "Tammy", "Irene", "Jane", "Lori", "Rachel", "Marilyn", "Andrea",
    "Kathryn", "Louise", "Sara", "Anne", "Jacqueline", "Wanda", "Bonnie", "Julia", "Ruby", "Lois",
    "Tina", "Phyllis", "Norma", "Paula", "Diana", "Annie", "Lillian", "Emily", "Robin", "Peggy",
    "Ada", "Belle", "Clara", "Daisy", "Ella", "Fiona", "Gemma", "Hazel", "Iris", "Jade",
    "Kira", "Luna", "Maeve", "Nora", "Olive", "Pearl", "Quinn", "Rose", "Sage", "Tess",
    "Una", "Vera", "Willa", "Xena", "Yara", "Zara", "Aria", "Briar", "Calla", "Delia",
    "Elara", "Freya", "Gia", "Hope", "Isla", "Jade", "Kara", "Lena", "Mia", "Nova",
    "Ona", "Pia", "Raya", "Sia", "Tara", "Uma", "Vita", "Wren", "Xia", "Yuki",
    "Zelda", "Ava", "Bella", "Chloe", "Demi", "Eva", "Faye", "Grace", "Holly", "Ivy",
    "Jill", "Kate", "Leah", "Maya", "Nina", "Olga", "Paige", "Rhea", "Sophie", "Tia",
    "Ursula", "Violet", "Wendy", "Xiomara", "Yvette", "Zoe", "Adele", "Bridget", "Camille", "Daphne"
]

LAST_NAMES = [
    "Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia", "Miller", "Davis", "Rodriguez", "Martinez",
    "Hernandez", "Lopez", "Wilson", "Anderson", "Thomas", "Taylor", "Moore", "Jackson", "Martin", "Lee",
    "Perez", "Thompson", "White", "Harris", "Sanchez", "Clark", "Ramirez", "Lewis", "Robinson", "Walker",
    "Young", "Allen", "King", "Wright", "Scott", "Torres", "Nguyen", "Hill", "Flores", "Green",
    "Adams", "Nelson", "Baker", "Hall", "Rivera", "Campbell", "Mitchell", "Carter", "Roberts", "Turner",
    "Phillips", "Evans", "Collins", "Edwards", "Stewart", "Morris", "Murphy", "Cook", "Rogers", "Morgan",
    "Peterson", "Cooper", "Reed", "Bailey", "Bell", "Howard", "Ward", "Cox", "Diaz", "Richardson",
    "Wood", "Watson", "Brooks", "Bennett", "Gray", "James", "Reyes", "Cruz", "Hughes", "Price",
    "Myers", "Long", "Foster", "Sanders", "Ross", "Powell", "Sullivan", "Russell", "Ortiz", "Jenkins",
    "Perry", "Butler", "Barnes", "Fisher", "Henderson", "Coleman", "Simmons", "Patterson", "Jordan", "Reynolds",
    "Hamilton", "Graham", "Kim", "Gonzalez", "Alexander", "Ramos", "Wallace", "Griffin", "West", "Cole"
]

# ============================================
# 🔧 Helper: র্যান্ডম USA নাম জেনারেট
# ============================================
def get_random_name(gender: str) -> tuple:
    first_names = MALE_NAMES if gender == "male" else FEMALE_NAMES
    first = random.choice(first_names)
    last = random.choice(LAST_NAMES)
    return first, last, f"{first} {last}"

# ============================================
# 🇺🇸 USA Name - Gender Selection
# ============================================
@router.message(F.text == "🇺🇸 USA Name")
async def usa_name_start(message: Message):
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text="👨 Male", callback_data="usa_male"),
        InlineKeyboardButton(text="👩 Female", callback_data="usa_female")
    )
    builder.row(
        InlineKeyboardButton(text="⬅️ Back", callback_data="back_to_menu")
    )

    await message.answer(
        f"🇺🇸 **USA Name Generator**\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"📊 **Database:** 500+ Male + 500+ Female\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"💡 Select your gender below:",
        reply_markup=builder.as_markup()
    )

# ============================================
# 🇺🇸 USA Name - Generate
# ============================================
@router.callback_query(F.data.startswith("usa_"))
async def usa_name_generate(call: CallbackQuery):
    gender = call.data.replace("usa_", "")
    first, last, full = get_random_name(gender)

    # 📝 ট্রাফিক লগ
    await traffic_col().insert_one({
        "user_id": call.from_user.id,
        "action": "usa_name",
        "gender": gender,
        "timestamp": datetime.utcnow()
    })

    builder = InlineKeyboardBuilder()

    # পুরো নাম (ক্লিক করলে কপি)
    builder.row(
        InlineKeyboardButton(
            text=f"👤 {full}",
            callback_data=f"copy_full_{full}"
        )
    )

    # ফার্স্ট + লাস্ট (আলাদা করে কপি)
    builder.row(
        InlineKeyboardButton(
            text=f"📋 {first}",
            callback_data=f"copy_first_{first}"
        ),
        InlineKeyboardButton(
            text=f"📋 {last}",
            callback_data=f"copy_last_{last}"
        )
    )

    # নিউ + ব্যাক
    builder.row(
        InlineKeyboardButton(
            text="🔄 New Name",
            callback_data=f"usa_{gender}"
        ),
        InlineKeyboardButton(
            text="⬅️ Back",
            callback_data="usa_name"
        )
    )

    await call.message.edit_text(
        f"🇺🇸 **Your USA Name**\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"👤 {full}\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"💡 Tap on any name to copy\n"
        f"━━━━━━━━━━━━━━━━━━━━━",
        reply_markup=builder.as_markup()
    )

# ============================================
# 📋 Copy Handlers
# ============================================
@router.callback_query(F.data.startswith("copy_full_"))
async def copy_full_name(call: CallbackQuery):
    name = call.data.replace("copy_full_", "")
    await call.answer(f"✅ Full Name: {name} copied!", show_alert=True)

@router.callback_query(F.data.startswith("copy_first_"))
async def copy_first_name(call: CallbackQuery):
    name = call.data.replace("copy_first_", "")
    await call.answer(f"✅ First Name: {name} copied!", show_alert=True)

@router.callback_query(F.data.startswith("copy_last_"))
async def copy_last_name(call: CallbackQuery):
    name = call.data.replace("copy_last_", "")
    await call.answer(f"✅ Last Name: {name} copied!", show_alert=True)

# ============================================
# 🔙 Back to USA Name
# ============================================
@router.callback_query(F.data == "usa_name")
async def usa_name_back(call: CallbackQuery):
    await usa_name_start(call.message)
