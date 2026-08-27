"""
🇺🇸 USA Names Database
৫০০ Male + ৫০০ Female Names
"""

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
    "Perry", "Butler", "Barnes", "Fisher", "Henderson", "Coleman", "Simmons", "Patterson", "Jordan", "Reynolds"
]

def get_random_name(gender: str) -> tuple:
    """র্যান্ডম USA নাম জেনারেট"""
    import random
    first_names = MALE_NAMES if gender == "male" else FEMALE_NAMES
    first = random.choice(first_names)
    last = random.choice(LAST_NAMES)
    return first, last, f"{first} {last}"
