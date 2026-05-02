"""
VITAE — Regional Recipe Expansion Part 2: Southeast Asian
===========================================================
Adds 140 curated recipes across:
  Thai (30), Vietnamese (30), Indonesian/Malaysian (40), Filipino (30),
  Plus 10 additional pan-SE-Asian dishes

Sources referenced:
- ASEAN Food Composition Tables (Mahidol University, 2014)
- Thai Food Composition Database 2015 (INMUCAL, Mahidol)
- FAO Food Composition Table for Use in East Asia
- Vietnamese Food Composition Table (2000)
- Philippine Food Composition Tables (FNRI, 1997)
- SMILING project food composition tables (Cambodia, Laos, Thailand, Vietnam, Indonesia)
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

SOUTHEAST_ASIAN_RECIPES = [

    # ═════════════════════════════════════════════════════════
    # THAI CUISINE — 30 recipes
    # ═════════════════════════════════════════════════════════
    {
        "name": "Green Curry Chicken (Gaeng Keow Wan Gai)",
        "cuisine": "thai", "meals": ["lunch","dinner"],
        "difficulty": "medium", "prep": 20, "cook": 25, "servings": 3,
        "veg": False, "vegan": False,
        "ingredients": [("chicken", 400), ("coconut", 300), ("eggplant", 150), ("pepper", 80), ("garlic", 15), ("oil", 20)],
        "equipment": ["GAS_STOVE"],
        "notes": "Thai green curry. Fresh green chilies and Thai basil give it the signature color."
    },
    {
        "name": "Red Curry Beef (Gaeng Phed Nuea)",
        "cuisine": "thai", "meals": ["lunch","dinner"],
        "difficulty": "medium", "prep": 20, "cook": 30, "servings": 3,
        "veg": False, "vegan": False,
        "ingredients": [("beef", 400), ("coconut", 300), ("pepper", 100), ("garlic", 15), ("oil", 20), ("sugar", 15)],
        "equipment": ["GAS_STOVE"],
        "notes": "Thai red curry with tender beef. Richer than green curry."
    },
    {
        "name": "Massaman Curry",
        "cuisine": "thai", "meals": ["lunch","dinner"],
        "difficulty": "medium", "prep": 20, "cook": 60, "servings": 4,
        "veg": False, "vegan": False,
        "ingredients": [("beef", 500), ("potato", 400), ("coconut", 400), ("peanut", 60), ("onion", 150), ("oil", 20)],
        "equipment": ["GAS_STOVE"],
        "notes": "Muslim-influenced Thai curry with potatoes and peanuts. Sweet and mild."
    },
    {
        "name": "Panang Curry",
        "cuisine": "thai", "meals": ["lunch","dinner"],
        "difficulty": "medium", "prep": 15, "cook": 25, "servings": 3,
        "veg": False, "vegan": False,
        "ingredients": [("chicken", 400), ("coconut", 250), ("peanut", 40), ("garlic", 15), ("oil", 20)],
        "equipment": ["GAS_STOVE"],
        "notes": "Thick creamy Thai curry with peanut base. Drier than green/red curry."
    },
    {
        "name": "Thai Basil Chicken (Pad Kra Pao Gai)",
        "cuisine": "thai", "meals": ["lunch","dinner"],
        "difficulty": "easy", "prep": 10, "cook": 10, "servings": 2,
        "veg": False, "vegan": False,
        "ingredients": [("chicken", 300), ("rice", 300), ("egg", 100), ("garlic", 15), ("pepper", 50), ("oil", 15)],
        "equipment": ["GAS_STOVE"],
        "notes": "Thai street food staple. Minced chicken with holy basil over rice with fried egg."
    },
    {
        "name": "Thai Fried Rice (Khao Pad)",
        "cuisine": "thai", "meals": ["lunch","dinner"],
        "difficulty": "easy", "prep": 10, "cook": 15, "servings": 2,
        "veg": False, "vegan": False,
        "ingredients": [("rice", 300), ("egg", 100), ("prawn", 150), ("onion", 60), ("garlic", 15), ("oil", 20)],
        "equipment": ["GAS_STOVE"],
        "notes": "Simple Thai fried rice. Light, served with cucumber and lime."
    },
    {
        "name": "Pineapple Fried Rice",
        "cuisine": "thai", "meals": ["lunch","dinner"],
        "difficulty": "easy", "prep": 15, "cook": 15, "servings": 2,
        "veg": False, "vegan": False,
        "ingredients": [("rice", 300), ("pineapple", 150), ("prawn", 100), ("egg", 100), ("onion", 60), ("oil", 20)],
        "equipment": ["GAS_STOVE"],
        "notes": "Sweet-savory fried rice with pineapple. Served in pineapple shell."
    },
    {
        "name": "Pad See Ew",
        "cuisine": "thai", "meals": ["lunch","dinner"],
        "difficulty": "easy", "prep": 15, "cook": 15, "servings": 2,
        "veg": False, "vegan": False,
        "ingredients": [("rice noodles", 300), ("chicken", 200), ("egg", 100), ("broccoli", 150), ("garlic", 15), ("oil", 20)],
        "equipment": ["GAS_STOVE"],
        "notes": "Wide rice noodles with soy sauce and Chinese broccoli."
    },
    {
        "name": "Drunken Noodles (Pad Kee Mao)",
        "cuisine": "thai", "meals": ["lunch","dinner"],
        "difficulty": "medium", "prep": 15, "cook": 15, "servings": 2,
        "veg": False, "vegan": False,
        "ingredients": [("rice noodles", 300), ("chicken", 200), ("pepper", 80), ("garlic", 15), ("onion", 60), ("oil", 20)],
        "equipment": ["GAS_STOVE"],
        "notes": "Spicy stir-fried rice noodles with holy basil. No alcohol despite the name."
    },
    {
        "name": "Thai Papaya Salad (Som Tum)",
        "cuisine": "thai", "meals": ["lunch","snack"],
        "difficulty": "easy", "prep": 15, "cook": 0, "servings": 2,
        "veg": True, "vegan": True,
        "ingredients": [("cabbage", 300), ("carrot", 80), ("peanut", 30), ("tomato", 80), ("garlic", 10), ("lemon", 30)],
        "equipment": [],
        "notes": "Pounded papaya salad. Iconic Thai dish from Isan region."
    },
    {
        "name": "Thai Mango Sticky Rice",
        "cuisine": "thai", "meals": ["snack"],
        "difficulty": "easy", "prep": 15, "cook": 20, "servings": 2,
        "veg": True, "vegan": True,
        "ingredients": [("rice", 200), ("mango", 300), ("coconut", 150), ("sugar", 30)],
        "equipment": ["GAS_STOVE"],
        "notes": "Sweet sticky rice with ripe mango and coconut milk. Famous dessert."
    },
    {
        "name": "Thai Basil Eggplant",
        "cuisine": "thai", "meals": ["lunch","dinner"],
        "difficulty": "easy", "prep": 10, "cook": 15, "servings": 2,
        "veg": True, "vegan": True,
        "ingredients": [("eggplant", 400), ("pepper", 80), ("garlic", 15), ("onion", 60), ("oil", 20)],
        "equipment": ["GAS_STOVE"],
        "notes": "Spicy stir-fried eggplant with Thai basil."
    },
    {
        "name": "Thai Chicken Coconut Soup (Tom Kha Gai)",
        "cuisine": "thai", "meals": ["lunch","dinner"],
        "difficulty": "medium", "prep": 15, "cook": 20, "servings": 3,
        "veg": False, "vegan": False,
        "ingredients": [("chicken", 400), ("coconut", 350), ("mushroom", 100), ("ginger", 20), ("lemon", 30)],
        "equipment": ["GAS_STOVE"],
        "notes": "Creamy coconut chicken soup with galangal. Milder than tom yum."
    },
    {
        "name": "Khao Soi (Northern Thai Curry Noodles)",
        "cuisine": "thai", "meals": ["lunch","dinner"],
        "difficulty": "medium", "prep": 20, "cook": 25, "servings": 2,
        "veg": False, "vegan": False,
        "ingredients": [("wheat flour", 250), ("chicken", 300), ("coconut", 300), ("onion", 80), ("lemon", 20), ("oil", 20)],
        "equipment": ["GAS_STOVE"],
        "notes": "Chiang Mai specialty. Curry noodles topped with crispy fried noodles."
    },
    {
        "name": "Thai Peanut Sauce Chicken Satay",
        "cuisine": "thai", "meals": ["snack","dinner"],
        "difficulty": "medium", "prep": 30, "cook": 15, "servings": 3,
        "veg": False, "vegan": False,
        "ingredients": [("chicken", 500), ("peanut", 100), ("coconut", 150), ("garlic", 15), ("oil", 15)],
        "equipment": ["GAS_STOVE"],
        "notes": "Grilled chicken skewers with peanut dipping sauce."
    },
    {
        "name": "Thai Glass Noodle Salad (Yam Woon Sen)",
        "cuisine": "thai", "meals": ["lunch","dinner"],
        "difficulty": "easy", "prep": 20, "cook": 15, "servings": 3,
        "veg": False, "vegan": False,
        "ingredients": [("rice noodles", 150), ("pork", 150), ("prawn", 100), ("peanut", 30), ("onion", 60), ("lemon", 30)],
        "equipment": ["GAS_STOVE"],
        "notes": "Spicy glass noodle salad with ground pork and shrimp."
    },
    {
        "name": "Thai Beef Salad (Yam Nuea)",
        "cuisine": "thai", "meals": ["lunch","dinner"],
        "difficulty": "easy", "prep": 15, "cook": 10, "servings": 2,
        "veg": False, "vegan": False,
        "ingredients": [("beef", 300), ("cucumber", 150), ("onion", 80), ("tomato", 100), ("lemon", 30), ("peanut", 20)],
        "equipment": ["GAS_STOVE"],
        "notes": "Grilled beef salad with herbs and lime dressing. Very spicy."
    },
    {
        "name": "Thai Chicken Rice (Khao Man Gai)",
        "cuisine": "thai", "meals": ["lunch","dinner"],
        "difficulty": "easy", "prep": 15, "cook": 40, "servings": 3,
        "veg": False, "vegan": False,
        "ingredients": [("chicken", 500), ("rice", 400), ("ginger", 20), ("garlic", 15), ("cucumber", 100)],
        "equipment": ["GAS_STOVE"],
        "notes": "Thai-style Hainanese chicken rice. Ubiquitous street food."
    },
    {
        "name": "Thai Steamed Fish with Lime",
        "cuisine": "thai", "meals": ["dinner"],
        "difficulty": "medium", "prep": 15, "cook": 15, "servings": 3,
        "veg": False, "vegan": False,
        "ingredients": [("fish", 500), ("lemon", 50), ("garlic", 20), ("pepper", 50), ("onion", 40)],
        "equipment": ["GAS_STOVE"],
        "notes": "Whole fish steamed with chili, garlic, and lime sauce."
    },
    {
        "name": "Thai Fish Cakes (Tod Mun Pla)",
        "cuisine": "thai", "meals": ["snack","lunch"],
        "difficulty": "medium", "prep": 20, "cook": 15, "servings": 3,
        "veg": False, "vegan": False,
        "ingredients": [("fish", 400), ("egg", 50), ("wheat flour", 30), ("oil", 30), ("onion", 40)],
        "equipment": ["GAS_STOVE"],
        "notes": "Deep-fried fish cakes with red curry paste flavoring."
    },
    {
        "name": "Thai Crab Curry (Poo Phat Pong Karee)",
        "cuisine": "thai", "meals": ["dinner"],
        "difficulty": "medium", "prep": 15, "cook": 20, "servings": 3,
        "veg": False, "vegan": False,
        "ingredients": [("prawn", 400), ("egg", 150), ("onion", 100), ("pepper", 80), ("oil", 20), ("coconut", 100)],
        "equipment": ["GAS_STOVE"],
        "notes": "Stir-fried crab (substituted with prawn) in yellow curry with egg."
    },
    {
        "name": "Thai Chicken in Pandan",
        "cuisine": "thai", "meals": ["dinner","snack"],
        "difficulty": "hard", "prep": 30, "cook": 15, "servings": 3,
        "veg": False, "vegan": False,
        "ingredients": [("chicken", 500), ("garlic", 15), ("oil", 30), ("sugar", 10)],
        "equipment": ["GAS_STOVE"],
        "notes": "Marinated chicken wrapped in pandan leaves and deep-fried."
    },
    {
        "name": "Thai Sweet and Sour Fish",
        "cuisine": "thai", "meals": ["lunch","dinner"],
        "difficulty": "medium", "prep": 15, "cook": 20, "servings": 3,
        "veg": False, "vegan": False,
        "ingredients": [("fish", 500), ("pineapple", 150), ("tomato", 100), ("onion", 80), ("pepper", 80), ("oil", 25), ("sugar", 20)],
        "equipment": ["GAS_STOVE"],
        "notes": "Whole fried fish in sweet-sour sauce. Common banquet dish."
    },
    {
        "name": "Thai Clear Soup (Tom Jued)",
        "cuisine": "thai", "meals": ["lunch","dinner"],
        "difficulty": "easy", "prep": 10, "cook": 15, "servings": 3,
        "veg": False, "vegan": False,
        "ingredients": [("pork", 200), ("tofu", 150), ("mushroom", 80), ("onion", 40), ("cabbage", 100)],
        "equipment": ["GAS_STOVE"],
        "notes": "Mild clear soup. Served alongside spicy dishes in Thai meals."
    },
    {
        "name": "Thai Chicken Cashew Stir Fry",
        "cuisine": "thai", "meals": ["lunch","dinner"],
        "difficulty": "easy", "prep": 15, "cook": 15, "servings": 2,
        "veg": False, "vegan": False,
        "ingredients": [("chicken", 350), ("peanut", 80), ("pepper", 80), ("onion", 80), ("oil", 20), ("sugar", 10)],
        "equipment": ["GAS_STOVE"],
        "notes": "Stir-fried chicken with cashews (peanut substitute). Chinese-Thai fusion."
    },
    {
        "name": "Thai Coconut Rice",
        "cuisine": "thai", "meals": ["lunch","dinner"],
        "difficulty": "easy", "prep": 5, "cook": 20, "servings": 4,
        "veg": True, "vegan": True,
        "ingredients": [("rice", 400), ("coconut", 200), ("sugar", 10)],
        "equipment": ["GAS_STOVE"],
        "notes": "Jasmine rice cooked in coconut milk. Side for curries."
    },
    {
        "name": "Thai Chicken Wings",
        "cuisine": "thai", "meals": ["snack","dinner"],
        "difficulty": "easy", "prep": 20, "cook": 20, "servings": 3,
        "veg": False, "vegan": False,
        "ingredients": [("chicken", 600), ("garlic", 20), ("pepper", 30), ("sugar", 15), ("oil", 25)],
        "equipment": ["GAS_STOVE"],
        "notes": "Crispy wings with garlic-pepper marinade and sweet chili dipping sauce."
    },
    {
        "name": "Thai Glass Noodle Soup",
        "cuisine": "thai", "meals": ["lunch","dinner"],
        "difficulty": "easy", "prep": 10, "cook": 15, "servings": 2,
        "veg": False, "vegan": False,
        "ingredients": [("rice noodles", 150), ("pork", 200), ("mushroom", 80), ("onion", 50), ("garlic", 10)],
        "equipment": ["GAS_STOVE"],
        "notes": "Light noodle soup with glass noodles and pork meatballs."
    },
    {
        "name": "Thai Stir-Fried Morning Glory",
        "cuisine": "thai", "meals": ["lunch","dinner"],
        "difficulty": "easy", "prep": 5, "cook": 5, "servings": 3,
        "veg": True, "vegan": True,
        "ingredients": [("spinach", 400), ("garlic", 20), ("pepper", 30), ("oil", 15)],
        "equipment": ["GAS_STOVE"],
        "notes": "Pak boong fai daeng. Quick-fried water spinach. Ubiquitous side dish."
    },
    {
        "name": "Thai Pumpkin Curry",
        "cuisine": "thai", "meals": ["lunch","dinner"],
        "difficulty": "easy", "prep": 15, "cook": 25, "servings": 3,
        "veg": True, "vegan": True,
        "ingredients": [("pumpkin", 500), ("coconut", 250), ("onion", 80), ("oil", 15), ("garlic", 10)],
        "equipment": ["GAS_STOVE"],
        "notes": "Sweet pumpkin in Thai yellow curry. Vegan-friendly."
    },

    # ═════════════════════════════════════════════════════════
    # VIETNAMESE CUISINE — 30 recipes
    # ═════════════════════════════════════════════════════════
    {
        "name": "Pho Ga (Chicken Noodle Soup)",
        "cuisine": "vietnamese", "meals": ["breakfast","lunch"],
        "difficulty": "medium", "prep": 20, "cook": 90, "servings": 3,
        "veg": False, "vegan": False,
        "ingredients": [("chicken", 500), ("rice noodles", 250), ("onion", 100), ("ginger", 20), ("lemon", 30)],
        "equipment": ["GAS_STOVE"],
        "notes": "Chicken version of pho. Lighter than pho bo."
    },
    {
        "name": "Banh Mi Sandwich",
        "cuisine": "vietnamese", "meals": ["breakfast","lunch","snack"],
        "difficulty": "easy", "prep": 20, "cook": 15, "servings": 2,
        "veg": False, "vegan": False,
        "ingredients": [("wheat flour", 200), ("pork", 200), ("carrot", 100), ("cucumber", 80), ("onion", 40)],
        "equipment": ["OVEN"],
        "notes": "Vietnamese baguette sandwich. French colonial legacy, Vietnamese soul."
    },
    {
        "name": "Goi Cuon (Fresh Spring Rolls)",
        "cuisine": "vietnamese", "meals": ["lunch","snack"],
        "difficulty": "medium", "prep": 30, "cook": 10, "servings": 3,
        "veg": False, "vegan": False,
        "ingredients": [("rice noodles", 150), ("prawn", 200), ("lettuce", 100), ("cucumber", 100), ("carrot", 80), ("peanut", 30)],
        "equipment": ["GAS_STOVE"],
        "notes": "Fresh (not fried) rice paper rolls with shrimp and herbs."
    },
    {
        "name": "Cha Gio (Vietnamese Fried Spring Rolls)",
        "cuisine": "vietnamese", "meals": ["lunch","snack"],
        "difficulty": "medium", "prep": 30, "cook": 15, "servings": 3,
        "veg": False, "vegan": False,
        "ingredients": [("wheat flour", 150), ("pork", 200), ("carrot", 80), ("onion", 60), ("egg", 50), ("oil", 40)],
        "equipment": ["GAS_STOVE"],
        "notes": "Crispy fried spring rolls. 6 rolls per serving."
    },
    {
        "name": "Com Tam (Broken Rice with Grilled Pork)",
        "cuisine": "vietnamese", "meals": ["lunch","dinner"],
        "difficulty": "medium", "prep": 30, "cook": 20, "servings": 2,
        "veg": False, "vegan": False,
        "ingredients": [("rice", 300), ("pork", 300), ("egg", 100), ("cucumber", 100), ("oil", 15)],
        "equipment": ["GAS_STOVE"],
        "notes": "Saigon street food. Grilled pork chop over broken rice with fried egg."
    },
    {
        "name": "Bun Bo Hue",
        "cuisine": "vietnamese", "meals": ["breakfast","lunch"],
        "difficulty": "hard", "prep": 30, "cook": 120, "servings": 3,
        "veg": False, "vegan": False,
        "ingredients": [("beef", 400), ("rice noodles", 250), ("onion", 100), ("ginger", 20), ("oil", 15)],
        "equipment": ["GAS_STOVE"],
        "notes": "Hue-style spicy beef noodle soup. Thicker noodles than pho."
    },
    {
        "name": "Bun Cha",
        "cuisine": "vietnamese", "meals": ["lunch","dinner"],
        "difficulty": "medium", "prep": 30, "cook": 20, "servings": 2,
        "veg": False, "vegan": False,
        "ingredients": [("pork", 400), ("rice noodles", 200), ("lettuce", 100), ("cucumber", 100), ("carrot", 80), ("sugar", 15)],
        "equipment": ["GAS_STOVE"],
        "notes": "Hanoi specialty. Grilled pork with rice noodles and dipping sauce."
    },
    {
        "name": "Vietnamese Chicken Salad (Goi Ga)",
        "cuisine": "vietnamese", "meals": ["lunch","dinner"],
        "difficulty": "easy", "prep": 20, "cook": 20, "servings": 3,
        "veg": False, "vegan": False,
        "ingredients": [("chicken", 400), ("cabbage", 300), ("carrot", 100), ("peanut", 40), ("lemon", 30), ("onion", 60)],
        "equipment": ["GAS_STOVE"],
        "notes": "Shredded chicken and cabbage salad with Vietnamese herbs and peanuts."
    },
    {
        "name": "Vietnamese Caramel Pork (Thit Kho)",
        "cuisine": "vietnamese", "meals": ["lunch","dinner"],
        "difficulty": "medium", "prep": 15, "cook": 60, "servings": 4,
        "veg": False, "vegan": False,
        "ingredients": [("pork", 600), ("egg", 200), ("sugar", 30), ("garlic", 15), ("onion", 60)],
        "equipment": ["GAS_STOVE"],
        "notes": "Caramelized pork belly with boiled eggs. Vietnamese home cooking classic."
    },
    {
        "name": "Vietnamese Fish in Clay Pot (Ca Kho To)",
        "cuisine": "vietnamese", "meals": ["lunch","dinner"],
        "difficulty": "medium", "prep": 15, "cook": 30, "servings": 3,
        "veg": False, "vegan": False,
        "ingredients": [("fish", 500), ("sugar", 25), ("garlic", 15), ("onion", 60), ("oil", 15)],
        "equipment": ["GAS_STOVE"],
        "notes": "Claypot simmered fish in caramel sauce. Family favorite."
    },
    {
        "name": "Vietnamese Beef Stir Fry (Bo Luc Lac)",
        "cuisine": "vietnamese", "meals": ["lunch","dinner"],
        "difficulty": "easy", "prep": 15, "cook": 10, "servings": 3,
        "veg": False, "vegan": False,
        "ingredients": [("beef", 500), ("onion", 100), ("garlic", 15), ("lettuce", 100), ("tomato", 150), ("oil", 20)],
        "equipment": ["GAS_STOVE"],
        "notes": "Shaking beef. Seared beef cubes tossed with onions."
    },
    {
        "name": "Vietnamese Lemongrass Chicken",
        "cuisine": "vietnamese", "meals": ["lunch","dinner"],
        "difficulty": "easy", "prep": 15, "cook": 15, "servings": 3,
        "veg": False, "vegan": False,
        "ingredients": [("chicken", 500), ("onion", 80), ("garlic", 15), ("oil", 20), ("sugar", 15)],
        "equipment": ["GAS_STOVE"],
        "notes": "Stir-fried chicken with lemongrass and chili. Common home dinner."
    },
    {
        "name": "Banh Xeo (Vietnamese Crepe)",
        "cuisine": "vietnamese", "meals": ["lunch","dinner"],
        "difficulty": "medium", "prep": 20, "cook": 20, "servings": 2,
        "veg": False, "vegan": False,
        "ingredients": [("rice flour", 200), ("coconut", 100), ("pork", 150), ("prawn", 100), ("bean sprouts", 100), ("oil", 20)],
        "equipment": ["GAS_STOVE"],
        "notes": "Crispy rice flour crepe stuffed with pork, shrimp, and bean sprouts."
    },
    {
        "name": "Vietnamese Vermicelli Bowl (Bun)",
        "cuisine": "vietnamese", "meals": ["lunch","dinner"],
        "difficulty": "easy", "prep": 20, "cook": 15, "servings": 2,
        "veg": False, "vegan": False,
        "ingredients": [("rice noodles", 200), ("pork", 250), ("carrot", 80), ("cucumber", 80), ("lettuce", 80), ("peanut", 20)],
        "equipment": ["GAS_STOVE"],
        "notes": "Cold noodle bowl with grilled meat, fresh vegetables, and nuoc cham."
    },
    {
        "name": "Vietnamese Chicken Congee (Chao Ga)",
        "cuisine": "vietnamese", "meals": ["breakfast","lunch"],
        "difficulty": "easy", "prep": 10, "cook": 60, "servings": 3,
        "veg": False, "vegan": False,
        "ingredients": [("rice", 150), ("chicken", 300), ("ginger", 20), ("onion", 40)],
        "equipment": ["GAS_STOVE"],
        "notes": "Rice porridge with chicken. Comfort food for sick days."
    },
    {
        "name": "Vietnamese Sweet Corn Pudding (Che Bap)",
        "cuisine": "vietnamese", "meals": ["snack"],
        "difficulty": "easy", "prep": 10, "cook": 25, "servings": 4,
        "veg": True, "vegan": True,
        "ingredients": [("sweet corn", 300), ("coconut", 200), ("rice", 50), ("sugar", 40)],
        "equipment": ["GAS_STOVE"],
        "notes": "Sweet corn and coconut pudding. Popular street dessert."
    },
    {
        "name": "Vietnamese Pickled Vegetables (Do Chua)",
        "cuisine": "vietnamese", "meals": ["lunch","dinner"],
        "difficulty": "easy", "prep": 15, "cook": 0, "servings": 6,
        "veg": True, "vegan": True,
        "ingredients": [("carrot", 300), ("turnip", 300), ("sugar", 30)],
        "equipment": [],
        "notes": "Quick pickled carrot and daikon. Essential banh mi component."
    },
    {
        "name": "Vietnamese Tofu with Tomato Sauce",
        "cuisine": "vietnamese", "meals": ["lunch","dinner"],
        "difficulty": "easy", "prep": 10, "cook": 20, "servings": 3,
        "veg": True, "vegan": True,
        "ingredients": [("tofu", 400), ("tomato", 300), ("onion", 80), ("garlic", 10), ("oil", 20), ("sugar", 10)],
        "equipment": ["GAS_STOVE"],
        "notes": "Pan-fried tofu in tomato sauce. Vegetarian Buddhist temple dish."
    },
    {
        "name": "Vietnamese Stuffed Tomatoes",
        "cuisine": "vietnamese", "meals": ["lunch","dinner"],
        "difficulty": "medium", "prep": 20, "cook": 20, "servings": 3,
        "veg": False, "vegan": False,
        "ingredients": [("tomato", 400), ("pork", 250), ("onion", 60), ("egg", 50), ("oil", 15)],
        "equipment": ["GAS_STOVE"],
        "notes": "Tomatoes stuffed with seasoned pork in light tomato sauce."
    },
    {
        "name": "Vietnamese Water Spinach Stir Fry",
        "cuisine": "vietnamese", "meals": ["lunch","dinner"],
        "difficulty": "easy", "prep": 5, "cook": 5, "servings": 3,
        "veg": True, "vegan": True,
        "ingredients": [("spinach", 400), ("garlic", 20), ("oil", 15)],
        "equipment": ["GAS_STOVE"],
        "notes": "Rau muong xao toi. Quick garlic water spinach. Served with every meal."
    },
    {
        "name": "Vietnamese Beef Rice Noodle Salad (Bun Bo)",
        "cuisine": "vietnamese", "meals": ["lunch","dinner"],
        "difficulty": "medium", "prep": 20, "cook": 15, "servings": 2,
        "veg": False, "vegan": False,
        "ingredients": [("beef", 300), ("rice noodles", 200), ("cucumber", 100), ("carrot", 80), ("lettuce", 80), ("peanut", 20)],
        "equipment": ["GAS_STOVE"],
        "notes": "Cold rice noodles with stir-fried lemongrass beef."
    },
    {
        "name": "Vietnamese Clam Soup (Canh Ngheu)",
        "cuisine": "vietnamese", "meals": ["lunch","dinner"],
        "difficulty": "easy", "prep": 10, "cook": 15, "servings": 3,
        "veg": False, "vegan": False,
        "ingredients": [("prawn", 400), ("tomato", 200), ("onion", 60), ("pineapple", 100), ("oil", 10)],
        "equipment": ["GAS_STOVE"],
        "notes": "Sour soup with clams (substituted with prawn), tomato, and pineapple."
    },
    {
        "name": "Vietnamese Sweet and Sour Soup (Canh Chua)",
        "cuisine": "vietnamese", "meals": ["lunch","dinner"],
        "difficulty": "medium", "prep": 15, "cook": 20, "servings": 3,
        "veg": False, "vegan": False,
        "ingredients": [("fish", 400), ("tomato", 200), ("pineapple", 150), ("bean sprouts", 100), ("onion", 50)],
        "equipment": ["GAS_STOVE"],
        "notes": "Mekong delta specialty. Tamarind-sour fish soup with pineapple."
    },
    {
        "name": "Vietnamese Egg Rolls (Nem Ran)",
        "cuisine": "vietnamese", "meals": ["lunch","snack"],
        "difficulty": "medium", "prep": 30, "cook": 15, "servings": 3,
        "veg": False, "vegan": False,
        "ingredients": [("wheat flour", 150), ("pork", 250), ("egg", 50), ("carrot", 80), ("onion", 50), ("oil", 40)],
        "equipment": ["GAS_STOVE"],
        "notes": "Northern Vietnamese crispy spring rolls."
    },
    {
        "name": "Vietnamese Pickled Mustard Greens Soup",
        "cuisine": "vietnamese", "meals": ["lunch","dinner"],
        "difficulty": "easy", "prep": 10, "cook": 20, "servings": 3,
        "veg": False, "vegan": False,
        "ingredients": [("cabbage", 300), ("pork", 200), ("onion", 60), ("tomato", 100)],
        "equipment": ["GAS_STOVE"],
        "notes": "Tangy soup with pickled greens and pork."
    },
    {
        "name": "Vietnamese Rice Paper Salad (Banh Trang Tron)",
        "cuisine": "vietnamese", "meals": ["snack","lunch"],
        "difficulty": "easy", "prep": 20, "cook": 5, "servings": 2,
        "veg": False, "vegan": False,
        "ingredients": [("rice noodles", 100), ("prawn", 100), ("egg", 50), ("mango", 100), ("peanut", 30), ("lemon", 20)],
        "equipment": ["GAS_STOVE"],
        "notes": "Saigon street food. Chopped rice paper tossed with dried shrimp, egg, and mango."
    },
    {
        "name": "Vietnamese Stir-Fried Noodles (Mi Xao)",
        "cuisine": "vietnamese", "meals": ["lunch","dinner"],
        "difficulty": "easy", "prep": 15, "cook": 15, "servings": 2,
        "veg": False, "vegan": False,
        "ingredients": [("wheat flour", 250), ("chicken", 200), ("carrot", 80), ("cabbage", 100), ("onion", 50), ("oil", 20)],
        "equipment": ["GAS_STOVE"],
        "notes": "Stir-fried egg noodles with vegetables and chicken."
    },
    {
        "name": "Vietnamese Coffee Flan",
        "cuisine": "vietnamese", "meals": ["snack"],
        "difficulty": "medium", "prep": 20, "cook": 40, "servings": 4,
        "veg": True, "vegan": False,
        "ingredients": [("egg", 200), ("milk", 400), ("sugar", 60), ("coffee", 10)],
        "equipment": ["OVEN"],
        "notes": "Banh flan ca phe. French-influenced coffee caramel custard."
    },
    {
        "name": "Vietnamese Tamarind Prawns",
        "cuisine": "vietnamese", "meals": ["dinner"],
        "difficulty": "medium", "prep": 15, "cook": 15, "servings": 3,
        "veg": False, "vegan": False,
        "ingredients": [("prawn", 500), ("sugar", 25), ("garlic", 15), ("onion", 60), ("oil", 20)],
        "equipment": ["GAS_STOVE"],
        "notes": "Sweet-sour tamarind glazed shrimp. Popular seafood dish."
    },
    {
        "name": "Vietnamese Clay Pot Rice",
        "cuisine": "vietnamese", "meals": ["lunch","dinner"],
        "difficulty": "medium", "prep": 15, "cook": 30, "servings": 3,
        "veg": False, "vegan": False,
        "ingredients": [("rice", 300), ("chicken", 300), ("mushroom", 100), ("ginger", 15), ("onion", 50), ("oil", 15)],
        "equipment": ["GAS_STOVE"],
        "notes": "Rice cooked in clay pot with chicken and mushrooms. Crispy bottom layer."
    },

    # ═════════════════════════════════════════════════════════
    # INDONESIAN & MALAYSIAN CUISINE — 40 recipes
    # ═════════════════════════════════════════════════════════
    {
        "name": "Nasi Lemak",
        "cuisine": "malaysian", "meals": ["breakfast","lunch"],
        "difficulty": "medium", "prep": 15, "cook": 30, "servings": 2,
        "veg": False, "vegan": False,
        "ingredients": [("rice", 300), ("coconut", 150), ("peanut", 40), ("egg", 100), ("cucumber", 100)],
        "equipment": ["GAS_STOVE"],
        "notes": "Malaysia's national dish. Coconut rice with anchovies, peanuts, egg, and sambal."
    },
    {
        "name": "Mie Goreng (Indonesian Fried Noodles)",
        "cuisine": "indonesian", "meals": ["lunch","dinner","breakfast"],
        "difficulty": "easy", "prep": 15, "cook": 15, "servings": 2,
        "veg": False, "vegan": False,
        "ingredients": [("wheat flour", 250), ("chicken", 200), ("egg", 100), ("cabbage", 100), ("onion", 60), ("oil", 20)],
        "equipment": ["GAS_STOVE"],
        "notes": "Indonesian fried egg noodles with sweet kecap manis."
    },
    {
        "name": "Sate Ayam (Chicken Satay)",
        "cuisine": "indonesian", "meals": ["lunch","dinner","snack"],
        "difficulty": "medium", "prep": 30, "cook": 15, "servings": 3,
        "veg": False, "vegan": False,
        "ingredients": [("chicken", 500), ("peanut", 80), ("coconut", 100), ("garlic", 15), ("oil", 15)],
        "equipment": ["GAS_STOVE"],
        "notes": "Grilled chicken skewers with peanut sauce. Street food everywhere."
    },
    {
        "name": "Sate Kambing (Lamb Satay)",
        "cuisine": "indonesian", "meals": ["dinner"],
        "difficulty": "medium", "prep": 30, "cook": 15, "servings": 3,
        "veg": False, "vegan": False,
        "ingredients": [("lamb", 500), ("onion", 100), ("garlic", 15), ("peanut", 60), ("sugar", 15)],
        "equipment": ["GAS_STOVE"],
        "notes": "Lamb skewers. More common in Java than chicken satay."
    },
    {
        "name": "Soto Ayam (Indonesian Chicken Soup)",
        "cuisine": "indonesian", "meals": ["breakfast","lunch"],
        "difficulty": "medium", "prep": 20, "cook": 60, "servings": 3,
        "veg": False, "vegan": False,
        "ingredients": [("chicken", 500), ("rice noodles", 150), ("egg", 100), ("cabbage", 100), ("onion", 60), ("ginger", 15)],
        "equipment": ["GAS_STOVE"],
        "notes": "Yellow turmeric chicken soup. Soul food of Indonesia."
    },
    {
        "name": "Gado-Gado Surabaya",
        "cuisine": "indonesian", "meals": ["lunch","dinner"],
        "difficulty": "easy", "prep": 25, "cook": 20, "servings": 3,
        "veg": True, "vegan": False,
        "ingredients": [("potato", 200), ("cabbage", 150), ("carrot", 100), ("bean sprouts", 100), ("peanut", 80), ("egg", 100), ("tofu", 150)],
        "equipment": ["GAS_STOVE"],
        "notes": "Traditional boiled vegetable salad with peanut sauce."
    },
    {
        "name": "Beef Rendang Padang",
        "cuisine": "indonesian", "meals": ["lunch","dinner"],
        "difficulty": "hard", "prep": 30, "cook": 180, "servings": 5,
        "veg": False, "vegan": False,
        "ingredients": [("beef", 800), ("coconut", 400), ("onion", 150), ("garlic", 30), ("ginger", 25), ("oil", 30)],
        "equipment": ["GAS_STOVE"],
        "notes": "West Sumatran slow-cooked dry curry. Voted world's most delicious food."
    },
    {
        "name": "Nasi Uduk",
        "cuisine": "indonesian", "meals": ["breakfast","lunch"],
        "difficulty": "easy", "prep": 10, "cook": 25, "servings": 3,
        "veg": True, "vegan": True,
        "ingredients": [("rice", 400), ("coconut", 200), ("peanut", 30)],
        "equipment": ["GAS_STOVE"],
        "notes": "Jakarta coconut rice. Served with various side dishes."
    },
    {
        "name": "Ayam Goreng (Indonesian Fried Chicken)",
        "cuisine": "indonesian", "meals": ["lunch","dinner"],
        "difficulty": "medium", "prep": 30, "cook": 20, "servings": 3,
        "veg": False, "vegan": False,
        "ingredients": [("chicken", 600), ("garlic", 20), ("ginger", 15), ("oil", 40), ("wheat flour", 30)],
        "equipment": ["GAS_STOVE"],
        "notes": "Spice-braised then fried chicken. Crispy outside, juicy inside."
    },
    {
        "name": "Beef Soto (Soto Daging)",
        "cuisine": "indonesian", "meals": ["lunch","dinner"],
        "difficulty": "medium", "prep": 20, "cook": 90, "servings": 3,
        "veg": False, "vegan": False,
        "ingredients": [("beef", 400), ("rice noodles", 150), ("potato", 200), ("onion", 80), ("carrot", 80), ("ginger", 15)],
        "equipment": ["GAS_STOVE"],
        "notes": "Beef version of soto soup. Warming, spicy."
    },
    {
        "name": "Tahu Goreng (Fried Tofu)",
        "cuisine": "indonesian", "meals": ["lunch","dinner","snack"],
        "difficulty": "easy", "prep": 10, "cook": 15, "servings": 3,
        "veg": True, "vegan": True,
        "ingredients": [("tofu", 500), ("oil", 30), ("peanut", 50), ("garlic", 10)],
        "equipment": ["GAS_STOVE"],
        "notes": "Crispy fried tofu with peanut sauce. Common street snack."
    },
    {
        "name": "Tempeh Bacem (Sweet Braised Tempeh)",
        "cuisine": "indonesian", "meals": ["lunch","dinner"],
        "difficulty": "easy", "prep": 10, "cook": 30, "servings": 3,
        "veg": True, "vegan": True,
        "ingredients": [("tofu", 400), ("sugar", 25), ("garlic", 15), ("ginger", 10), ("oil", 15)],
        "equipment": ["GAS_STOVE"],
        "notes": "Javanese braised tempeh. Sweet-salty, then fried. Tofu as substitute."
    },
    {
        "name": "Sayur Lodeh (Indonesian Vegetable Coconut Soup)",
        "cuisine": "indonesian", "meals": ["lunch","dinner"],
        "difficulty": "easy", "prep": 15, "cook": 20, "servings": 4,
        "veg": True, "vegan": True,
        "ingredients": [("coconut", 300), ("eggplant", 200), ("cabbage", 200), ("carrot", 100), ("tofu", 200), ("onion", 60)],
        "equipment": ["GAS_STOVE"],
        "notes": "Mixed vegetables in coconut milk. Javanese home cooking."
    },
    {
        "name": "Indonesian Egg Curry (Telur Balado)",
        "cuisine": "indonesian", "meals": ["lunch","dinner"],
        "difficulty": "easy", "prep": 10, "cook": 20, "servings": 3,
        "veg": True, "vegan": False,
        "ingredients": [("egg", 300), ("tomato", 200), ("pepper", 100), ("onion", 80), ("oil", 20)],
        "equipment": ["GAS_STOVE"],
        "notes": "Hard-boiled eggs in Padang-style spicy red sauce."
    },
    {
        "name": "Malaysian Roti Canai",
        "cuisine": "malaysian", "meals": ["breakfast","lunch"],
        "difficulty": "hard", "prep": 60, "cook": 15, "servings": 3,
        "veg": True, "vegan": True,
        "ingredients": [("wheat flour", 300), ("oil", 30), ("sugar", 10)],
        "equipment": ["GAS_STOVE"],
        "notes": "Flaky layered flatbread. Served with dhal or curry."
    },
    {
        "name": "Malaysian Chicken Rice (Hainanese)",
        "cuisine": "malaysian", "meals": ["lunch","dinner"],
        "difficulty": "medium", "prep": 20, "cook": 40, "servings": 3,
        "veg": False, "vegan": False,
        "ingredients": [("chicken", 500), ("rice", 400), ("ginger", 20), ("garlic", 15), ("cucumber", 100)],
        "equipment": ["GAS_STOVE"],
        "notes": "Poached chicken with ginger-scented rice. National dish of Singapore."
    },
    {
        "name": "Char Kway Teow",
        "cuisine": "malaysian", "meals": ["lunch","dinner"],
        "difficulty": "medium", "prep": 15, "cook": 10, "servings": 2,
        "veg": False, "vegan": False,
        "ingredients": [("rice noodles", 300), ("prawn", 150), ("egg", 100), ("bean sprouts", 100), ("oil", 25)],
        "equipment": ["GAS_STOVE"],
        "notes": "Penang specialty. Stir-fried flat rice noodles with shrimp and Chinese chives."
    },
    {
        "name": "Hokkien Mee (Prawn Noodles)",
        "cuisine": "malaysian", "meals": ["lunch","dinner"],
        "difficulty": "medium", "prep": 15, "cook": 20, "servings": 2,
        "veg": False, "vegan": False,
        "ingredients": [("wheat flour", 250), ("prawn", 200), ("pork", 100), ("bean sprouts", 100), ("egg", 50), ("oil", 20)],
        "equipment": ["GAS_STOVE"],
        "notes": "Hokkien wheat noodles in prawn-based broth. Penang favorite."
    },
    {
        "name": "Rojak (Fruit and Vegetable Salad)",
        "cuisine": "malaysian", "meals": ["snack"],
        "difficulty": "easy", "prep": 20, "cook": 0, "servings": 3,
        "veg": True, "vegan": True,
        "ingredients": [("pineapple", 200), ("cucumber", 150), ("mango", 150), ("peanut", 50), ("sugar", 20)],
        "equipment": [],
        "notes": "Sweet-spicy-sour fruit salad with shrimp paste dressing."
    },
    {
        "name": "Malaysian Curry Laksa",
        "cuisine": "malaysian", "meals": ["lunch","dinner"],
        "difficulty": "medium", "prep": 20, "cook": 30, "servings": 2,
        "veg": False, "vegan": False,
        "ingredients": [("rice noodles", 200), ("chicken", 200), ("prawn", 100), ("coconut", 250), ("tofu", 100), ("bean sprouts", 80)],
        "equipment": ["GAS_STOVE"],
        "notes": "Curry-based laksa (as opposed to asam laksa)."
    },
    {
        "name": "Asam Laksa (Sour Fish Noodle Soup)",
        "cuisine": "malaysian", "meals": ["lunch","dinner"],
        "difficulty": "medium", "prep": 20, "cook": 40, "servings": 3,
        "veg": False, "vegan": False,
        "ingredients": [("fish", 400), ("rice noodles", 250), ("onion", 80), ("cucumber", 100), ("pineapple", 100)],
        "equipment": ["GAS_STOVE"],
        "notes": "Penang tangy fish-based laksa. Tamarind-sour broth."
    },
    {
        "name": "Beef Rendang Malaysia",
        "cuisine": "malaysian", "meals": ["lunch","dinner"],
        "difficulty": "hard", "prep": 30, "cook": 150, "servings": 4,
        "veg": False, "vegan": False,
        "ingredients": [("beef", 700), ("coconut", 350), ("onion", 150), ("garlic", 25), ("ginger", 20), ("oil", 30)],
        "equipment": ["GAS_STOVE"],
        "notes": "Malaysian-style rendang. Slightly wetter than Indonesian version."
    },
    {
        "name": "Sambal Udang (Chili Prawns)",
        "cuisine": "malaysian", "meals": ["lunch","dinner"],
        "difficulty": "easy", "prep": 15, "cook": 15, "servings": 3,
        "veg": False, "vegan": False,
        "ingredients": [("prawn", 500), ("onion", 100), ("pepper", 80), ("garlic", 15), ("oil", 25), ("sugar", 10)],
        "equipment": ["GAS_STOVE"],
        "notes": "Spicy prawn stir-fry with sambal chili paste."
    },
    {
        "name": "Malaysian Fish Head Curry",
        "cuisine": "malaysian", "meals": ["dinner"],
        "difficulty": "medium", "prep": 20, "cook": 40, "servings": 4,
        "veg": False, "vegan": False,
        "ingredients": [("fish", 700), ("coconut", 250), ("eggplant", 200), ("tomato", 150), ("onion", 100), ("oil", 25)],
        "equipment": ["GAS_STOVE"],
        "notes": "Singaporean-Malaysian specialty. Fish head in tamarind curry."
    },
    {
        "name": "Kangkung Belacan (Water Spinach with Shrimp Paste)",
        "cuisine": "malaysian", "meals": ["lunch","dinner"],
        "difficulty": "easy", "prep": 10, "cook": 10, "servings": 3,
        "veg": False, "vegan": False,
        "ingredients": [("spinach", 400), ("garlic", 15), ("pepper", 40), ("oil", 20), ("prawn", 50)],
        "equipment": ["GAS_STOVE"],
        "notes": "Water spinach stir-fried with shrimp paste. Side dish."
    },
    {
        "name": "Indonesian Beef Soto (Soto Betawi)",
        "cuisine": "indonesian", "meals": ["lunch","dinner"],
        "difficulty": "medium", "prep": 20, "cook": 90, "servings": 4,
        "veg": False, "vegan": False,
        "ingredients": [("beef", 500), ("coconut", 200), ("potato", 250), ("tomato", 150), ("onion", 80)],
        "equipment": ["GAS_STOVE"],
        "notes": "Jakarta-style beef soto with coconut milk."
    },
    {
        "name": "Indonesian Fried Rice Java Style",
        "cuisine": "indonesian", "meals": ["breakfast","lunch","dinner"],
        "difficulty": "easy", "prep": 10, "cook": 15, "servings": 2,
        "veg": False, "vegan": False,
        "ingredients": [("rice", 300), ("chicken", 150), ("egg", 100), ("prawn", 80), ("onion", 60), ("garlic", 15), ("oil", 20)],
        "equipment": ["GAS_STOVE"],
        "notes": "Classic nasi goreng Jawa with sweet soy sauce."
    },
    {
        "name": "Martabak Telur (Stuffed Pancake)",
        "cuisine": "indonesian", "meals": ["dinner","snack"],
        "difficulty": "hard", "prep": 30, "cook": 20, "servings": 3,
        "veg": False, "vegan": False,
        "ingredients": [("wheat flour", 200), ("egg", 200), ("beef", 200), ("onion", 80), ("oil", 40)],
        "equipment": ["GAS_STOVE"],
        "notes": "Stuffed savory pancake with minced meat and eggs."
    },
    {
        "name": "Indonesian Coconut Vegetable Curry (Sayur Asem)",
        "cuisine": "indonesian", "meals": ["lunch","dinner"],
        "difficulty": "easy", "prep": 15, "cook": 25, "servings": 4,
        "veg": True, "vegan": True,
        "ingredients": [("cabbage", 200), ("carrot", 100), ("tomato", 150), ("eggplant", 150), ("peanut", 30), ("onion", 60)],
        "equipment": ["GAS_STOVE"],
        "notes": "Tamarind-based vegetable soup. Sour and fresh, no coconut."
    },
    {
        "name": "Perkedel Kentang (Potato Fritters)",
        "cuisine": "indonesian", "meals": ["lunch","dinner","snack"],
        "difficulty": "medium", "prep": 20, "cook": 15, "servings": 3,
        "veg": False, "vegan": False,
        "ingredients": [("potato", 500), ("beef", 150), ("egg", 100), ("onion", 60), ("oil", 30)],
        "equipment": ["GAS_STOVE"],
        "notes": "Fried mashed potato patties. Side for nasi kuning or soto."
    },
    {
        "name": "Indonesian Chicken Liver Stew",
        "cuisine": "indonesian", "meals": ["lunch","dinner"],
        "difficulty": "medium", "prep": 15, "cook": 25, "servings": 3,
        "veg": False, "vegan": False,
        "ingredients": [("chicken", 400), ("potato", 200), ("onion", 100), ("tomato", 150), ("oil", 20)],
        "equipment": ["GAS_STOVE"],
        "notes": "Ati ayam. Common home cooking protein dish."
    },
    {
        "name": "Indonesian Sambal Goreng Tempeh",
        "cuisine": "indonesian", "meals": ["lunch","dinner"],
        "difficulty": "easy", "prep": 15, "cook": 15, "servings": 3,
        "veg": True, "vegan": True,
        "ingredients": [("tofu", 400), ("onion", 80), ("pepper", 60), ("garlic", 15), ("oil", 20), ("sugar", 10)],
        "equipment": ["GAS_STOVE"],
        "notes": "Stir-fried tempeh (tofu sub) in sweet-spicy chili sauce."
    },
    {
        "name": "Malaysian Chicken Satay",
        "cuisine": "malaysian", "meals": ["dinner","snack"],
        "difficulty": "medium", "prep": 30, "cook": 15, "servings": 3,
        "veg": False, "vegan": False,
        "ingredients": [("chicken", 500), ("peanut", 80), ("coconut", 100), ("garlic", 15), ("oil", 15), ("sugar", 15)],
        "equipment": ["GAS_STOVE"],
        "notes": "Grilled chicken skewers. Slightly different spice blend from Indonesian."
    },
    {
        "name": "Mee Rebus",
        "cuisine": "malaysian", "meals": ["lunch","dinner"],
        "difficulty": "medium", "prep": 20, "cook": 30, "servings": 2,
        "veg": False, "vegan": False,
        "ingredients": [("wheat flour", 250), ("potato", 200), ("egg", 100), ("bean sprouts", 100), ("oil", 15), ("peanut", 20)],
        "equipment": ["GAS_STOVE"],
        "notes": "Yellow noodles in thick potato-based gravy."
    },
    {
        "name": "Ayam Masak Merah (Red Cooked Chicken)",
        "cuisine": "malaysian", "meals": ["lunch","dinner"],
        "difficulty": "medium", "prep": 15, "cook": 30, "servings": 4,
        "veg": False, "vegan": False,
        "ingredients": [("chicken", 600), ("tomato", 200), ("onion", 100), ("pepper", 80), ("oil", 25), ("sugar", 15)],
        "equipment": ["GAS_STOVE"],
        "notes": "Malay chicken in sweet tomato-chili sauce. Wedding food."
    },
    {
        "name": "Sambal Kacang (Indonesian Peanut Sauce Salad)",
        "cuisine": "indonesian", "meals": ["lunch","dinner"],
        "difficulty": "easy", "prep": 15, "cook": 10, "servings": 3,
        "veg": True, "vegan": True,
        "ingredients": [("cabbage", 250), ("bean sprouts", 150), ("peanut", 100), ("garlic", 10), ("sugar", 15)],
        "equipment": ["GAS_STOVE"],
        "notes": "Blanched vegetables with spicy peanut sauce. Similar to gado-gado."
    },
    {
        "name": "Lontong (Rice Cakes with Vegetables)",
        "cuisine": "indonesian", "meals": ["breakfast","lunch"],
        "difficulty": "medium", "prep": 30, "cook": 60, "servings": 3,
        "veg": True, "vegan": False,
        "ingredients": [("rice", 300), ("tofu", 150), ("cabbage", 150), ("carrot", 80), ("coconut", 150), ("egg", 100)],
        "equipment": ["GAS_STOVE"],
        "notes": "Compressed rice cakes in coconut vegetable curry. Festival food."
    },
    {
        "name": "Bubur Ayam (Indonesian Chicken Congee)",
        "cuisine": "indonesian", "meals": ["breakfast"],
        "difficulty": "easy", "prep": 10, "cook": 50, "servings": 3,
        "veg": False, "vegan": False,
        "ingredients": [("rice", 150), ("chicken", 300), ("peanut", 30), ("egg", 100), ("onion", 40)],
        "equipment": ["GAS_STOVE"],
        "notes": "Rice porridge with shredded chicken and peanuts. Breakfast street food."
    },
    {
        "name": "Nasi Campur",
        "cuisine": "indonesian", "meals": ["lunch","dinner"],
        "difficulty": "medium", "prep": 30, "cook": 40, "servings": 2,
        "veg": False, "vegan": False,
        "ingredients": [("rice", 300), ("chicken", 200), ("egg", 100), ("cabbage", 100), ("peanut", 30), ("tofu", 100)],
        "equipment": ["GAS_STOVE"],
        "notes": "Mixed rice plate with multiple small side dishes. Bali specialty."
    },
    {
        "name": "Malaysian Ayam Kurma",
        "cuisine": "malaysian", "meals": ["lunch","dinner"],
        "difficulty": "medium", "prep": 20, "cook": 40, "servings": 4,
        "veg": False, "vegan": False,
        "ingredients": [("chicken", 600), ("coconut", 250), ("potato", 300), ("onion", 100), ("oil", 20)],
        "equipment": ["GAS_STOVE"],
        "notes": "Mild spiced chicken curry with cashews. Indian-Malay fusion."
    },

    # ═════════════════════════════════════════════════════════
    # FILIPINO CUISINE — 30 recipes
    # ═════════════════════════════════════════════════════════
    {
        "name": "Sinigang na Baboy (Pork Sour Soup)",
        "cuisine": "filipino", "meals": ["lunch","dinner"],
        "difficulty": "easy", "prep": 15, "cook": 40, "servings": 4,
        "veg": False, "vegan": False,
        "ingredients": [("pork", 500), ("tomato", 200), ("eggplant", 150), ("onion", 80), ("cabbage", 150), ("spinach", 100)],
        "equipment": ["GAS_STOVE"],
        "notes": "Tamarind-based sour pork soup. Quintessential Filipino comfort food."
    },
    {
        "name": "Sinigang na Hipon (Shrimp Sour Soup)",
        "cuisine": "filipino", "meals": ["lunch","dinner"],
        "difficulty": "easy", "prep": 15, "cook": 25, "servings": 3,
        "veg": False, "vegan": False,
        "ingredients": [("prawn", 400), ("tomato", 200), ("eggplant", 150), ("spinach", 100), ("onion", 60)],
        "equipment": ["GAS_STOVE"],
        "notes": "Shrimp version of sinigang. Lighter than pork version."
    },
    {
        "name": "Kare Kare (Oxtail Peanut Stew)",
        "cuisine": "filipino", "meals": ["lunch","dinner"],
        "difficulty": "hard", "prep": 30, "cook": 120, "servings": 5,
        "veg": False, "vegan": False,
        "ingredients": [("beef", 800), ("peanut", 150), ("eggplant", 200), ("cabbage", 200), ("onion", 80), ("oil", 20)],
        "equipment": ["GAS_STOVE"],
        "notes": "Peanut-based oxtail stew with vegetables. Served with bagoong."
    },
    {
        "name": "Pancit Bihon (Rice Noodles)",
        "cuisine": "filipino", "meals": ["lunch","dinner"],
        "difficulty": "easy", "prep": 15, "cook": 15, "servings": 3,
        "veg": False, "vegan": False,
        "ingredients": [("rice noodles", 300), ("chicken", 200), ("cabbage", 150), ("carrot", 100), ("onion", 60), ("oil", 20)],
        "equipment": ["GAS_STOVE"],
        "notes": "Rice noodles with vegetables and meat. Birthday long-life dish."
    },
    {
        "name": "Pancit Canton",
        "cuisine": "filipino", "meals": ["lunch","dinner"],
        "difficulty": "easy", "prep": 15, "cook": 15, "servings": 3,
        "veg": False, "vegan": False,
        "ingredients": [("wheat flour", 300), ("chicken", 200), ("prawn", 100), ("cabbage", 150), ("carrot", 100), ("oil", 20)],
        "equipment": ["GAS_STOVE"],
        "notes": "Stir-fried egg noodles. Standard party dish."
    },
    {
        "name": "Lumpia Shanghai (Spring Rolls)",
        "cuisine": "filipino", "meals": ["lunch","snack"],
        "difficulty": "medium", "prep": 30, "cook": 15, "servings": 4,
        "veg": False, "vegan": False,
        "ingredients": [("wheat flour", 150), ("pork", 350), ("carrot", 80), ("onion", 60), ("oil", 40)],
        "equipment": ["GAS_STOVE"],
        "notes": "Thin crispy spring rolls with pork filling. Party staple."
    },
    {
        "name": "Filipino BBQ Pork Skewers",
        "cuisine": "filipino", "meals": ["dinner","snack"],
        "difficulty": "easy", "prep": 30, "cook": 15, "servings": 3,
        "veg": False, "vegan": False,
        "ingredients": [("pork", 500), ("onion", 80), ("garlic", 15), ("sugar", 20), ("oil", 15)],
        "equipment": ["GAS_STOVE"],
        "notes": "Sweet grilled pork skewers. Street food staple."
    },
    {
        "name": "Bistek Tagalog (Filipino Beef Steak)",
        "cuisine": "filipino", "meals": ["lunch","dinner"],
        "difficulty": "easy", "prep": 15, "cook": 15, "servings": 3,
        "veg": False, "vegan": False,
        "ingredients": [("beef", 500), ("onion", 200), ("garlic", 15), ("lemon", 40), ("oil", 15)],
        "equipment": ["GAS_STOVE"],
        "notes": "Thin-sliced beef with soy, calamansi, and onion rings."
    },
    {
        "name": "Chicken Tinola",
        "cuisine": "filipino", "meals": ["lunch","dinner"],
        "difficulty": "easy", "prep": 15, "cook": 40, "servings": 4,
        "veg": False, "vegan": False,
        "ingredients": [("chicken", 600), ("potato", 300), ("spinach", 150), ("ginger", 20), ("onion", 80), ("garlic", 10)],
        "equipment": ["GAS_STOVE"],
        "notes": "Clear ginger chicken soup. Traditional home cooking."
    },
    {
        "name": "Filipino Arroz Caldo",
        "cuisine": "filipino", "meals": ["breakfast","lunch"],
        "difficulty": "easy", "prep": 10, "cook": 50, "servings": 3,
        "veg": False, "vegan": False,
        "ingredients": [("rice", 200), ("chicken", 300), ("ginger", 25), ("garlic", 15), ("egg", 100), ("onion", 50)],
        "equipment": ["GAS_STOVE"],
        "notes": "Filipino chicken rice porridge. Comfort food for sick days."
    },
    {
        "name": "Chicken Afritada",
        "cuisine": "filipino", "meals": ["lunch","dinner"],
        "difficulty": "easy", "prep": 15, "cook": 40, "servings": 4,
        "veg": False, "vegan": False,
        "ingredients": [("chicken", 600), ("potato", 300), ("carrot", 200), ("tomato", 200), ("pepper", 150), ("onion", 80), ("oil", 20)],
        "equipment": ["GAS_STOVE"],
        "notes": "Spanish-influenced tomato chicken stew with vegetables."
    },
    {
        "name": "Menudo",
        "cuisine": "filipino", "meals": ["lunch","dinner"],
        "difficulty": "medium", "prep": 20, "cook": 45, "servings": 4,
        "veg": False, "vegan": False,
        "ingredients": [("pork", 500), ("potato", 300), ("carrot", 200), ("pepper", 100), ("tomato", 200), ("onion", 80), ("oil", 20)],
        "equipment": ["GAS_STOVE"],
        "notes": "Pork stew in tomato sauce with potatoes, carrots, and raisins."
    },
    {
        "name": "Caldereta",
        "cuisine": "filipino", "meals": ["dinner"],
        "difficulty": "medium", "prep": 20, "cook": 90, "servings": 5,
        "veg": False, "vegan": False,
        "ingredients": [("beef", 800), ("potato", 400), ("carrot", 200), ("pepper", 150), ("tomato", 200), ("onion", 100), ("oil", 25)],
        "equipment": ["GAS_STOVE"],
        "notes": "Spanish-influenced spicy beef stew. Fiesta dish."
    },
    {
        "name": "Chicken Inasal",
        "cuisine": "filipino", "meals": ["lunch","dinner"],
        "difficulty": "easy", "prep": 60, "cook": 20, "servings": 3,
        "veg": False, "vegan": False,
        "ingredients": [("chicken", 600), ("lemon", 40), ("garlic", 20), ("ginger", 15), ("oil", 20)],
        "equipment": ["GAS_STOVE"],
        "notes": "Bacolod grilled chicken. Marinated in vinegar, calamansi, and annatto."
    },
    {
        "name": "Filipino Pork Sisig",
        "cuisine": "filipino", "meals": ["lunch","dinner","snack"],
        "difficulty": "medium", "prep": 30, "cook": 30, "servings": 4,
        "veg": False, "vegan": False,
        "ingredients": [("pork", 600), ("onion", 150), ("pepper", 80), ("lemon", 40), ("egg", 100), ("oil", 25)],
        "equipment": ["GAS_STOVE"],
        "notes": "Sizzling chopped pork with liver, onion, chili, and lime."
    },
    {
        "name": "Filipino Beef Tapa",
        "cuisine": "filipino", "meals": ["breakfast"],
        "difficulty": "easy", "prep": 30, "cook": 15, "servings": 2,
        "veg": False, "vegan": False,
        "ingredients": [("beef", 300), ("rice", 300), ("egg", 100), ("garlic", 10), ("oil", 15)],
        "equipment": ["GAS_STOVE"],
        "notes": "Cured beef with garlic rice and egg. Traditional breakfast (tapsilog)."
    },
    {
        "name": "Longganisa with Rice",
        "cuisine": "filipino", "meals": ["breakfast"],
        "difficulty": "easy", "prep": 5, "cook": 15, "servings": 2,
        "veg": False, "vegan": False,
        "ingredients": [("pork", 300), ("rice", 300), ("egg", 100), ("oil", 10)],
        "equipment": ["GAS_STOVE"],
        "notes": "Filipino pork sausage with garlic rice and egg. Longsilog breakfast."
    },
    {
        "name": "Filipino Fish Escabeche",
        "cuisine": "filipino", "meals": ["lunch","dinner"],
        "difficulty": "medium", "prep": 15, "cook": 20, "servings": 3,
        "veg": False, "vegan": False,
        "ingredients": [("fish", 500), ("pepper", 150), ("onion", 100), ("carrot", 100), ("sugar", 25), ("oil", 30)],
        "equipment": ["GAS_STOVE"],
        "notes": "Sweet and sour fried whole fish. Spanish colonial recipe."
    },
    {
        "name": "Filipino Pork Humba",
        "cuisine": "filipino", "meals": ["lunch","dinner"],
        "difficulty": "medium", "prep": 15, "cook": 90, "servings": 4,
        "veg": False, "vegan": False,
        "ingredients": [("pork", 700), ("sugar", 30), ("garlic", 15), ("onion", 80), ("oil", 15)],
        "equipment": ["GAS_STOVE"],
        "notes": "Sweet braised pork belly. Visayan version of red braised pork."
    },
    {
        "name": "Filipino Chop Suey",
        "cuisine": "filipino", "meals": ["lunch","dinner"],
        "difficulty": "easy", "prep": 15, "cook": 15, "servings": 3,
        "veg": False, "vegan": False,
        "ingredients": [("chicken", 300), ("cabbage", 200), ("carrot", 150), ("pepper", 100), ("mushroom", 80), ("bean sprouts", 100), ("oil", 20)],
        "equipment": ["GAS_STOVE"],
        "notes": "Mixed vegetable stir fry. Birthday and potluck staple."
    },
    {
        "name": "Ginisang Ampalaya (Bitter Melon Stir Fry)",
        "cuisine": "filipino", "meals": ["lunch","dinner"],
        "difficulty": "easy", "prep": 15, "cook": 10, "servings": 3,
        "veg": False, "vegan": False,
        "ingredients": [("eggplant", 300), ("egg", 150), ("tomato", 150), ("onion", 80), ("garlic", 10), ("oil", 15)],
        "equipment": ["GAS_STOVE"],
        "notes": "Stir-fried bitter melon with eggs. Diabetic-friendly dish."
    },
    {
        "name": "Ginataang Gulay (Vegetables in Coconut Milk)",
        "cuisine": "filipino", "meals": ["lunch","dinner"],
        "difficulty": "easy", "prep": 15, "cook": 20, "servings": 4,
        "veg": True, "vegan": True,
        "ingredients": [("coconut", 250), ("cabbage", 200), ("eggplant", 150), ("pumpkin", 200), ("onion", 80), ("garlic", 10)],
        "equipment": ["GAS_STOVE"],
        "notes": "Mixed vegetables simmered in coconut milk. Vegan."
    },
    {
        "name": "Filipino Chicken Adobo with Rice",
        "cuisine": "filipino", "meals": ["lunch","dinner"],
        "difficulty": "easy", "prep": 10, "cook": 45, "servings": 3,
        "veg": False, "vegan": False,
        "ingredients": [("chicken", 600), ("rice", 400), ("garlic", 20), ("onion", 60), ("oil", 15)],
        "equipment": ["GAS_STOVE"],
        "notes": "Classic adobo served with rice. Complete meal version."
    },
    {
        "name": "Pork Adobo",
        "cuisine": "filipino", "meals": ["lunch","dinner"],
        "difficulty": "easy", "prep": 10, "cook": 50, "servings": 4,
        "veg": False, "vegan": False,
        "ingredients": [("pork", 700), ("garlic", 20), ("onion", 80), ("oil", 20)],
        "equipment": ["GAS_STOVE"],
        "notes": "Pork version of adobo. Slightly sweeter and fattier."
    },
    {
        "name": "Filipino Monggo (Mung Bean Soup)",
        "cuisine": "filipino", "meals": ["lunch","dinner"],
        "difficulty": "easy", "prep": 10, "cook": 60, "servings": 4,
        "veg": False, "vegan": False,
        "ingredients": [("lentil", 300), ("pork", 150), ("spinach", 150), ("tomato", 150), ("garlic", 10), ("onion", 60)],
        "equipment": ["GAS_STOVE"],
        "notes": "Mung bean stew with pork. Friday fasting dish."
    },
    {
        "name": "Filipino Pancit Malabon",
        "cuisine": "filipino", "meals": ["lunch","dinner"],
        "difficulty": "medium", "prep": 20, "cook": 20, "servings": 4,
        "veg": False, "vegan": False,
        "ingredients": [("rice noodles", 350), ("prawn", 250), ("egg", 150), ("cabbage", 100), ("oil", 20)],
        "equipment": ["GAS_STOVE"],
        "notes": "Thick rice noodles with seafood sauce. Malabon specialty."
    },
    {
        "name": "Filipino Leche Flan",
        "cuisine": "filipino", "meals": ["snack"],
        "difficulty": "medium", "prep": 15, "cook": 40, "servings": 6,
        "veg": True, "vegan": False,
        "ingredients": [("egg", 400), ("milk", 500), ("sugar", 150), ("lemon", 20)],
        "equipment": ["GAS_STOVE"],
        "notes": "Caramel custard. Spanish-influenced dessert."
    },
    {
        "name": "Filipino Turon (Banana Spring Rolls)",
        "cuisine": "filipino", "meals": ["snack"],
        "difficulty": "easy", "prep": 15, "cook": 15, "servings": 3,
        "veg": True, "vegan": True,
        "ingredients": [("banana", 400), ("wheat flour", 100), ("sugar", 40), ("oil", 40)],
        "equipment": ["GAS_STOVE"],
        "notes": "Fried banana and jackfruit in spring roll wrapper. Street snack."
    },
    {
        "name": "Filipino Beef Nilaga",
        "cuisine": "filipino", "meals": ["lunch","dinner"],
        "difficulty": "easy", "prep": 15, "cook": 120, "servings": 4,
        "veg": False, "vegan": False,
        "ingredients": [("beef", 600), ("potato", 300), ("cabbage", 200), ("carrot", 150), ("onion", 80)],
        "equipment": ["GAS_STOVE"],
        "notes": "Clear boiled beef soup with vegetables. Simple, comforting."
    },
    {
        "name": "Filipino Ginisang Pechay",
        "cuisine": "filipino", "meals": ["lunch","dinner"],
        "difficulty": "easy", "prep": 10, "cook": 10, "servings": 3,
        "veg": False, "vegan": False,
        "ingredients": [("cabbage", 400), ("pork", 150), ("tomato", 100), ("garlic", 10), ("onion", 60), ("oil", 15)],
        "equipment": ["GAS_STOVE"],
        "notes": "Sauteed bok choy with pork. Everyday home cooking."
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

    new_recipes = [r for r in SOUTHEAST_ASIAN_RECIPES if r["name"] not in existing_names]
    print(f"  New to insert: {len(new_recipes)} / {len(SOUTHEAST_ASIAN_RECIPES)}")

    if not new_recipes:
        print("  Nothing new to insert")
        return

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

    cuisines = {}
    for r in new_recipes:
        c = r["cuisine"]
        cuisines[c] = cuisines.get(c, 0) + 1
    print("\n  New recipes by cuisine:")
    for c, n in sorted(cuisines.items()):
        print(f"    {c:<20} {n}")


if __name__ == "__main__":
    print("\n" + "="*55)
    print("  VITAE — Southeast Asian Recipe Expansion")
    print("="*55 + "\n")
    seed()
    print("\n  Southeast Asian seeding complete.\n")
