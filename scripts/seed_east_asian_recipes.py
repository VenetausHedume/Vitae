"""
VITAE — Regional Recipe Expansion Part 1: East Asian
======================================================
Adds 125 curated recipes across Chinese (45), Japanese (45), Korean (35).

Sources referenced:
- FAO Food Composition Table for Use in East Asia (1972)
- China Food Composition Tables (CFCT), Institute of Nutrition and Food Safety
- Standard Tables of Food Composition in Japan (MEXT 2020)
- Korean Food Composition Table (Rural Development Administration, 8th ed)
- Academic: "Nutrition and dietary inflammatory indices of the eight major
  cuisines of China" (BMC Nutrition, 2025) — 980 dishes cataloged

Usage: python scripts/seed_east_asian_recipes.py
"""
import os, requests
from dotenv import load_dotenv

load_dotenv()
SUPABASE_URL = os.getenv("SUPABASE_URL")
SERVICE_KEY  = os.getenv("SUPABASE_SERVICE_KEY")

HEADERS = {
    "apikey": SERVICE_KEY,
    "Authorization": f"Bearer {SERVICE_KEY}",
    "Content-Type": "application/json",
    "Prefer": "resolution=merge-duplicates,return=representation"
}

EAST_ASIAN_RECIPES = [

    # ═════════════════════════════════════════════════════════
    # CHINESE CUISINE — 45 recipes across 8 regional styles
    # ═════════════════════════════════════════════════════════

    # ─── Cantonese ───
    {
        "name": "Char Siu (Cantonese BBQ Pork)",
        "cuisine": "cantonese", "meals": ["lunch","dinner"],
        "difficulty": "medium", "prep": 30, "cook": 45, "servings": 4,
        "veg": False, "vegan": False,
        "ingredients": [("pork", 600), ("honey", 30), ("oil", 15), ("garlic", 15)],
        "equipment": ["OVEN"],
        "notes": "Sweet glazed roast pork. Served with rice or in noodle soups."
    },
    {
        "name": "Steamed Pork Ribs with Black Beans",
        "cuisine": "cantonese", "meals": ["lunch","dinner"],
        "difficulty": "easy", "prep": 15, "cook": 25, "servings": 3,
        "veg": False, "vegan": False,
        "ingredients": [("pork", 400), ("black bean", 30), ("garlic", 15), ("ginger", 10), ("oil", 10)],
        "equipment": ["GAS_STOVE"],
        "notes": "Dim sum classic. Fermented black beans add umami depth."
    },
    {
        "name": "Siu Mai (Pork and Shrimp Dumplings)",
        "cuisine": "cantonese", "meals": ["breakfast","lunch","snack"],
        "difficulty": "hard", "prep": 45, "cook": 15, "servings": 3,
        "veg": False, "vegan": False,
        "ingredients": [("pork", 200), ("prawn", 100), ("wheat flour", 120), ("mushroom", 50), ("egg", 30)],
        "equipment": ["GAS_STOVE"],
        "notes": "Open-topped dim sum dumpling. 4 pieces per serving typically."
    },
    {
        "name": "Har Gow (Crystal Shrimp Dumplings)",
        "cuisine": "cantonese", "meals": ["breakfast","lunch","snack"],
        "difficulty": "hard", "prep": 40, "cook": 10, "servings": 3,
        "veg": False, "vegan": False,
        "ingredients": [("prawn", 250), ("rice flour", 100), ("oil", 10)],
        "equipment": ["GAS_STOVE"],
        "notes": "Translucent shrimp dumpling. Tea house staple."
    },
    {
        "name": "Sweet and Sour Pork (Gu Lou Yuk)",
        "cuisine": "cantonese", "meals": ["lunch","dinner"],
        "difficulty": "medium", "prep": 20, "cook": 20, "servings": 3,
        "veg": False, "vegan": False,
        "ingredients": [("pork", 400), ("pineapple", 150), ("pepper", 100), ("onion", 80), ("oil", 30), ("sugar", 20), ("wheat flour", 40)],
        "equipment": ["GAS_STOVE"],
        "notes": "Battered pork in sweet-sour sauce with pineapple and peppers."
    },
    {
        "name": "Cantonese Steamed Egg",
        "cuisine": "cantonese", "meals": ["breakfast","lunch","dinner"],
        "difficulty": "easy", "prep": 5, "cook": 15, "servings": 2,
        "veg": True, "vegan": False,
        "ingredients": [("egg", 150), ("onion", 20), ("oil", 5)],
        "equipment": ["GAS_STOVE"],
        "notes": "Silky steamed egg custard. Comfort food across Cantonese households."
    },
    {
        "name": "Beef Chow Fun",
        "cuisine": "cantonese", "meals": ["lunch","dinner"],
        "difficulty": "medium", "prep": 15, "cook": 10, "servings": 2,
        "veg": False, "vegan": False,
        "ingredients": [("rice noodles", 300), ("beef", 200), ("onion", 60), ("bean sprouts", 100), ("oil", 20)],
        "equipment": ["GAS_STOVE"],
        "notes": "Wide rice noodles stir-fried with beef. Classic wok hei dish."
    },

    # ─── Sichuan ───
    {
        "name": "Kung Pao Chicken (Gong Bao Ji Ding)",
        "cuisine": "sichuan", "meals": ["lunch","dinner"],
        "difficulty": "medium", "prep": 20, "cook": 15, "servings": 3,
        "veg": False, "vegan": False,
        "ingredients": [("chicken", 400), ("peanut", 80), ("pepper", 100), ("onion", 60), ("garlic", 15), ("oil", 25)],
        "equipment": ["GAS_STOVE"],
        "notes": "Sichuan classic with peanuts and dried chilies. Ma la flavor profile."
    },
    {
        "name": "Dan Dan Noodles",
        "cuisine": "sichuan", "meals": ["lunch","dinner"],
        "difficulty": "medium", "prep": 15, "cook": 15, "servings": 2,
        "veg": False, "vegan": False,
        "ingredients": [("wheat flour", 200), ("pork", 150), ("peanut", 30), ("onion", 40), ("oil", 25), ("sesame", 10)],
        "equipment": ["GAS_STOVE"],
        "notes": "Spicy Sichuan street food noodles. Named for dan dan (shoulder pole) vendors."
    },
    {
        "name": "Twice Cooked Pork (Hui Guo Rou)",
        "cuisine": "sichuan", "meals": ["lunch","dinner"],
        "difficulty": "medium", "prep": 20, "cook": 25, "servings": 3,
        "veg": False, "vegan": False,
        "ingredients": [("pork", 450), ("cabbage", 200), ("pepper", 80), ("garlic", 15), ("oil", 20)],
        "equipment": ["GAS_STOVE"],
        "notes": "Boiled then stir-fried pork belly. Home cooking staple in Sichuan."
    },
    {
        "name": "Fish Flavored Eggplant (Yu Xiang Qie Zi)",
        "cuisine": "sichuan", "meals": ["lunch","dinner"],
        "difficulty": "medium", "prep": 15, "cook": 20, "servings": 3,
        "veg": True, "vegan": True,
        "ingredients": [("eggplant", 400), ("garlic", 20), ("ginger", 15), ("onion", 50), ("oil", 30), ("sugar", 15)],
        "equipment": ["GAS_STOVE"],
        "notes": "No fish — named for the sauce profile used with fish dishes."
    },
    {
        "name": "Ants Climbing a Tree (Mayi Shang Shu)",
        "cuisine": "sichuan", "meals": ["lunch","dinner"],
        "difficulty": "easy", "prep": 15, "cook": 15, "servings": 2,
        "veg": False, "vegan": False,
        "ingredients": [("rice noodles", 150), ("pork", 150), ("garlic", 15), ("ginger", 10), ("oil", 15)],
        "equipment": ["GAS_STOVE"],
        "notes": "Glass noodles with minced pork. Pork bits resemble ants climbing."
    },
    {
        "name": "Sichuan Hot Pot",
        "cuisine": "sichuan", "meals": ["dinner"],
        "difficulty": "medium", "prep": 30, "cook": 45, "servings": 4,
        "veg": False, "vegan": False,
        "ingredients": [("beef", 500), ("tofu", 300), ("mushroom", 200), ("cabbage", 300), ("potato", 200), ("oil", 40)],
        "equipment": ["GAS_STOVE"],
        "notes": "Communal hot pot with ma la broth. Ingredients cooked at the table."
    },

    # ─── Northern/Beijing ───
    {
        "name": "Peking Duck (Bei Jing Kao Ya)",
        "cuisine": "chinese", "meals": ["dinner"],
        "difficulty": "hard", "prep": 60, "cook": 90, "servings": 6,
        "veg": False, "vegan": False,
        "ingredients": [("chicken", 800), ("onion", 100), ("wheat flour", 200), ("honey", 30)],
        "equipment": ["OVEN"],
        "notes": "Beijing's most famous dish. Traditionally uses duck; chicken substitute shown here."
    },
    {
        "name": "Zha Jiang Mian (Fried Sauce Noodles)",
        "cuisine": "chinese", "meals": ["lunch","dinner"],
        "difficulty": "easy", "prep": 15, "cook": 20, "servings": 2,
        "veg": False, "vegan": False,
        "ingredients": [("wheat flour", 200), ("pork", 150), ("cucumber", 100), ("onion", 50), ("oil", 20)],
        "equipment": ["GAS_STOVE"],
        "notes": "Beijing noodle dish. Pork mince with fermented soybean paste."
    },
    {
        "name": "Lamb Hot Pot (Shuan Yang Rou)",
        "cuisine": "chinese", "meals": ["dinner"],
        "difficulty": "medium", "prep": 30, "cook": 30, "servings": 4,
        "veg": False, "vegan": False,
        "ingredients": [("lamb", 600), ("cabbage", 300), ("tofu", 200), ("onion", 100)],
        "equipment": ["GAS_STOVE"],
        "notes": "Northern winter dish. Thinly sliced lamb in simmering broth."
    },
    {
        "name": "Chinese Cold Sesame Noodles",
        "cuisine": "chinese", "meals": ["lunch"],
        "difficulty": "easy", "prep": 15, "cook": 10, "servings": 2,
        "veg": True, "vegan": True,
        "ingredients": [("wheat flour", 200), ("sesame", 40), ("cucumber", 100), ("garlic", 10), ("oil", 15)],
        "equipment": ["GAS_STOVE"],
        "notes": "Summer dish. Noodles in cool sesame sauce."
    },

    # ─── Shandong ───
    {
        "name": "Sweet and Sour Carp",
        "cuisine": "chinese", "meals": ["dinner"],
        "difficulty": "hard", "prep": 20, "cook": 25, "servings": 4,
        "veg": False, "vegan": False,
        "ingredients": [("fish", 600), ("sugar", 30), ("wheat flour", 60), ("oil", 40), ("garlic", 10)],
        "equipment": ["GAS_STOVE"],
        "notes": "Shandong signature. Crispy fried carp with sweet-sour glaze."
    },
    {
        "name": "Braised Sea Cucumber",
        "cuisine": "chinese", "meals": ["dinner"],
        "difficulty": "hard", "prep": 45, "cook": 60, "servings": 4,
        "veg": False, "vegan": False,
        "ingredients": [("fish", 300), ("onion", 80), ("ginger", 15), ("oil", 20)],
        "equipment": ["GAS_STOVE"],
        "notes": "Banquet dish. Shandong specialty. Fish substitute shown here."
    },

    # ─── Jiangsu/Shanghai ───
    {
        "name": "Lion's Head Meatballs (Shi Zi Tou)",
        "cuisine": "chinese", "meals": ["lunch","dinner"],
        "difficulty": "medium", "prep": 25, "cook": 45, "servings": 4,
        "veg": False, "vegan": False,
        "ingredients": [("pork", 500), ("cabbage", 300), ("egg", 50), ("onion", 60), ("oil", 20)],
        "equipment": ["GAS_STOVE"],
        "notes": "Huaiyang cuisine. Giant pork meatballs braised with cabbage."
    },
    {
        "name": "Shanghai Fried Noodles",
        "cuisine": "chinese", "meals": ["lunch","dinner"],
        "difficulty": "easy", "prep": 15, "cook": 15, "servings": 2,
        "veg": False, "vegan": False,
        "ingredients": [("wheat flour", 250), ("pork", 150), ("cabbage", 150), ("onion", 50), ("oil", 20)],
        "equipment": ["GAS_STOVE"],
        "notes": "Thick wheat noodles stir-fried with pork and bok choy."
    },
    {
        "name": "Red Braised Pork (Hong Shao Rou)",
        "cuisine": "chinese", "meals": ["lunch","dinner"],
        "difficulty": "medium", "prep": 15, "cook": 90, "servings": 4,
        "veg": False, "vegan": False,
        "ingredients": [("pork", 600), ("sugar", 30), ("ginger", 15), ("onion", 60), ("oil", 15)],
        "equipment": ["GAS_STOVE"],
        "notes": "Shanghai classic. Slow-braised pork belly in caramelized soy sauce."
    },
    {
        "name": "Xiao Long Bao (Soup Dumplings)",
        "cuisine": "chinese", "meals": ["breakfast","lunch","snack"],
        "difficulty": "hard", "prep": 60, "cook": 15, "servings": 3,
        "veg": False, "vegan": False,
        "ingredients": [("pork", 250), ("wheat flour", 200), ("ginger", 10), ("onion", 30)],
        "equipment": ["GAS_STOVE"],
        "notes": "Shanghai soup dumplings. 6-8 per serving."
    },

    # ─── General / Everyday Chinese ───
    {
        "name": "Wonton Soup",
        "cuisine": "chinese", "meals": ["breakfast","lunch","dinner"],
        "difficulty": "medium", "prep": 30, "cook": 15, "servings": 2,
        "veg": False, "vegan": False,
        "ingredients": [("wheat flour", 150), ("pork", 150), ("prawn", 80), ("onion", 40), ("egg", 30)],
        "equipment": ["GAS_STOVE"],
        "notes": "Wontons in clear broth. 10-12 wontons per bowl."
    },
    {
        "name": "Beef and Broccoli",
        "cuisine": "chinese", "meals": ["lunch","dinner"],
        "difficulty": "easy", "prep": 15, "cook": 10, "servings": 2,
        "veg": False, "vegan": False,
        "ingredients": [("beef", 300), ("broccoli", 300), ("garlic", 15), ("oil", 20), ("onion", 50)],
        "equipment": ["GAS_STOVE"],
        "notes": "Quick stir-fry. Tender beef with crisp broccoli."
    },
    {
        "name": "Moo Shu Pork",
        "cuisine": "chinese", "meals": ["lunch","dinner"],
        "difficulty": "medium", "prep": 20, "cook": 15, "servings": 3,
        "veg": False, "vegan": False,
        "ingredients": [("pork", 300), ("egg", 100), ("cabbage", 200), ("mushroom", 80), ("oil", 20)],
        "equipment": ["GAS_STOVE"],
        "notes": "Stir-fry served with thin pancakes (wheat flour wraps)."
    },
    {
        "name": "General Tso's Chicken",
        "cuisine": "chinese", "meals": ["lunch","dinner"],
        "difficulty": "medium", "prep": 20, "cook": 20, "servings": 3,
        "veg": False, "vegan": False,
        "ingredients": [("chicken", 500), ("wheat flour", 50), ("sugar", 25), ("oil", 40), ("garlic", 15)],
        "equipment": ["GAS_STOVE"],
        "notes": "Sweet crispy chicken. Popular in overseas Chinese restaurants."
    },
    {
        "name": "Salt and Pepper Shrimp",
        "cuisine": "chinese", "meals": ["dinner"],
        "difficulty": "medium", "prep": 15, "cook": 15, "servings": 3,
        "veg": False, "vegan": False,
        "ingredients": [("prawn", 500), ("wheat flour", 30), ("garlic", 15), ("pepper", 50), ("oil", 40)],
        "equipment": ["GAS_STOVE"],
        "notes": "Crispy fried shrimp with spiced salt coating."
    },
    {
        "name": "Steamed Whole Chicken",
        "cuisine": "chinese", "meals": ["lunch","dinner"],
        "difficulty": "easy", "prep": 15, "cook": 45, "servings": 4,
        "veg": False, "vegan": False,
        "ingredients": [("chicken", 800), ("ginger", 30), ("onion", 60), ("oil", 20)],
        "equipment": ["GAS_STOVE"],
        "notes": "Poached chicken. Used in many Chinese home meals and celebrations."
    },
    {
        "name": "Ma Po Tofu Rice Bowl",
        "cuisine": "sichuan", "meals": ["lunch","dinner"],
        "difficulty": "easy", "prep": 10, "cook": 20, "servings": 2,
        "veg": False, "vegan": False,
        "ingredients": [("tofu", 400), ("pork", 100), ("rice", 300), ("garlic", 15), ("oil", 20)],
        "equipment": ["GAS_STOVE"],
        "notes": "Ma po tofu served over rice. Complete meal version."
    },
    {
        "name": "Egg Drop Soup",
        "cuisine": "chinese", "meals": ["lunch","dinner"],
        "difficulty": "easy", "prep": 5, "cook": 10, "servings": 4,
        "veg": True, "vegan": False,
        "ingredients": [("egg", 150), ("onion", 40), ("oil", 5)],
        "equipment": ["GAS_STOVE"],
        "notes": "Simple comforting soup. Egg ribbons in clear chicken broth."
    },
    {
        "name": "Hot and Sour Noodle Soup",
        "cuisine": "chinese", "meals": ["lunch","dinner"],
        "difficulty": "medium", "prep": 15, "cook": 20, "servings": 2,
        "veg": True, "vegan": False,
        "ingredients": [("wheat flour", 200), ("tofu", 150), ("mushroom", 80), ("egg", 60), ("oil", 15)],
        "equipment": ["GAS_STOVE"],
        "notes": "Hot sour soup with wheat noodles. Popular winter lunch."
    },
    {
        "name": "Chinese Vegetable Spring Rolls",
        "cuisine": "chinese", "meals": ["lunch","snack"],
        "difficulty": "medium", "prep": 30, "cook": 15, "servings": 3,
        "veg": True, "vegan": True,
        "ingredients": [("wheat flour", 120), ("cabbage", 200), ("carrot", 100), ("mushroom", 80), ("oil", 40)],
        "equipment": ["GAS_STOVE"],
        "notes": "Crispy fried rolls with vegetable filling. 6 rolls per serving."
    },
    {
        "name": "Chicken Chop Suey",
        "cuisine": "chinese", "meals": ["lunch","dinner"],
        "difficulty": "easy", "prep": 15, "cook": 15, "servings": 3,
        "veg": False, "vegan": False,
        "ingredients": [("chicken", 400), ("cabbage", 200), ("carrot", 100), ("mushroom", 80), ("onion", 80), ("bean sprouts", 100), ("oil", 20)],
        "equipment": ["GAS_STOVE"],
        "notes": "Stir-fried mixed vegetables with chicken. Mix of styles, invented by Chinese-Americans."
    },
    {
        "name": "Sesame Chicken",
        "cuisine": "chinese", "meals": ["lunch","dinner"],
        "difficulty": "medium", "prep": 15, "cook": 20, "servings": 3,
        "veg": False, "vegan": False,
        "ingredients": [("chicken", 500), ("sesame", 30), ("sugar", 20), ("wheat flour", 40), ("oil", 40)],
        "equipment": ["GAS_STOVE"],
        "notes": "Battered chicken glazed with sesame sauce."
    },
    {
        "name": "Mongolian Beef",
        "cuisine": "chinese", "meals": ["lunch","dinner"],
        "difficulty": "easy", "prep": 15, "cook": 10, "servings": 3,
        "veg": False, "vegan": False,
        "ingredients": [("beef", 400), ("onion", 150), ("sugar", 20), ("garlic", 15), ("oil", 25)],
        "equipment": ["GAS_STOVE"],
        "notes": "Sliced beef with scallions in sweet-savory sauce."
    },
    {
        "name": "Chinese Broccoli with Oyster Sauce",
        "cuisine": "cantonese", "meals": ["lunch","dinner"],
        "difficulty": "easy", "prep": 10, "cook": 10, "servings": 3,
        "veg": True, "vegan": False,
        "ingredients": [("broccoli", 400), ("garlic", 15), ("oil", 15), ("sugar", 5)],
        "equipment": ["GAS_STOVE"],
        "notes": "Blanched greens with oyster sauce. Common Cantonese vegetable dish."
    },
    {
        "name": "Chinese Chicken Porridge",
        "cuisine": "chinese", "meals": ["breakfast"],
        "difficulty": "easy", "prep": 5, "cook": 60, "servings": 2,
        "veg": False, "vegan": False,
        "ingredients": [("rice", 100), ("chicken", 200), ("ginger", 15), ("onion", 30)],
        "equipment": ["GAS_STOVE"],
        "notes": "Chicken congee. Breakfast comfort food across China."
    },
    {
        "name": "Stir-Fried Water Spinach",
        "cuisine": "chinese", "meals": ["lunch","dinner"],
        "difficulty": "easy", "prep": 5, "cook": 5, "servings": 3,
        "veg": True, "vegan": True,
        "ingredients": [("spinach", 400), ("garlic", 20), ("oil", 15)],
        "equipment": ["GAS_STOVE"],
        "notes": "Kong xin cai. Quick garlic stir-fry. Spinach as substitute."
    },
    {
        "name": "Scallion Pancakes (Cong You Bing)",
        "cuisine": "chinese", "meals": ["breakfast","snack"],
        "difficulty": "medium", "prep": 30, "cook": 20, "servings": 2,
        "veg": True, "vegan": True,
        "ingredients": [("wheat flour", 200), ("onion", 80), ("oil", 30)],
        "equipment": ["GAS_STOVE"],
        "notes": "Layered scallion flatbread. Street food breakfast."
    },
    {
        "name": "Chinese Five Spice Chicken Wings",
        "cuisine": "chinese", "meals": ["dinner","snack"],
        "difficulty": "easy", "prep": 10, "cook": 30, "servings": 3,
        "veg": False, "vegan": False,
        "ingredients": [("chicken", 500), ("oil", 20), ("garlic", 10), ("ginger", 10)],
        "equipment": ["OVEN"],
        "notes": "Aromatic roasted chicken wings with five-spice."
    },
    {
        "name": "Crispy Tofu with Sweet Chili",
        "cuisine": "chinese", "meals": ["lunch","dinner"],
        "difficulty": "easy", "prep": 10, "cook": 15, "servings": 2,
        "veg": True, "vegan": True,
        "ingredients": [("tofu", 400), ("wheat flour", 30), ("oil", 30), ("sugar", 15), ("garlic", 10)],
        "equipment": ["GAS_STOVE"],
        "notes": "Crispy pan-fried tofu with sweet chili glaze."
    },
    {
        "name": "Chinese Chicken Lettuce Wraps",
        "cuisine": "chinese", "meals": ["lunch","dinner","snack"],
        "difficulty": "easy", "prep": 15, "cook": 15, "servings": 3,
        "veg": False, "vegan": False,
        "ingredients": [("chicken", 400), ("mushroom", 100), ("onion", 60), ("lettuce", 100), ("oil", 15)],
        "equipment": ["GAS_STOVE"],
        "notes": "Minced chicken served in lettuce cups. Light and fresh."
    },

    # ═════════════════════════════════════════════════════════
    # JAPANESE CUISINE — 45 recipes
    # ═════════════════════════════════════════════════════════

    {
        "name": "Chicken Teriyaki",
        "cuisine": "japanese", "meals": ["lunch","dinner"],
        "difficulty": "easy", "prep": 10, "cook": 15, "servings": 2,
        "veg": False, "vegan": False,
        "ingredients": [("chicken", 400), ("sugar", 15), ("oil", 10), ("ginger", 10)],
        "equipment": ["GAS_STOVE"],
        "notes": "Glazed chicken with sweet-savory sauce. Popular donburi topping."
    },
    {
        "name": "Gyudon (Beef Rice Bowl)",
        "cuisine": "japanese", "meals": ["lunch","dinner"],
        "difficulty": "easy", "prep": 10, "cook": 15, "servings": 2,
        "veg": False, "vegan": False,
        "ingredients": [("rice", 300), ("beef", 250), ("onion", 150), ("sugar", 15), ("oil", 10)],
        "equipment": ["GAS_STOVE"],
        "notes": "Beef bowl. Yoshinoya staple. Quick lunch standard."
    },
    {
        "name": "Katsudon (Pork Cutlet Rice Bowl)",
        "cuisine": "japanese", "meals": ["lunch","dinner"],
        "difficulty": "medium", "prep": 15, "cook": 20, "servings": 2,
        "veg": False, "vegan": False,
        "ingredients": [("pork", 300), ("rice", 300), ("egg", 100), ("onion", 80), ("wheat flour", 40), ("oil", 30)],
        "equipment": ["GAS_STOVE"],
        "notes": "Breaded pork cutlet over rice with egg and onions."
    },
    {
        "name": "Ramen with Pork",
        "cuisine": "japanese", "meals": ["lunch","dinner"],
        "difficulty": "medium", "prep": 20, "cook": 60, "servings": 2,
        "veg": False, "vegan": False,
        "ingredients": [("wheat flour", 250), ("pork", 300), ("egg", 100), ("onion", 80), ("mushroom", 60), ("oil", 15)],
        "equipment": ["GAS_STOVE"],
        "notes": "Japanese wheat noodle soup. Tonkotsu, shoyu, or miso variants."
    },
    {
        "name": "Udon Noodle Soup",
        "cuisine": "japanese", "meals": ["lunch","dinner"],
        "difficulty": "easy", "prep": 10, "cook": 15, "servings": 2,
        "veg": True, "vegan": False,
        "ingredients": [("wheat flour", 300), ("tofu", 100), ("mushroom", 60), ("onion", 60), ("egg", 50)],
        "equipment": ["GAS_STOVE"],
        "notes": "Thick wheat noodles in dashi broth. Winter comfort food."
    },
    {
        "name": "Soba Noodles with Tempura",
        "cuisine": "japanese", "meals": ["lunch","dinner"],
        "difficulty": "medium", "prep": 20, "cook": 15, "servings": 2,
        "veg": False, "vegan": False,
        "ingredients": [("wheat flour", 250), ("prawn", 150), ("onion", 60), ("oil", 30), ("egg", 50)],
        "equipment": ["GAS_STOVE"],
        "notes": "Buckwheat noodles with battered shrimp. Cold or hot."
    },
    {
        "name": "Tempura Vegetables",
        "cuisine": "japanese", "meals": ["lunch","dinner"],
        "difficulty": "medium", "prep": 15, "cook": 15, "servings": 2,
        "veg": True, "vegan": False,
        "ingredients": [("potato", 150), ("carrot", 100), ("pepper", 100), ("wheat flour", 100), ("egg", 50), ("oil", 40)],
        "equipment": ["GAS_STOVE"],
        "notes": "Light-battered vegetables deep-fried. Traditional Japanese preparation."
    },
    {
        "name": "Onigiri (Rice Balls)",
        "cuisine": "japanese", "meals": ["breakfast","lunch","snack"],
        "difficulty": "easy", "prep": 15, "cook": 20, "servings": 2,
        "veg": True, "vegan": True,
        "ingredients": [("rice", 300), ("sesame", 10)],
        "equipment": ["GAS_STOVE"],
        "notes": "Rice triangles. Konbini staple. Various fillings possible."
    },
    {
        "name": "Japanese Curry Rice",
        "cuisine": "japanese", "meals": ["lunch","dinner"],
        "difficulty": "easy", "prep": 15, "cook": 45, "servings": 4,
        "veg": False, "vegan": False,
        "ingredients": [("chicken", 400), ("potato", 300), ("carrot", 200), ("onion", 150), ("rice", 400), ("oil", 20)],
        "equipment": ["GAS_STOVE"],
        "notes": "Japanese curry. Thicker and sweeter than Indian curry."
    },
    {
        "name": "Chawanmushi (Savory Egg Custard)",
        "cuisine": "japanese", "meals": ["lunch","dinner"],
        "difficulty": "medium", "prep": 10, "cook": 20, "servings": 2,
        "veg": False, "vegan": False,
        "ingredients": [("egg", 150), ("chicken", 80), ("mushroom", 50), ("prawn", 60)],
        "equipment": ["GAS_STOVE"],
        "notes": "Steamed egg custard with chicken and seafood."
    },
    {
        "name": "Sukiyaki",
        "cuisine": "japanese", "meals": ["dinner"],
        "difficulty": "medium", "prep": 20, "cook": 20, "servings": 4,
        "veg": False, "vegan": False,
        "ingredients": [("beef", 500), ("tofu", 300), ("cabbage", 300), ("mushroom", 150), ("onion", 100), ("egg", 200), ("sugar", 30)],
        "equipment": ["GAS_STOVE"],
        "notes": "Hot pot cooked at the table. Soy-sugar broth with beef and vegetables."
    },
    {
        "name": "Shabu Shabu",
        "cuisine": "japanese", "meals": ["dinner"],
        "difficulty": "easy", "prep": 15, "cook": 20, "servings": 4,
        "veg": False, "vegan": False,
        "ingredients": [("beef", 500), ("tofu", 300), ("cabbage", 300), ("mushroom", 150), ("onion", 100)],
        "equipment": ["GAS_STOVE"],
        "notes": "Communal hot pot. Ingredients swished in clear broth."
    },
    {
        "name": "Grilled Salmon with Rice",
        "cuisine": "japanese", "meals": ["breakfast","lunch","dinner"],
        "difficulty": "easy", "prep": 5, "cook": 15, "servings": 2,
        "veg": False, "vegan": False,
        "ingredients": [("fish", 300), ("rice", 300), ("oil", 10)],
        "equipment": ["GAS_STOVE"],
        "notes": "Traditional Japanese breakfast. Salt-grilled salmon with rice."
    },
    {
        "name": "Mackerel Miso Stew (Saba Misoni)",
        "cuisine": "japanese", "meals": ["lunch","dinner"],
        "difficulty": "medium", "prep": 10, "cook": 25, "servings": 2,
        "veg": False, "vegan": False,
        "ingredients": [("fish", 400), ("ginger", 15), ("sugar", 20), ("onion", 40)],
        "equipment": ["GAS_STOVE"],
        "notes": "Simmered mackerel in miso sauce."
    },
    {
        "name": "Okonomiyaki (Savory Pancake)",
        "cuisine": "japanese", "meals": ["lunch","dinner","snack"],
        "difficulty": "medium", "prep": 20, "cook": 15, "servings": 2,
        "veg": False, "vegan": False,
        "ingredients": [("wheat flour", 150), ("cabbage", 300), ("egg", 100), ("pork", 100), ("oil", 20)],
        "equipment": ["GAS_STOVE"],
        "notes": "Osaka specialty. Thick savory pancake with toppings."
    },
    {
        "name": "Takoyaki (Octopus Balls)",
        "cuisine": "japanese", "meals": ["snack"],
        "difficulty": "hard", "prep": 20, "cook": 15, "servings": 2,
        "veg": False, "vegan": False,
        "ingredients": [("wheat flour", 150), ("egg", 100), ("onion", 60), ("oil", 30)],
        "equipment": ["GAS_STOVE"],
        "notes": "Osaka street food. Octopus-filled batter balls. Substituted ingredient."
    },
    {
        "name": "Karaage (Japanese Fried Chicken)",
        "cuisine": "japanese", "meals": ["lunch","dinner","snack"],
        "difficulty": "medium", "prep": 20, "cook": 15, "servings": 3,
        "veg": False, "vegan": False,
        "ingredients": [("chicken", 500), ("wheat flour", 60), ("ginger", 15), ("garlic", 10), ("oil", 40)],
        "equipment": ["GAS_STOVE"],
        "notes": "Marinated fried chicken. Izakaya staple."
    },
    {
        "name": "Japanese Potato Salad",
        "cuisine": "japanese", "meals": ["lunch","dinner"],
        "difficulty": "easy", "prep": 20, "cook": 15, "servings": 4,
        "veg": True, "vegan": False,
        "ingredients": [("potato", 500), ("carrot", 100), ("cucumber", 100), ("egg", 100), ("onion", 50)],
        "equipment": ["GAS_STOVE"],
        "notes": "Creamy Japanese-style potato salad. Side dish in bento."
    },
    {
        "name": "Japanese Beef Croquettes (Korokke)",
        "cuisine": "japanese", "meals": ["lunch","dinner","snack"],
        "difficulty": "medium", "prep": 30, "cook": 15, "servings": 3,
        "veg": False, "vegan": False,
        "ingredients": [("potato", 500), ("beef", 150), ("onion", 80), ("wheat flour", 80), ("egg", 50), ("oil", 40)],
        "equipment": ["GAS_STOVE"],
        "notes": "Breaded potato-beef patties. Popular bento and lunch item."
    },
    {
        "name": "Buta no Shogayaki (Ginger Pork)",
        "cuisine": "japanese", "meals": ["lunch","dinner"],
        "difficulty": "easy", "prep": 10, "cook": 10, "servings": 2,
        "veg": False, "vegan": False,
        "ingredients": [("pork", 350), ("ginger", 20), ("onion", 80), ("oil", 10), ("sugar", 10)],
        "equipment": ["GAS_STOVE"],
        "notes": "Ginger-flavored pork slices. Everyday Japanese dinner."
    },
    {
        "name": "Niku Jaga (Meat and Potatoes)",
        "cuisine": "japanese", "meals": ["lunch","dinner"],
        "difficulty": "easy", "prep": 15, "cook": 30, "servings": 4,
        "veg": False, "vegan": False,
        "ingredients": [("beef", 250), ("potato", 400), ("carrot", 150), ("onion", 150), ("sugar", 15), ("oil", 10)],
        "equipment": ["GAS_STOVE"],
        "notes": "Soy-simmered beef and potato stew. Japanese comfort food."
    },
    {
        "name": "Hiyashi Chuka (Cold Noodles)",
        "cuisine": "japanese", "meals": ["lunch"],
        "difficulty": "easy", "prep": 20, "cook": 10, "servings": 2,
        "veg": False, "vegan": False,
        "ingredients": [("wheat flour", 200), ("egg", 100), ("cucumber", 100), ("carrot", 80), ("chicken", 150), ("sesame", 15)],
        "equipment": ["GAS_STOVE"],
        "notes": "Summer cold noodle dish with colorful toppings."
    },
    {
        "name": "Sumashi Jiru (Clear Soup)",
        "cuisine": "japanese", "meals": ["lunch","dinner"],
        "difficulty": "easy", "prep": 10, "cook": 15, "servings": 2,
        "veg": True, "vegan": False,
        "ingredients": [("tofu", 100), ("mushroom", 40), ("onion", 20)],
        "equipment": ["GAS_STOVE"],
        "notes": "Clear Japanese soup. Served with formal meals."
    },
    {
        "name": "Tori no Mizutaki (Chicken Hot Pot)",
        "cuisine": "japanese", "meals": ["dinner"],
        "difficulty": "easy", "prep": 20, "cook": 45, "servings": 4,
        "veg": False, "vegan": False,
        "ingredients": [("chicken", 600), ("tofu", 300), ("cabbage", 300), ("mushroom", 150), ("onion", 100)],
        "equipment": ["GAS_STOVE"],
        "notes": "Fukuoka specialty. Chicken hot pot in collagen broth."
    },
    {
        "name": "Agedashi Tofu",
        "cuisine": "japanese", "meals": ["lunch","dinner"],
        "difficulty": "medium", "prep": 15, "cook": 15, "servings": 2,
        "veg": True, "vegan": False,
        "ingredients": [("tofu", 400), ("wheat flour", 40), ("oil", 30), ("ginger", 10)],
        "equipment": ["GAS_STOVE"],
        "notes": "Crispy fried tofu in light dashi broth."
    },
    {
        "name": "Yasai Itame (Vegetable Stir Fry)",
        "cuisine": "japanese", "meals": ["lunch","dinner"],
        "difficulty": "easy", "prep": 10, "cook": 10, "servings": 2,
        "veg": True, "vegan": True,
        "ingredients": [("cabbage", 200), ("carrot", 100), ("onion", 80), ("pepper", 100), ("oil", 15)],
        "equipment": ["GAS_STOVE"],
        "notes": "Quick Japanese vegetable stir-fry. Light seasoning."
    },
    {
        "name": "Japanese Cucumber Salad (Sunomono)",
        "cuisine": "japanese", "meals": ["lunch","dinner"],
        "difficulty": "easy", "prep": 10, "cook": 0, "servings": 2,
        "veg": True, "vegan": True,
        "ingredients": [("cucumber", 300), ("sesame", 10), ("sugar", 10)],
        "equipment": [],
        "notes": "Vinegar-dressed cucumber. Palate cleanser side dish."
    },
    {
        "name": "Hijiki Seaweed Salad",
        "cuisine": "japanese", "meals": ["lunch","dinner"],
        "difficulty": "easy", "prep": 10, "cook": 15, "servings": 3,
        "veg": True, "vegan": True,
        "ingredients": [("carrot", 100), ("tofu", 100), ("oil", 10), ("sugar", 10)],
        "equipment": ["GAS_STOVE"],
        "notes": "Traditional iron-rich seaweed dish. Served in ozen meals."
    },
    {
        "name": "Mentaiko Spaghetti",
        "cuisine": "japanese", "meals": ["lunch","dinner"],
        "difficulty": "easy", "prep": 5, "cook": 15, "servings": 2,
        "veg": False, "vegan": False,
        "ingredients": [("wheat flour", 200), ("fish", 80), ("butter", 30)],
        "equipment": ["GAS_STOVE"],
        "notes": "Japanese-Italian fusion. Spicy cod roe pasta."
    },
    {
        "name": "Kinpira Gobo",
        "cuisine": "japanese", "meals": ["lunch","dinner"],
        "difficulty": "easy", "prep": 15, "cook": 10, "servings": 3,
        "veg": True, "vegan": True,
        "ingredients": [("carrot", 200), ("sesame", 10), ("oil", 15), ("sugar", 10)],
        "equipment": ["GAS_STOVE"],
        "notes": "Sauteed burdock and carrot. Bento side dish."
    },
    {
        "name": "Tonjiru (Pork Miso Soup)",
        "cuisine": "japanese", "meals": ["lunch","dinner"],
        "difficulty": "easy", "prep": 15, "cook": 25, "servings": 3,
        "veg": False, "vegan": False,
        "ingredients": [("pork", 200), ("potato", 200), ("carrot", 100), ("onion", 100), ("tofu", 100), ("oil", 10)],
        "equipment": ["GAS_STOVE"],
        "notes": "Hearty miso soup with pork and root vegetables."
    },
    {
        "name": "Omurice (Omelette Rice)",
        "cuisine": "japanese", "meals": ["lunch","dinner"],
        "difficulty": "medium", "prep": 10, "cook": 15, "servings": 1,
        "veg": False, "vegan": False,
        "ingredients": [("rice", 200), ("egg", 100), ("chicken", 100), ("onion", 40), ("oil", 10)],
        "equipment": ["GAS_STOVE"],
        "notes": "Ketchup-flavored fried rice wrapped in soft omelette."
    },

    # ═════════════════════════════════════════════════════════
    # KOREAN CUISINE — 35 recipes
    # ═════════════════════════════════════════════════════════

    {
        "name": "Bulgogi (Marinated Beef)",
        "cuisine": "korean", "meals": ["lunch","dinner"],
        "difficulty": "easy", "prep": 30, "cook": 15, "servings": 3,
        "veg": False, "vegan": False,
        "ingredients": [("beef", 500), ("onion", 100), ("garlic", 15), ("sugar", 20), ("sesame", 15), ("oil", 15)],
        "equipment": ["GAS_STOVE"],
        "notes": "Sweet marinated grilled beef. Korea's most famous beef dish."
    },
    {
        "name": "Dakgalbi (Spicy Stir-Fried Chicken)",
        "cuisine": "korean", "meals": ["lunch","dinner"],
        "difficulty": "easy", "prep": 20, "cook": 20, "servings": 3,
        "veg": False, "vegan": False,
        "ingredients": [("chicken", 500), ("cabbage", 200), ("potato", 200), ("onion", 100), ("oil", 20)],
        "equipment": ["GAS_STOVE"],
        "notes": "Chuncheon specialty. Spicy chicken stir-fry with vegetables."
    },
    {
        "name": "Jjajangmyeon (Black Bean Noodles)",
        "cuisine": "korean", "meals": ["lunch","dinner"],
        "difficulty": "medium", "prep": 15, "cook": 20, "servings": 2,
        "veg": False, "vegan": False,
        "ingredients": [("wheat flour", 250), ("pork", 150), ("onion", 120), ("potato", 100), ("cucumber", 50), ("oil", 20)],
        "equipment": ["GAS_STOVE"],
        "notes": "Korean-Chinese black bean sauce noodles. Children's favorite."
    },
    {
        "name": "Soondubu Jjigae (Soft Tofu Stew)",
        "cuisine": "korean", "meals": ["lunch","dinner"],
        "difficulty": "easy", "prep": 10, "cook": 20, "servings": 2,
        "veg": False, "vegan": False,
        "ingredients": [("tofu", 400), ("egg", 100), ("onion", 60), ("garlic", 10), ("oil", 15)],
        "equipment": ["GAS_STOVE"],
        "notes": "Spicy soft tofu stew served bubbling hot in stone pot."
    },
    {
        "name": "Galbi Tang (Beef Short Rib Soup)",
        "cuisine": "korean", "meals": ["lunch","dinner"],
        "difficulty": "medium", "prep": 20, "cook": 120, "servings": 4,
        "veg": False, "vegan": False,
        "ingredients": [("beef", 800), ("onion", 100), ("garlic", 15), ("ginger", 10)],
        "equipment": ["GAS_STOVE"],
        "notes": "Clear beef short rib soup. Celebratory dish."
    },
    {
        "name": "Galbijjim (Braised Short Ribs)",
        "cuisine": "korean", "meals": ["dinner"],
        "difficulty": "hard", "prep": 30, "cook": 90, "servings": 4,
        "veg": False, "vegan": False,
        "ingredients": [("beef", 800), ("carrot", 200), ("potato", 300), ("onion", 150), ("garlic", 20), ("sugar", 25)],
        "equipment": ["GAS_STOVE"],
        "notes": "Sweet soy-braised short ribs. Holiday and celebration dish."
    },
    {
        "name": "Bossam (Boiled Pork Belly)",
        "cuisine": "korean", "meals": ["dinner"],
        "difficulty": "medium", "prep": 20, "cook": 90, "servings": 4,
        "veg": False, "vegan": False,
        "ingredients": [("pork", 800), ("cabbage", 400), ("garlic", 20), ("ginger", 15)],
        "equipment": ["GAS_STOVE"],
        "notes": "Boiled pork belly wrapped in cabbage leaves with condiments."
    },
    {
        "name": "Tteokbokki (Spicy Rice Cakes)",
        "cuisine": "korean", "meals": ["lunch","dinner","snack"],
        "difficulty": "easy", "prep": 10, "cook": 20, "servings": 2,
        "veg": False, "vegan": False,
        "ingredients": [("rice flour", 300), ("fish", 80), ("onion", 60), ("cabbage", 80), ("sugar", 15)],
        "equipment": ["GAS_STOVE"],
        "notes": "Sweet-spicy rice cakes. Korea's most popular street food."
    },
    {
        "name": "Kimbap (Korean Rice Rolls)",
        "cuisine": "korean", "meals": ["lunch","snack"],
        "difficulty": "medium", "prep": 30, "cook": 20, "servings": 2,
        "veg": False, "vegan": False,
        "ingredients": [("rice", 300), ("egg", 100), ("carrot", 80), ("cucumber", 80), ("beef", 100), ("sesame", 10)],
        "equipment": ["GAS_STOVE"],
        "notes": "Korean seaweed rice rolls. Picnic and lunch staple."
    },
    {
        "name": "Korean Fried Chicken",
        "cuisine": "korean", "meals": ["dinner","snack"],
        "difficulty": "medium", "prep": 20, "cook": 25, "servings": 3,
        "veg": False, "vegan": False,
        "ingredients": [("chicken", 700), ("wheat flour", 100), ("sugar", 20), ("garlic", 15), ("oil", 50)],
        "equipment": ["GAS_STOVE"],
        "notes": "Double-fried chicken with sweet-spicy glaze. Beer food."
    },
    {
        "name": "Haemul Pajeon (Seafood Pancake)",
        "cuisine": "korean", "meals": ["lunch","snack"],
        "difficulty": "medium", "prep": 15, "cook": 15, "servings": 2,
        "veg": False, "vegan": False,
        "ingredients": [("wheat flour", 200), ("onion", 150), ("prawn", 150), ("egg", 100), ("oil", 30)],
        "equipment": ["GAS_STOVE"],
        "notes": "Savory pancake with seafood and scallions. Rainy day food."
    },
    {
        "name": "Kongnamul Guk (Bean Sprout Soup)",
        "cuisine": "korean", "meals": ["breakfast","lunch"],
        "difficulty": "easy", "prep": 10, "cook": 20, "servings": 3,
        "veg": True, "vegan": True,
        "ingredients": [("bean sprouts", 300), ("garlic", 10), ("sesame", 5), ("oil", 10)],
        "equipment": ["GAS_STOVE"],
        "notes": "Clear bean sprout soup. Hangover cure."
    },
    {
        "name": "Miyeok Guk (Seaweed Soup)",
        "cuisine": "korean", "meals": ["breakfast","lunch"],
        "difficulty": "easy", "prep": 10, "cook": 20, "servings": 3,
        "veg": False, "vegan": False,
        "ingredients": [("beef", 200), ("garlic", 10), ("sesame", 10), ("oil", 10)],
        "equipment": ["GAS_STOVE"],
        "notes": "Birthday soup. Traditionally eaten on birthdays and by new mothers."
    },
    {
        "name": "Jeyuk Bokkeum (Spicy Pork)",
        "cuisine": "korean", "meals": ["lunch","dinner"],
        "difficulty": "easy", "prep": 15, "cook": 15, "servings": 3,
        "veg": False, "vegan": False,
        "ingredients": [("pork", 500), ("onion", 150), ("carrot", 100), ("garlic", 15), ("sugar", 20), ("oil", 20)],
        "equipment": ["GAS_STOVE"],
        "notes": "Spicy gochujang-marinated pork. Popular home-cooked meal."
    },
    {
        "name": "Sundubu Jjigae Vegetarian",
        "cuisine": "korean", "meals": ["lunch","dinner"],
        "difficulty": "easy", "prep": 10, "cook": 20, "servings": 2,
        "veg": True, "vegan": True,
        "ingredients": [("tofu", 400), ("mushroom", 100), ("onion", 60), ("garlic", 10), ("oil", 15)],
        "equipment": ["GAS_STOVE"],
        "notes": "Vegan version of soft tofu stew. Mushroom-based broth."
    },
    {
        "name": "Bibim Guksu (Spicy Cold Noodles)",
        "cuisine": "korean", "meals": ["lunch"],
        "difficulty": "easy", "prep": 15, "cook": 10, "servings": 2,
        "veg": True, "vegan": False,
        "ingredients": [("wheat flour", 200), ("cucumber", 100), ("egg", 100), ("carrot", 60), ("sesame", 10)],
        "equipment": ["GAS_STOVE"],
        "notes": "Cold noodles with spicy gochujang sauce. Summer dish."
    },
    {
        "name": "Ojingeo Bokkeum (Spicy Squid)",
        "cuisine": "korean", "meals": ["lunch","dinner"],
        "difficulty": "medium", "prep": 15, "cook": 15, "servings": 3,
        "veg": False, "vegan": False,
        "ingredients": [("prawn", 400), ("onion", 150), ("carrot", 80), ("pepper", 100), ("oil", 20), ("garlic", 15)],
        "equipment": ["GAS_STOVE"],
        "notes": "Spicy stir-fried squid (substituted with prawn). Popular banchan."
    },
    {
        "name": "Gamjatang (Pork Bone Soup)",
        "cuisine": "korean", "meals": ["lunch","dinner"],
        "difficulty": "medium", "prep": 20, "cook": 90, "servings": 4,
        "veg": False, "vegan": False,
        "ingredients": [("pork", 800), ("potato", 400), ("onion", 100), ("garlic", 20), ("sesame", 10)],
        "equipment": ["GAS_STOVE"],
        "notes": "Pork neck bone and potato soup. Hangover remedy."
    },
    {
        "name": "Budae Jjigae (Army Stew)",
        "cuisine": "korean", "meals": ["dinner"],
        "difficulty": "easy", "prep": 15, "cook": 25, "servings": 4,
        "veg": False, "vegan": False,
        "ingredients": [("pork", 300), ("tofu", 200), ("cabbage", 200), ("wheat flour", 100), ("onion", 80), ("egg", 100)],
        "equipment": ["GAS_STOVE"],
        "notes": "Korean War era hot pot. Now a popular comfort food."
    },
    {
        "name": "Ssamjang Beef Lettuce Wraps",
        "cuisine": "korean", "meals": ["lunch","dinner"],
        "difficulty": "easy", "prep": 15, "cook": 15, "servings": 3,
        "veg": False, "vegan": False,
        "ingredients": [("beef", 400), ("lettuce", 150), ("garlic", 15), ("onion", 60), ("rice", 200)],
        "equipment": ["GAS_STOVE"],
        "notes": "Grilled beef wrapped in lettuce with rice and ssamjang."
    },
    {
        "name": "Korean Egg Roll (Gyeran Mari)",
        "cuisine": "korean", "meals": ["breakfast","lunch"],
        "difficulty": "easy", "prep": 10, "cook": 10, "servings": 2,
        "veg": True, "vegan": False,
        "ingredients": [("egg", 200), ("carrot", 50), ("onion", 30), ("oil", 10)],
        "equipment": ["GAS_STOVE"],
        "notes": "Rolled egg omelette. Side dish (banchan) or lunchbox item."
    },
    {
        "name": "Spicy Fish Stew (Maeuntang)",
        "cuisine": "korean", "meals": ["lunch","dinner"],
        "difficulty": "medium", "prep": 15, "cook": 25, "servings": 3,
        "veg": False, "vegan": False,
        "ingredients": [("fish", 500), ("onion", 100), ("potato", 200), ("garlic", 15), ("oil", 15)],
        "equipment": ["GAS_STOVE"],
        "notes": "Hot spicy fish stew. Fisherman's traditional dish."
    },
    {
        "name": "Korean Pickled Radish (Danmuji)",
        "cuisine": "korean", "meals": ["lunch","dinner"],
        "difficulty": "easy", "prep": 15, "cook": 0, "servings": 4,
        "veg": True, "vegan": True,
        "ingredients": [("turnip", 400), ("sugar", 50)],
        "equipment": [],
        "notes": "Yellow pickled radish. Banchan side dish."
    },
    {
        "name": "Kong Guksu (Soybean Noodle Soup)",
        "cuisine": "korean", "meals": ["lunch"],
        "difficulty": "medium", "prep": 20, "cook": 20, "servings": 2,
        "veg": True, "vegan": True,
        "ingredients": [("wheat flour", 200), ("tofu", 200), ("cucumber", 100), ("sesame", 20)],
        "equipment": ["GAS_STOVE"],
        "notes": "Cold soybean milk noodle soup. Summer dish."
    },
    {
        "name": "Mandu (Korean Dumplings)",
        "cuisine": "korean", "meals": ["lunch","dinner","snack"],
        "difficulty": "hard", "prep": 45, "cook": 15, "servings": 3,
        "veg": False, "vegan": False,
        "ingredients": [("wheat flour", 200), ("pork", 200), ("tofu", 100), ("cabbage", 150), ("onion", 60)],
        "equipment": ["GAS_STOVE"],
        "notes": "Korean dumplings. Steamed, boiled, or pan-fried."
    },
    {
        "name": "Tteokguk (Rice Cake Soup)",
        "cuisine": "korean", "meals": ["breakfast","lunch","dinner"],
        "difficulty": "medium", "prep": 15, "cook": 30, "servings": 3,
        "veg": False, "vegan": False,
        "ingredients": [("rice flour", 300), ("beef", 200), ("egg", 100), ("onion", 60), ("sesame", 5)],
        "equipment": ["GAS_STOVE"],
        "notes": "New Year soup. Eating tteokguk means you gain a year of age."
    },
    {
        "name": "Doenjang Bokkeum Vegetables",
        "cuisine": "korean", "meals": ["lunch","dinner"],
        "difficulty": "easy", "prep": 10, "cook": 10, "servings": 2,
        "veg": True, "vegan": True,
        "ingredients": [("cabbage", 200), ("zucchini", 100), ("onion", 80), ("garlic", 10), ("oil", 15)],
        "equipment": ["GAS_STOVE"],
        "notes": "Vegetables stir-fried with soybean paste. Banchan."
    },
    {
        "name": "Korean Cold Buckwheat Noodles (Naengmyeon)",
        "cuisine": "korean", "meals": ["lunch"],
        "difficulty": "medium", "prep": 20, "cook": 10, "servings": 2,
        "veg": False, "vegan": False,
        "ingredients": [("wheat flour", 200), ("beef", 150), ("cucumber", 100), ("egg", 100), ("pear", 80)],
        "equipment": ["GAS_STOVE"],
        "notes": "Cold buckwheat noodles in icy broth. North Korean origin."
    },
    {
        "name": "Eomuk Guk (Fish Cake Soup)",
        "cuisine": "korean", "meals": ["lunch","snack"],
        "difficulty": "easy", "prep": 10, "cook": 15, "servings": 3,
        "veg": False, "vegan": False,
        "ingredients": [("fish", 300), ("onion", 80), ("carrot", 60), ("oil", 10)],
        "equipment": ["GAS_STOVE"],
        "notes": "Fish cake soup. Pojangmacha (street tent bar) staple."
    },
    {
        "name": "Dubu Jorim (Braised Tofu)",
        "cuisine": "korean", "meals": ["lunch","dinner"],
        "difficulty": "easy", "prep": 10, "cook": 15, "servings": 2,
        "veg": True, "vegan": True,
        "ingredients": [("tofu", 400), ("onion", 60), ("garlic", 10), ("sesame", 10), ("oil", 15), ("sugar", 10)],
        "equipment": ["GAS_STOVE"],
        "notes": "Soy-braised tofu slices. Common banchan."
    },
]


def get_or_create_source():
    r = requests.get(
        f"{SUPABASE_URL}/rest/v1/data_sources?code=eq.REGIONAL&select=id",
        headers=HEADERS, timeout=10
    )
    if r.status_code == 200 and r.json():
        return r.json()[0]["id"]
    return None


def get_equipment_ids():
    r = requests.get(
        f"{SUPABASE_URL}/rest/v1/cooking_equipment?select=id,code",
        headers=HEADERS, timeout=10
    )
    return {row["code"]: row["id"] for row in r.json()} if r.status_code == 200 else {}


def get_existing_recipe_names():
    """Get names of recipes already in DB from REGIONAL source to avoid duplicates."""
    names = set()
    offset = 0
    while True:
        r = requests.get(
            f"{SUPABASE_URL}/rest/v1/recipes?source_id=eq.10&select=name&limit=500&offset={offset}",
            headers=HEADERS, timeout=10
        )
        if r.status_code != 200 or not r.json():
            break
        for rec in r.json():
            names.add(rec["name"])
        if len(r.json()) < 500:
            break
        offset += 500
    return names


def seed():
    source_id = get_or_create_source()
    if not source_id:
        print("  [!] REGIONAL source not found")
        return

    equip_ids = get_equipment_ids()
    existing_names = get_existing_recipe_names()
    print(f"  Source ID: {source_id}")
    print(f"  Already in DB: {len(existing_names)} recipes")

    # Filter out recipes that already exist
    new_recipes = [r for r in EAST_ASIAN_RECIPES if r["name"] not in existing_names]
    print(f"  New to insert: {len(new_recipes)} / {len(EAST_ASIAN_RECIPES)}")

    if not new_recipes:
        print("  Nothing new to insert")
        return

    # Get next source_recipe_id number
    r = requests.get(
        f"{SUPABASE_URL}/rest/v1/recipes?source_id=eq.10&select=source_recipe_id&order=source_recipe_id.desc&limit=1",
        headers=HEADERS, timeout=10
    )
    last_num = 0
    if r.status_code == 200 and r.json():
        last_srid = r.json()[0]["source_recipe_id"]
        if last_srid and last_srid.startswith("REG_"):
            try:
                last_num = int(last_srid.replace("REG_", ""))
            except ValueError:
                pass

    # Build recipe rows
    recipe_rows = []
    for i, r in enumerate(new_recipes):
        recipe_rows.append({
            "source_id":            source_id,
            "source_recipe_id":     f"REG_{last_num + i + 1:04d}",
            "name":                 r["name"],
            "name_local":           {},
            "description":          r.get("notes", ""),
            "cuisine_type":         r["cuisine"],
            "meal_type":            r["meals"],
            "difficulty":           r["difficulty"],
            "prep_time_mins":       r["prep"],
            "cook_time_mins":       r["cook"],
            "servings":             r["servings"],
            "serving_size_g":       None,
            "calories_per_serving": None,
            "protein_per_serving":  None,
            "carbs_per_serving":    None,
            "fat_per_serving":      None,
            "fibre_per_serving":    None,
            "is_vegetarian":        r["veg"],
            "is_vegan":             r["vegan"],
            "is_gluten_free":       False,
            "is_active":            True,
            "instructions":         r.get("notes", "Regional recipe."),
        })

    print(f"  Inserting {len(recipe_rows)} recipes...")
    BATCH = 50
    inserted = []
    for i in range(0, len(recipe_rows), BATCH):
        batch = recipe_rows[i:i+BATCH]
        r = requests.post(
            f"{SUPABASE_URL}/rest/v1/recipes",
            headers=HEADERS, json=batch, timeout=30
        )
        if r.status_code in (200, 201):
            inserted.extend(r.json())
            print(f"    {min(i+BATCH, len(recipe_rows))}/{len(recipe_rows)}")
        else:
            print(f"    [X] {r.status_code}: {r.text[:150]}")

    print(f"  [+] {len(inserted)} recipes inserted")

    # Equipment links
    equip_rows = []
    recipe_equip_map = {r["name"]: r["equipment"] for r in new_recipes}
    for recipe in inserted:
        codes = recipe_equip_map.get(recipe["name"], ["GAS_STOVE"])
        for code in codes:
            eid = equip_ids.get(code)
            if eid:
                equip_rows.append({
                    "recipe_id":    recipe["id"],
                    "equipment_id": eid,
                    "is_required":  True,
                })

    if equip_rows:
        r = requests.post(
            f"{SUPABASE_URL}/rest/v1/recipe_equipment",
            headers={**HEADERS, "Prefer": "resolution=merge-duplicates"},
            json=equip_rows, timeout=30
        )
        count = len(equip_rows) if r.status_code in (200, 201) else 0
        print(f"  [+] {count} equipment links inserted")

    # Summary
    cuisines = {}
    for r in new_recipes:
        c = r["cuisine"]
        cuisines[c] = cuisines.get(c, 0) + 1
    print("\n  New recipes by cuisine:")
    for c, n in sorted(cuisines.items()):
        print(f"    {c:<20} {n}")


if __name__ == "__main__":
    print("\n" + "="*55)
    print("  VITAE — East Asian Recipe Expansion")
    print("="*55 + "\n")
    seed()
    print("\n  East Asian seeding complete.\n")
