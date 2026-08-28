import random
from aiogram import Router, F, types
from aiogram.types import Message, CallbackQuery, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder

router = Router()

# ============================================
# 🇺🇸 USA Name Data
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
    "Sawyer", "Cooper", "Reid", "Rowan", "Declan", "Finn", "Maverick", "Jasper", "Silas", "Micah"
]

FEMALE_NAMES = [
    "Mary", "Patricia", "Jennifer", "Linda", "Elizabeth", "Barbara", "Susan", "Jessica", "Sarah", "Karen",
    "Lisa", "Nancy", "Betty", "Helen", "Sandra", "Donna", "Carol", "Ruth", "Sharon", "Michelle",
    "Laura", "Kimberly", "Deborah", "Shirley", "Cynthia", "Angela", "Melissa", "Brenda", "Amy", "Anna",
    "Rebecca", "Virginia", "Kathleen", "Pamela", "Martha", "Debra", "Amanda", "Stephanie", "Carolyn", "Christine",
    "Marie", "Janet", "Catherine", "Frances", "Ann", "Joyce", "Diane", "Alice", "Julie", "Heather",
    "Teresa", "Doris", "Gloria", "Evelyn", "Jean", "Cheryl", "Mildred", "Katherine", "Joan", "Ashley",
    "Judith", "Rose", "Janice", "Kelly", "Nicole", "Judy", "Christina", "Kathy", "Theresa", "Beverly",
    "Denise", "Tammy", "Irene", "Jane", "Lori", "Rachel", "Marilyn", "Andrea", "Kathryn", "Louise",
    "Sara", "Anne", "Jacqueline", "Wanda", "Bonnie", "Julia", "Ruby", "Lois", "Tina", "Phyllis",
    "Norma", "Paula", "Diana", "Annie", "Lillian", "Emily", "Robin", "Peggy", "Ada", "Belle",
    "Clara", "Daisy", "Ella", "Fiona", "Gemma", "Hazel", "Iris", "Jade", "Kira", "Luna",
    "Maeve", "Nora", "Olive", "Pearl", "Quinn", "Sage", "Tess", "Una", "Vera", "Willa",
    "Xena", "Yara", "Zara", "Aria", "Briar", "Calla", "Delia", "Abigail", "Adelaide", "Adeline",
    "Agnes", "Astrid", "Audrey", "Aurora", "Ava", "Aurelia", "Beatrice", "Belinda", "Bernice", "Bertha",
    "Bianca", "Blair", "Blanche", "Bridget", "Camilla", "Camille", "Carla", "Carly", "Carmen", "Caroline",
    "Cassandra", "Cecilia", "Celeste", "Celia", "Charlotte", "Chloe", "Claire", "Colette", "Cora", "Coral",
    "Cordelia", "Corinne", "Crystal", "Dahlia", "Daphne", "Daria", "Dawn", "Deanna", "Delilah", "Dora",
    "Dorothy", "Edith", "Eileen", "Elaine", "Eleanor", "Elena", "Eliana", "Elise", "Eliza", "Ellen",
    "Ellie", "Elsa", "Elsie", "Emery", "Emilia", "Emma", "Enid", "Esme", "Esperanza", "Esther",
    "Ethel", "Eugenia", "Eunice", "Eva", "Evangeline", "Eve", "Faith", "Felicity", "Flora", "Florence",
    "Francesca", "Freya", "Gabriella", "Gabrielle", "Gail", "Genevieve", "Georgia", "Geraldine", "Giselle", "Gladys",
    "Grace", "Greta", "Gwen", "Gwendolyn", "Hannah", "Harriet", "Heidi", "Helena", "Holly", "Hope",
    "Ida", "Imogen", "Ingrid", "Isabel", "Isabella", "Isadora", "Isla", "Ivy", "Jasmine", "Jeanette",
    "Jemma", "Jewel", "Jill", "Joanna", "Joanne", "Jocelyn", "Jolene", "Josephine", "Joy", "Juliet",
    "June", "Kaia", "Kaitlyn", "Kara", "Karin", "Karina", "Kate", "Katelyn", "Kaye", "Keira",
    "Kendra", "Keri", "Kirsten", "Kora", "Krista", "Kristina", "Lana", "Lara", "Laurel", "Lauren",
    "Laurie", "Layla", "Lea", "Leah", "Leila", "Leona", "Leonora", "Lesley", "Leslie", "Lia",
    "Lila", "Liliana", "Lina", "Lindsay", "Liv", "Livia", "Lora", "Lorelei", "Loretta", "Lorna",
    "Lotte", "Lucia", "Lucinda", "Lucy", "Luella", "Lydia", "Lyla", "Mabel", "Macie", "Mackenzie",
    "Madeline", "Madelyn", "Madge", "Mae", "Maggie", "Magnolia", "Maisie", "Mallory", "Mona", "Monica",
    "Monique", "Muriel", "Myra", "Myrtle", "Nadia", "Nadine", "Natalia", "Natalie", "Nelle", "Nellie",
    "Nia", "Nina", "Noelle", "Nola", "Noemi", "Norah", "Noreen", "Nova", "Nyah", "Octavia",
    "Odette", "Olga", "Opal", "Ophelia", "Paige", "Paisley", "Paloma", "Pauline", "Penelope", "Philippa",
    "Phoebe", "Piper", "Poppy", "Priscilla", "Prudence", "Rae", "Ramona", "Reagan", "Regina", "Reina",
    "Renee", "Rhea", "Rhonda", "Rita", "Rory", "Rosa", "Rosalie", "Rosalind", "Rosamond", "Rosemary",
    "Rosie", "Rowan", "Rowena", "Roxanne", "Sabrina", "Sadie", "Salma", "Samantha", "Selah", "Serena",
    "Serenity", "Sheila", "Shelby", "Sonia", "Sonya", "Sophia", "Sophie", "Stella", "Sylvia", "Tabitha",
    "Talia", "Tamara", "Tanya", "Tara", "Tatum", "Taylor", "Tessa", "Thalia", "Thea", "Thelma",
    "Tia", "Tilda", "Tracy", "Tricia", "Trina", "Trudy", "Valentina", "Valerie", "Vanessa", "Veronica",
    "Vicki", "Victoria", "Viola", "Violet", "Vivian", "Willow", "Winnifred", "Wren", "Xandra", "Ximena",
    "Yasmin", "Yolanda", "Yvette", "Yvonne", "Zelda", "Zoe", "Zola", "Zuri", "Aaliyah", "Adalyn",
    "Adriana", "Aileen", "Aimee", "Ainsley", "Alejandra", "Alexia", "Alexis", "Alia", "Alina", "Alisa",
    "Alyssa", "Amara", "Amaya", "Amber", "Amelia", "Amie", "Amina", "Anaya", "Angelica", "Angelina",
    "Anita", "Annette", "Antonia", "April", "Arlene", "Ashlyn", "Audra", "Autumn", "Avery", "Avril",
    "Ayla", "Becky", "Bernadette", "Beth", "Bethany", "Brianna", "Brittany", "Brooke", "Caitlin", "Callie",
    "Cassie", "Cathy", "Charity", "Charlene", "Chelsea", "Cindy", "Claudia", "Colleen", "Connie", "Courtney",
    "Dakota", "Dale", "Dana", "Daniella", "Danielle", "Darlene", "Deana", "Delores", "Dixie", "Dolores",
    "Erica", "Erin", "Felicia", "Gina", "Glenda", "Haley", "Janis", "Jeanne", "Jennie", "Jenny",
    "Joann", "Jodi", "Jody", "Johanna", "Katie", "Katrina", "Kay", "Kayla", "Kelley", "Kerry",
    "Kim", "Kristen", "Kristin", "Kristine", "Lena", "Lillie", "Lindsey", "Lorraine", "Louisa", "Lucille",
    "Lynn", "Madison", "Margarita", "Margie", "Margot", "Maria", "Marian", "Marion", "Marjorie", "Marsha",
    "Maureen", "Maxine", "Megan", "Meghan", "Melanie", "Melinda", "Melody", "Mercy", "Meredith", "Mia",
    "Michaela", "Michele", "Mindy", "Miranda", "Miriam", "Mollie", "Molly", "Morgan", "Patty", "Paulette",
    "Penny", "Sally", "Savannah", "Selena", "Shannon", "Shelly", "Sherri", "Sherry", "Sierra", "Silvia",
    "Stacey", "Staci", "Stacie", "Stacy", "Sue", "Summer", "Suzanne", "Terri", "Terry", "Tiffany",
    "Vicky", "Wendy", "Whitney", "Wilma", "Zoey", "Aubrey", "Addison", "Skylar", "Everly", "Genesis",
    "Kennedy", "Kinsley", "Ariana", "Allison", "Hailey", "Gianna", "Nevaeh", "Alexa", "Arianna", "Kaylee",
    "Brielle", "Peyton", "Rylee", "Hadley", "Adalynn", "Aubree", "Kenzie", "Alivia", "Valeria", "Alaia",
    "Everleigh", "Mya", "Teagan", "Isabelle", "Charli", "Emerson", "Lilah", "Ember", "Arabella", "Eden",
    "Athena", "Catalina", "Winter", "Josie", "Alaina", "Marley", "Harmony", "Reese", "Elliana", "Sienna",
    "Ariella", "Lennon", "Palmer", "Alana", "Nylah", "Saylor", "Journey", "Amari", "Abby", "Abigail",
    "Ada", "Adaline", "Adalyn", "Adalynn", "Addison", "Adele", "Adelina", "Adeline", "Adley", "Adriana",
    "Adrienne", "Aila", "Aileen", "Ainslee", "Ainsley", "Aira", "Aisling", "Aitana", "Alana", "Alani",
    "Alanna", "Alayah", "Alaya", "Alba", "Aleah", "Aleena", "Alejandra", "Alena", "Alessia", "Alex",
    "Alexa", "Alexandra", "Alexandria", "Alexia", "Alexis", "Alia", "Aliana", "Alianna", "Alice", "Alicia",
    "Alina", "Alisa", "Alisha", "Alison", "Alivia", "Aliyah", "Aliza", "Allie", "Allison", "Ally",
    "Alyssa", "Amaia", "Amalia", "Amanda", "Amani", "Amara", "Amari", "Amaya", "Amber", "Amelia",
    "Amelie", "Amia", "Amira", "Amirah", "Amina", "Amora", "Amaya", "Amy", "Ana", "Anahi",
    "Anais", "Analia", "Anastasia", "Anaya", "Andi", "Andrea", "Angel", "Angela", "Angelica", "Angelina",
    "Angie", "Anika", "Anita", "Aniya", "Aniyah", "Ann", "Anna", "Annabella", "Annabelle", "Annalise",
    "Anne", "Annette", "Annie", "Annika", "Ansley", "Antonella", "Antonia", "Anya", "April", "Arabella",
    "Aranza", "Arden", "Aria", "Ariadne", "Ariah", "Ariana", "Arianna", "Ariel", "Ariella", "Arielle",
    "Arisbeth", "Ariya", "Ariyah", "Armani", "Arya", "Ashley", "Ashlyn", "Ashlynn", "Aspen", "Astrid",
    "Athena", "Aubree", "Aubrey", "Aubrielle", "Audrey", "August", "Aurelia", "Aurora", "Autumn", "Ava",
    "Avah", "Avalynn", "Aviana", "Avianna", "Averi", "Averie", "Avery", "Avree", "Avril", "Ayla",
    "Aileen", "Ayleen", "Aylin", "Azalea", "Azariah", "Bailey", "Barbara", "Beatrice", "Beatrix", "Bella",
    "Belle", "Berkeley", "Beth", "Bethany", "Beverly", "Bianca", "Blair", "Blaire", "Blake", "Blakely",
    "Bree", "Breanna", "Brenda", "Briana", "Brianna", "Briar", "Bridget", "Briella", "Brielle", "Brinley",
    "Bristol", "Brittany", "Brooke", "Brooklyn", "Brooklynn", "Brylee", "Brynlee", "Brynn", "Cadence", "Cali",
    "Callie", "Calliope", "Camila", "Camilla", "Camille", "Camryn", "Cara", "Carina", "Carla", "Carly", "Carmen",
    "Carolina", "Caroline", "Carolyn", "Carter", "Cassandra", "Cassidy", "Cataleya", "Catalina", "Catherine", "Cecelia",
    "Cecilia", "Celeste", "Celia", "Celine", "Chana", "Chandler", "Charlee", "Charleigh", "Charley", "Charli",
    "Charlie", "Charlotte", "Chaya", "Chelsea", "Cheyenne", "Chloe", "Christina", "Christine", "Claire", "Clara",
    "Clare", "Clarissa", "Clementina", "Clementine", "Cleo", "Colette", "Collins", "Cora", "Coraline", "Cordelia",
    "Cori", "Corinne", "Crystal", "Cynthia", "Dahlia", "Daisy", "Dakota", "Dalia", "Dallas", "Dana",
    "Dani", "Danica", "Daniela", "Daniella", "Danielle", "Danna", "Daphne", "Daria", "Davina", "Dawn",
    "Dayana", "Deanna", "Deborah", "Debra", "Deirdre", "Delilah", "Delaney", "Delia", "Della", "Deming",
    "Denise", "Desiree", "Diana", "Diane", "Dianna", "Dixie", "Dominique", "Dora", "Dorothy", "Dream",
    "Dulce", "Dylan", "Eden", "Edith", "Egypt", "Eileen", "Elaina", "Elaine", "Eleanor", "Elena",
    "Eliana", "Elianna", "Elina", "Elisa", "Elisabeth", "Elise", "Elize", "Eliza", "Elizabeth", "Ella",
    "Elle", "Ellen", "Elliana", "Ellianna", "Ellie", "Elliot", "Elliott", "Ellis", "Elodie", "Eloise",
    "Elsa", "Elsie", "Elvira", "Elyse", "Ember", "Emberly", "Emelia", "Emerson", "Emersyn", "Emery",
    "Emilee", "Emilia", "Emily", "Emma", "Emmalyn", "Emmaline", "Emmie", "Emmy", "Emerson", "Erica",
    "Erin", "Esme", "Esmeralda", "Esperanza", "Esperanza", "Estella", "Estelle", "Esther", "Estrella", "Etta",
    "Eugenia", "Eva", "Evangeline", "Eve", "Evelyn", "Evelynn", "Everly", "Everleigh", "Evie", "Faye",
    "Felicity", "Fernanda", "Fiona", "Flora", "Florence", "Frances", "Francesca", "Frankie", "Freya", "Freyja",
    "Gabby", "Gabriela", "Gabriella", "Gabrielle", "Gail", "Galalea", "Gemma", "Genesis", "Genevieve", "Georgia",
    "Georgina", "Geraldine", "Gia", "Giada", "Giana", "Gianna", "Gigi", "Gillian", "Gina", "Giovanna",
    "Giselle", "Giuliana", "Gladys", "Gloria", "Grace", "Gracelyn", "Gracelynn", "Gracie", "Greta", "Gretchen",
    "Gwen", "Gwendolyn", "Hadley", "Hailee", "Hailey", "Haley", "Halia", "Halle", "Hallie", "Hannah",
    "Harlee", "Harleen", "Harley", "Harlow", "Harmoni", "Harmony", "Harper", "Harriet", "Hattie", "Haven",
    "Hayden", "Haylee", "Hayley", "Hazel", "Heaven", "Heidi", "Helen", "Helena", "Henley", "Holland",
    "Holly", "Honesty", "Hope", "Hunter", "Ida", "Ila", "Iliana", "Imani", "Imogen", "India",
    "Indie", "Indigo", "Ines", "Ingrid", "Irene", "Iris", "Isabel", "Isabela", "Isabella", "Isabelle",
    "Isla", "Iva", "Ivanna", "Ivory", "Ivy", "Jacqueline", "Jada", "Jade", "Jaelyn", "Jaliyah",
    "James", "Jamie", "Jana", "Jane", "Janelle", "Janessa", "Janet", "Janiah", "Janice", "Janie",,
    "Jasmine", "Jayda", "Jayde", "Jaycee", "Jayla", "Jaylene", "Jayleen", "Jazlyn", "Jazmin", "Jazmine",
    "Jemma", "Jenna", "Jennifer", "Jessie", "Jewel", "Jillian", "Jimena", "Jocelyn", "Joelle", "Johanna",
    "Jolene", "Jolie", "Jordan", "Jordyn", "Josie", "Jourdyn", "Journey", "Joy", "Joyce", "Judith",
    "Julia", "Juliana", "Julianna", "Julianne", "Julie", "Juliet", "Juliette", "Julissa", "June", "Juniper",
    "Juno", "Justice", "Kadence", "Kora", "Kaia", "Kailani", "Kailee", "Kailyn", "Kairi", "Kaisley",
    "Aitana", "Kalea", "Kali", "Kaliyah", "Kallie", "Kamila", "Kamora", "Kara", "Karina", "Karla",
    "Karlee", "Karsyn", "Kassidy", "Kate", "Katelyn", "Katerina", "Kathleen", "Kathryn", "Katie", "Kira",
    "Kayla", "Kaylani", "Kaylee", "Kayleen", "Kaylei", "Kaylie", "Kaylin", "Kehlani", "Keilani", "Keira",
    "Kelli", "Kelly", "Kelsey", "Kendall", "Kendra", "Kenia", "Kenna", "Kennedi", "Kennedy", "Kenzie",
    "Keyla", "Khloe", "Kiana", "Kiara", "Kiera", "Kiley", "Kimberly", "Kinley", "Kinsley", "Kira",
    "Kora", "Kori", "Kora", "Kora", "Krista", "Kristen", "Kora", "Kora", "Kyra", "Laci",
    "Lacie", "Laila", "Lailah", "Lainey", "Lana", "Laney", "Lara", "Larissa", "Laura", "Laurel",
    "Lauren", "Lauryn", "Layla", "Laylah", "Lea", "Leah", "Leana", "Leilani", "Lena", "Lennon",
    "Lennox", "Leona", "Leonora", "Leslie", "Lexi", "Lexie", "Leya", "Lia", "Liana", "Liberty",
    "Lila", "Lilah", "Lilian", "Liliana", "Lilianna", "Lilith", "Lillian", "Lilliana", "Lillie", "Lilly",
    "Lily", "Lilyana", "Lina", "Linda", "Linden", "Lindsay", "Lindsey", "Lisa", "Liv", "Livia",
    "Logan", "Lola", "London", "Londyn", "Lorelai", "Lorelei", "Loretta", "Lori", "Lorna", "Lottie",
    "Lotus", "Louisa", "Louise", "Lucia", "Luciana", "Lucille", "Lucy", "Luella", "Luisa", "Luna",,
    "Luz", "Lydia", "Lyla", "Lylah", "Lyra", "Lyric", "Mabel", "Maci", "Macie", "Mackenzie",
    "Macy", "Madalyn", "Madalynn", "Maddison", "Madeleine", "Madeline", "Madelyn", "Madelynn", "Madilyn", "Madilynn",
    "Madison", "Mae", "Maeve", "Maggie", "Magnolia", "Maia", "Maisie", "Makayla", "Makenna", "Makenzie",
    "Malani", "Malaya", "Malaysia", "Maleah", "Malia", "Maliah", "Maliyah", "Mallory", "Manuela", "Mara",
    "Marcelline", "Marlee", "Marleen", "Marley", "Marlo", "Marlowe", "Martha", "Mary", "Maryam", "Matilda",
    "Mavis", "Maxine", "Maya", "Mazie", "Mckenzie", "Meadow", "Meagan", "Meedow", "Megan", "Meghan",
    "Meilani", "Melanie", "Melany", "Melina", "Melinda", "Melissa", "Melody", "Mercy", "Meredith", "Mia",
    "Micaela", "Michaela", "Michelle", "Mikaela", "Mikayla", "Mila", "Milan", "Milana", "Milani", "Milena",,
    "Miley", "Mimi", "Mina", "Mira", "Miracle", "Miranda", "Miriam", "Misty", "Molly", "Monica",
    "Monroe", "Morgan", "Morning", "Mya", "Myah", "Myra", "Nadia", "Nadine", "Nala", "Nalani",
    "Nancy", "Naomi", "Natalia", "Natalie", "Nataly", "Natasha", "Nathalia", "Nathalie", "Naya", "Nayeli",
    "Nelida", "Nellie", "Neva", "Nevaeh", "Nia", "Nichole", "Nicole", "Nicolette", "Nikki", "Nila",
    "Nina", "Noa", "Noelle", "Noemi", "Nola", "Noor", "Nora", "Norah", "Norma", "Nova",
    "Novah", "Novalee", "Nyla", "Nylah", "Nyomi", "Oakley", "Oaklynn", "Octavia", "Olive", "Olivia",
    "Opal", "Ophelia", "Paige", "Paisley", "Paityn", "Palmer", "Paloma", "Pamela", "Paola", "Paris",
    "Parker", "Patricia", "Paula", "Paulina", "Payton", "Pearl", "Penelope", "Penny", "Persephone", "Peyton",
    "Phoebe", "Phoenix", "Piper", "Poppy", "Presley", "Princess", "Priscilla", "Promise", "Queen", "Quinn",
    "Rachel", "Rae", "Raegan", "Raelyn", "Raelynn", "Raina", "Ramona", "Raquel", "Raven", "Raya",
    "Rayna", "Rayne", "Reagan", "Rebeca", "Rebecca", "Reese", "Regina", "Reign", "Reina", "Remi",
    "Remy", "Rena", "Renee", "Reyna", "Rhea", "Rhiannon", "Rhonda", "Rian", "Ria", "Riley",
    "Rita", "River", "Rivet", "Riya", "Robin", "Robyn", "Rory", "Rosa", "Rosalie", "Rosalia",
    "Rosalyn", "Rose", "Roselyn", "Rosemarie", "Rosemary", "Rosie", "Rowan", "Rowen", "Roxy", "Royal",
    "Royalty", "Ruby", "Ruth", "Ryan", "Ryann", "Rylan", "Rylee", "Ryleigh", "Rylie", "Sabrina",
    "Sadie", "Sage", "Saige", "Salma", "Samantha", "Samara", "Samira", "Sandy", "Sandra", "Sophia",
    "Saoirse", "Sara", "Sarah", "Sarai", "Sariah", "Sariyah", "Sasha", "Savanna", "Savannah", "Saylor",
    "Scarlet", "Scarlett", "Scarlette", "Scout", "Selah", "Selena", "Selene", "Serena", "Serenity", "Shelby",
    "Shiloh", "Siena", "Sienna", "Sierra", "Simone", "Sky", "Skye", "Skylar", "Skyler", "Sloan",
    "Sloane", "Sofia", "Sophia", "Sophie", "Stella", "Stephanie", "Stevie", "Stormi", "Summer", "Sunny",
    "Sunshine", "Sutton", "Sydney", "Sylvia", "Sylvie", "Tabitha", "Talia", "Taliyah", "Tatiana", "Tatum",,
    "Taylor", "Teagan", "Teresa", "Tessa", "Thalia", "Thea", "Theodora", "Theresa", "Tia", "Tiana",
    "Tiffany", "Tinsley", "Tori", "Tracy", "Trinity", "Valence", "Valentina", "Valeria", "Valerie", "Valery",
    "Vanessa", "Veda", "Vera", "Victoria", "Vienna", "Violet", "Violeta", "Virginia", "Vivian", "Viviana",
    "Vivienne", "Wanda", "Waverly", "Whitley", "Whitney", "Willa", "Willow", "Wren", "Wrenley", "Wynter",
    "Ximena", "Xiomara", "Yara", "Yareli", "Yaretzi", "Yvette", "Yvonne", "Zahra", "Zaid", "Zaliyah",
    "Zaria", "Zariah", "Zariyah", "Zaya", "Zayn", "Zelda", "Zendaya", "Zia", "Zoe", "Zoey",
    "Zora", "Zuri", "Aadhya", "Aaradhya", "Aditi", "Advika", "Ahana", "Akanksha", "Amrita", "Ananya",
    "Anika", "Anushka", "Avani", "Deepika", "Devika", "Diya", "Esha", "Gauri", "Isha", "Kavya",
    "Khushi", "Meera", "Neha", "Pooja", "Priya", "Riya", "Roshni", "Shruti", "Sneha", "Tanya"
]

LAST_NAMES = [
    "Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia", "Miller", "Davis", "Rodriguez", "Martinez",
    "Hernandez", "Lopez", "Wilson", "Anderson", "Thomas", "Taylor", "Moore", "Jackson", "Martin", "Lee",
    "Perez", "Thompson", "White", "Harris", "Sanchez", "Clark", "Ramirez", "Lewis", "Robinson", "Walker",
    "Young", "Allen", "King", "Wright", "Scott", "Torres", "Nguyen", "Hill", "Flores", "Green",
    "Adams", "Nelson", "Baker", "Hall", "Rivera", "Campbell", "Mitchell", "Carter", "Roberts", "Turner",
    "Phillips", "Evans", "Collins", "Edwards", "Stewart", "Morris", "Murphy", "Cook", "Rogers", "Morgan",
    "Peterson", "Cooper", "Reed", "Bailey", "Bell", "Howard", "Ward", "Cox", "Diaz", "Richardson",
    "Wood", "Watson", "Brooks", "Bennett", "Gray", "James", "Reyes", "Cruz", "Hughes", "Price"
]

def get_random_name(gender: str) -> tuple:
    first_names = MALE_NAMES if gender == "male" else FEMALE_NAMES
    first = random.choice(first_names)
    last = random.choice(LAST_NAMES)
    return first, last, f"{first} {last}"

@router.message(F.text == "🇺🇸 USA Name")
async def usa_name_start(message: Message):
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text="👨 Male", callback_data="usa_male"),
        InlineKeyboardButton(text="👩 Female", callback_data="usa_female")
    )
    builder.row(InlineKeyboardButton(text="⬅️ Back", callback_data="back_to_menu"))
    await message.answer(
        "🇺🇸 **USA Name Generator**\n━━━━━━━━━━━━━━━━━━━━━\nSelect gender:",
        reply_markup=builder.as_markup()
    )

@router.callback_query(F.data.startswith("usa_"))
async def usa_name_generate(call: CallbackQuery):
    gender = call.data.replace("usa_", "")
    first, last, full = get_random_name(gender)
    builder = InlineKeyboardBuilder()
    builder.row(InlineKeyboardButton(text=f"👤 {full}", callback_data=f"copy_full_{full}"))
    builder.row(
        InlineKeyboardButton(text=f"📋 {first}", callback_data=f"copy_first_{first}"),
        InlineKeyboardButton(text=f"📋 {last}", callback_data=f"copy_last_{last}")
    )
    builder.row(
        InlineKeyboardButton(text="🔄 New Name", callback_data=f"usa_{gender}"),
        InlineKeyboardButton(text="⬅️ Back", callback_data="usa_name")
    )
    await call.message.edit_text(
        "🇺🇸 **Your USA Name**\n━━━━━━━━━━━━━━━━━━━━━\n💡 Tap on any name to copy",
        reply_markup=builder.as_markup()
    )

@router.callback_query(F.data.startswith("copy_full_"))
async def copy_full(call: CallbackQuery):
    name = call.data.replace("copy_full_", "")
    await call.answer(f"✅ {name} copied!", show_alert=True)

@router.callback_query(F.data.startswith("copy_first_"))
async def copy_first(call: CallbackQuery):
    name = call.data.replace("copy_first_", "")
    await call.answer(f"✅ {name} copied!", show_alert=True)

@router.callback_query(F.data.startswith("copy_last_"))
async def copy_last(call: CallbackQuery):
    name = call.data.replace("copy_last_", "")
    await call.answer(f"✅ {name} copied!", show_alert=True)

@router.callback_query(F.data == "usa_name")
async def usa_name_back(call: CallbackQuery):
    await usa_name_start(call.message)
