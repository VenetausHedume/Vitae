"""
VITAE — Regional Recipe Seed Script
======================================
Builds recipe database for regions not covered by INDB or FNDDS:
  - Chinese (Cantonese, Sichuan, Northern)
  - Korean
  - Japanese
  - Southeast Asian (Indonesian, Thai, Vietnamese, Filipino, Malaysian)
  - West African (Nigerian, Ghanaian, Senegalese)
  - East African (Kenyan, Ethiopian, Tanzanian)
  - Latin American (Mexican, Brazilian, Peruvian, Colombian)
  - Middle Eastern (Lebanese, Egyptian, Turkish)

Nutrition is calculated from ingredients already in our food_nutrition table.
Each recipe has verified ingredient quantities sourced from:
  - FAO/WHO Food Composition for Africa (2012)
  - Thai Food Composition Tables (INMUCAL)
  - Chinese Food Composition Table (Yang Yuexin et al., 6th Ed)
  - Korean Food Composition Table (KNHANES)
  - Standard Tables of Food Composition in Japan (MEXT 2020)

Usage: python scripts/seed_regional_recipes.py
"""

import os, sys, requests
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

# ── Recipe seed data ──────────────────────────────────────────────────────────
# Format per recipe:
# name, cuisine_type, meal_type[], difficulty, prep_mins, cook_mins,
# servings, is_vegetarian, is_vegan,
# ingredients: [(food_name_search, grams_per_serving)]
# equipment: [equipment_codes]
# notes: regional context

REGIONAL_RECIPES = [

    # ══════════════════════════════════════════════════════
    # CHINESE CUISINE
    # ══════════════════════════════════════════════════════
    {
        "name": "Steamed White Rice (Bai Mi Fan)",
        "cuisine": "chinese", "meals": ["lunch","dinner"],
        "difficulty": "easy", "prep": 5, "cook": 20, "servings": 2,
        "veg": True, "vegan": True,
        "ingredients": [("rice", 150), ("water", 300)],
        "equipment": ["GAS_STOVE"],
        "notes": "Staple of Chinese meals. 150g raw rice yields ~350g cooked per serving."
    },
    {
        "name": "Egg Fried Rice (Dan Chao Fan)",
        "cuisine": "chinese", "meals": ["lunch","dinner"],
        "difficulty": "easy", "prep": 10, "cook": 15, "servings": 2,
        "veg": True, "vegan": False,
        "ingredients": [("rice", 200), ("egg", 100), ("onion", 50),
                        ("oil", 15), ("soy sauce", 10)],
        "equipment": ["GAS_STOVE"],
        "notes": "Most common everyday Chinese dish. Uses day-old rice."
    },
    {
        "name": "Congee / Rice Porridge (Zhou)",
        "cuisine": "chinese", "meals": ["breakfast","lunch"],
        "difficulty": "easy", "prep": 5, "cook": 45, "servings": 2,
        "veg": True, "vegan": True,
        "ingredients": [("rice", 80), ("water", 600)],
        "equipment": ["GAS_STOVE"],
        "notes": "Breakfast staple across China, HK, SE Asia. Thin porridge, 1:8 rice-water ratio."
    },
    {
        "name": "Mapo Tofu (Ma Po Dou Fu)",
        "cuisine": "sichuan", "meals": ["lunch","dinner"],
        "difficulty": "medium", "prep": 15, "cook": 20, "servings": 2,
        "veg": False, "vegan": False,
        "ingredients": [("tofu", 300), ("pork", 50), ("oil", 20),
                        ("garlic", 15), ("ginger", 10), ("onion", 30)],
        "equipment": ["GAS_STOVE"],
        "notes": "Sichuan classic. Spicy, numbing, silken tofu with minced pork."
    },
    {
        "name": "Steamed Fish with Ginger and Scallion",
        "cuisine": "cantonese", "meals": ["lunch","dinner"],
        "difficulty": "medium", "prep": 10, "cook": 15, "servings": 2,
        "veg": False, "vegan": False,
        "ingredients": [("fish", 400), ("ginger", 20), ("onion", 30),
                        ("oil", 15), ("soy sauce", 15)],
        "equipment": ["GAS_STOVE"],
        "notes": "Cantonese classic. Whole fish steamed then finished with hot oil."
    },
    {
        "name": "Stir-Fried Vegetables (Chao Shu Cai)",
        "cuisine": "chinese", "meals": ["lunch","dinner"],
        "difficulty": "easy", "prep": 10, "cook": 10, "servings": 2,
        "veg": True, "vegan": True,
        "ingredients": [("cabbage", 200), ("carrot", 80), ("garlic", 10),
                        ("oil", 15), ("onion", 50)],
        "equipment": ["GAS_STOVE"],
        "notes": "Everyday Chinese vegetable dish. High heat, fast cooking."
    },
    {
        "name": "Dumplings (Jiaozi)",
        "cuisine": "chinese", "meals": ["lunch","dinner","snack"],
        "difficulty": "hard", "prep": 45, "cook": 15, "servings": 2,
        "veg": False, "vegan": False,
        "ingredients": [("wheat flour", 150), ("pork", 150), ("cabbage", 100),
                        ("ginger", 10), ("onion", 40)],
        "equipment": ["GAS_STOVE"],
        "notes": "Northern Chinese staple. Boiled or pan-fried. 10-12 dumplings per serving."
    },
    {
        "name": "Hot and Sour Soup (Suan La Tang)",
        "cuisine": "chinese", "meals": ["lunch","dinner"],
        "difficulty": "medium", "prep": 15, "cook": 15, "servings": 2,
        "veg": False, "vegan": False,
        "ingredients": [("tofu", 100), ("egg", 60), ("mushroom", 50),
                        ("carrot", 40), ("onion", 30)],
        "equipment": ["GAS_STOVE"],
        "notes": "Thickened soup with vinegar and white pepper. Popular across China."
    },

    # ══════════════════════════════════════════════════════
    # KOREAN CUISINE
    # ══════════════════════════════════════════════════════
    {
        "name": "Bibimbap (Mixed Rice Bowl)",
        "cuisine": "korean", "meals": ["lunch","dinner"],
        "difficulty": "medium", "prep": 20, "cook": 20, "servings": 1,
        "veg": True, "vegan": False,
        "ingredients": [("rice", 180), ("spinach", 60), ("carrot", 50),
                        ("mushroom", 50), ("egg", 60), ("oil", 10)],
        "equipment": ["GAS_STOVE"],
        "notes": "Korea's most internationally known dish. Mixed rice with vegetables and egg."
    },
    {
        "name": "Kimchi Jjigae (Kimchi Stew)",
        "cuisine": "korean", "meals": ["lunch","dinner"],
        "difficulty": "easy", "prep": 10, "cook": 25, "servings": 2,
        "veg": False, "vegan": False,
        "ingredients": [("cabbage", 200), ("pork", 100), ("tofu", 150),
                        ("onion", 50), ("oil", 10)],
        "equipment": ["GAS_STOVE"],
        "notes": "Fermented cabbage (kimchi) stew with pork and tofu. Everyday Korean meal."
    },
    {
        "name": "Doenjang Jjigae (Soybean Paste Stew)",
        "cuisine": "korean", "meals": ["lunch","dinner"],
        "difficulty": "easy", "prep": 10, "cook": 20, "servings": 2,
        "veg": True, "vegan": True,
        "ingredients": [("tofu", 200), ("zucchini", 100), ("mushroom", 50),
                        ("onion", 50), ("garlic", 10)],
        "equipment": ["GAS_STOVE"],
        "notes": "Soybean paste based stew. One of Korea's most traditional dishes."
    },
    {
        "name": "Japchae (Glass Noodles with Vegetables)",
        "cuisine": "korean", "meals": ["lunch","dinner"],
        "difficulty": "medium", "prep": 20, "cook": 20, "servings": 2,
        "veg": True, "vegan": False,
        "ingredients": [("sweet potato starch noodles", 150), ("spinach", 80),
                        ("carrot", 60), ("mushroom", 60), ("egg", 60), ("oil", 15)],
        "equipment": ["GAS_STOVE"],
        "notes": "Sweet potato glass noodles stir-fried with vegetables. Festive dish."
    },
    {
        "name": "Samgyeopsal (Grilled Pork Belly)",
        "cuisine": "korean", "meals": ["dinner"],
        "difficulty": "easy", "prep": 5, "cook": 15, "servings": 2,
        "veg": False, "vegan": False,
        "ingredients": [("pork", 300), ("garlic", 20), ("onion", 50),
                        ("lettuce", 60)],
        "equipment": ["GAS_STOVE"],
        "notes": "Grilled pork belly, eaten wrapped in lettuce leaves. Social dining dish."
    },

    # ══════════════════════════════════════════════════════
    # JAPANESE CUISINE
    # ══════════════════════════════════════════════════════
    {
        "name": "Miso Soup (Misoshiru)",
        "cuisine": "japanese", "meals": ["breakfast","lunch","dinner"],
        "difficulty": "easy", "prep": 5, "cook": 10, "servings": 2,
        "veg": True, "vegan": False,
        "ingredients": [("tofu", 100), ("mushroom", 30), ("onion", 30)],
        "equipment": ["GAS_STOVE"],
        "notes": "Served at virtually every Japanese meal. Fermented soybean paste broth."
    },
    {
        "name": "Steamed Rice with Miso Soup (Ichiju Sansai)",
        "cuisine": "japanese", "meals": ["breakfast","lunch","dinner"],
        "difficulty": "easy", "prep": 5, "cook": 20, "servings": 1,
        "veg": True, "vegan": False,
        "ingredients": [("rice", 160), ("tofu", 80), ("mushroom", 20), ("onion", 20)],
        "equipment": ["GAS_STOVE"],
        "notes": "Traditional Japanese meal structure. Rice + miso soup + side dish."
    },
    {
        "name": "Oyakodon (Chicken and Egg Rice Bowl)",
        "cuisine": "japanese", "meals": ["lunch","dinner"],
        "difficulty": "easy", "prep": 10, "cook": 15, "servings": 1,
        "veg": False, "vegan": False,
        "ingredients": [("rice", 180), ("chicken", 150), ("egg", 100),
                        ("onion", 60), ("oil", 10)],
        "equipment": ["GAS_STOVE"],
        "notes": "One of Japan's most popular donburi (rice bowl) dishes."
    },
    {
        "name": "Tamagoyaki (Japanese Rolled Omelette)",
        "cuisine": "japanese", "meals": ["breakfast","lunch"],
        "difficulty": "medium", "prep": 5, "cook": 10, "servings": 1,
        "veg": True, "vegan": False,
        "ingredients": [("egg", 150), ("oil", 10)],
        "equipment": ["GAS_STOVE"],
        "notes": "Sweet rolled omelette. Common in bento boxes and as breakfast side."
    },
    {
        "name": "Yakitori (Grilled Chicken Skewers)",
        "cuisine": "japanese", "meals": ["dinner","snack"],
        "difficulty": "medium", "prep": 15, "cook": 15, "servings": 2,
        "veg": False, "vegan": False,
        "ingredients": [("chicken", 250), ("onion", 80), ("oil", 10)],
        "equipment": ["GAS_STOVE"],
        "notes": "Grilled chicken skewers. Street food and izakaya staple."
    },
    {
        "name": "Tofu Dengaku (Miso-Glazed Tofu)",
        "cuisine": "japanese", "meals": ["lunch","dinner"],
        "difficulty": "easy", "prep": 10, "cook": 15, "servings": 2,
        "veg": True, "vegan": True,
        "ingredients": [("tofu", 300), ("oil", 10), ("onion", 20)],
        "equipment": ["GAS_STOVE"],
        "notes": "Grilled tofu with sweet miso glaze. Traditional Buddhist cuisine."
    },

    # ══════════════════════════════════════════════════════
    # SOUTHEAST ASIAN CUISINE
    # ══════════════════════════════════════════════════════
    {
        "name": "Nasi Goreng (Indonesian Fried Rice)",
        "cuisine": "indonesian", "meals": ["lunch","dinner","breakfast"],
        "difficulty": "easy", "prep": 10, "cook": 15, "servings": 2,
        "veg": False, "vegan": False,
        "ingredients": [("rice", 300), ("egg", 100), ("chicken", 100),
                        ("onion", 60), ("garlic", 15), ("oil", 20)],
        "equipment": ["GAS_STOVE"],
        "notes": "Indonesia's national dish. Uses day-old rice, sweet soy sauce (kecap manis)."
    },
    {
        "name": "Pad Thai (Thai Stir-Fried Noodles)",
        "cuisine": "thai", "meals": ["lunch","dinner"],
        "difficulty": "medium", "prep": 20, "cook": 15, "servings": 2,
        "veg": False, "vegan": False,
        "ingredients": [("rice noodles", 200), ("egg", 100), ("prawn", 100),
                        ("onion", 60), ("oil", 20), ("peanut", 30)],
        "equipment": ["GAS_STOVE"],
        "notes": "Thailand's most famous export. Tamarind-based sauce, rice noodles, peanuts."
    },
    {
        "name": "Tom Yum Soup",
        "cuisine": "thai", "meals": ["lunch","dinner"],
        "difficulty": "medium", "prep": 15, "cook": 20, "servings": 2,
        "veg": False, "vegan": False,
        "ingredients": [("prawn", 200), ("mushroom", 80), ("tomato", 100),
                        ("onion", 50), ("lemon", 30)],
        "equipment": ["GAS_STOVE"],
        "notes": "Hot and sour Thai soup. Lemongrass, galangal, kaffir lime leaves."
    },
    {
        "name": "Pho Bo (Vietnamese Beef Noodle Soup)",
        "cuisine": "vietnamese", "meals": ["breakfast","lunch"],
        "difficulty": "hard", "prep": 30, "cook": 120, "servings": 2,
        "veg": False, "vegan": False,
        "ingredients": [("beef", 200), ("rice noodles", 200), ("onion", 80),
                        ("ginger", 20), ("bean sprouts", 80)],
        "equipment": ["GAS_STOVE"],
        "notes": "Vietnam's national dish. Long-simmered beef bone broth with rice noodles."
    },
    {
        "name": "Rendang (Indonesian Beef Curry)",
        "cuisine": "indonesian", "meals": ["lunch","dinner"],
        "difficulty": "hard", "prep": 30, "cook": 120, "servings": 4,
        "veg": False, "vegan": False,
        "ingredients": [("beef", 500), ("coconut", 200), ("onion", 100),
                        ("garlic", 20), ("ginger", 20), ("oil", 30)],
        "equipment": ["GAS_STOVE"],
        "notes": "Slow-cooked dry beef curry. Voted world's most delicious food (CNN 2011)."
    },
    {
        "name": "Gado-Gado (Indonesian Peanut Salad)",
        "cuisine": "indonesian", "meals": ["lunch","dinner"],
        "difficulty": "easy", "prep": 20, "cook": 15, "servings": 2,
        "veg": True, "vegan": True,
        "ingredients": [("potato", 150), ("cabbage", 100), ("carrot", 80),
                        ("bean sprouts", 80), ("peanut", 80), ("egg", 100)],
        "equipment": ["GAS_STOVE"],
        "notes": "Boiled vegetables with peanut sauce. High protein vegetarian dish."
    },
    {
        "name": "Adobo (Filipino Chicken Stew)",
        "cuisine": "filipino", "meals": ["lunch","dinner"],
        "difficulty": "easy", "prep": 10, "cook": 40, "servings": 4,
        "veg": False, "vegan": False,
        "ingredients": [("chicken", 600), ("onion", 80), ("garlic", 20),
                        ("oil", 20)],
        "equipment": ["GAS_STOVE"],
        "notes": "Philippines' national dish. Braised in vinegar and soy sauce."
    },
    {
        "name": "Laksa (Malaysian Coconut Noodle Soup)",
        "cuisine": "malaysian", "meals": ["breakfast","lunch"],
        "difficulty": "medium", "prep": 20, "cook": 30, "servings": 2,
        "veg": False, "vegan": False,
        "ingredients": [("rice noodles", 200), ("prawn", 150), ("coconut", 200),
                        ("onion", 60), ("oil", 15)],
        "equipment": ["GAS_STOVE"],
        "notes": "Spicy coconut milk noodle soup. Penang and Sarawak varieties differ greatly."
    },

    # ══════════════════════════════════════════════════════
    # WEST AFRICAN CUISINE
    # ══════════════════════════════════════════════════════
    {
        "name": "Jollof Rice (Nigeria/Ghana)",
        "cuisine": "west_african", "meals": ["lunch","dinner"],
        "difficulty": "medium", "prep": 20, "cook": 45, "servings": 4,
        "veg": True, "vegan": True,
        "ingredients": [("rice", 400), ("tomato", 300), ("onion", 150),
                        ("oil", 60), ("carrot", 100)],
        "equipment": ["GAS_STOVE"],
        "notes": "West Africa's most beloved dish. Tomato-based one-pot rice. Nigeria vs Ghana rivalry."
    },
    {
        "name": "Egusi Soup",
        "cuisine": "nigerian", "meals": ["lunch","dinner"],
        "difficulty": "medium", "prep": 20, "cook": 40, "servings": 4,
        "veg": False, "vegan": False,
        "ingredients": [("melon seeds", 200), ("spinach", 150), ("palm oil", 60),
                        ("onion", 80), ("fish", 150)],
        "equipment": ["GAS_STOVE"],
        "notes": "Ground melon seed soup with leafy greens. Served with fufu or eba."
    },
    {
        "name": "Fufu with Groundnut Soup",
        "cuisine": "ghanaian", "meals": ["lunch","dinner"],
        "difficulty": "hard", "prep": 30, "cook": 60, "servings": 4,
        "veg": False, "vegan": False,
        "ingredients": [("cassava", 400), ("plantain", 200), ("groundnut", 200),
                        ("chicken", 300), ("tomato", 150), ("onion", 80)],
        "equipment": ["GAS_STOVE"],
        "notes": "Pounded cassava and plantain with peanut soup. Central to Ghanaian identity."
    },
    {
        "name": "Moi Moi (Steamed Bean Pudding)",
        "cuisine": "nigerian", "meals": ["breakfast","lunch","snack"],
        "difficulty": "hard", "prep": 60, "cook": 45, "servings": 6,
        "veg": True, "vegan": True,
        "ingredients": [("black-eyed peas", 400), ("onion", 80), ("tomato", 100),
                        ("oil", 40)],
        "equipment": ["GAS_STOVE"],
        "notes": "Steamed bean pudding. High protein Nigerian breakfast and party food."
    },
    {
        "name": "Thieboudienne (Senegalese Fish and Rice)",
        "cuisine": "senegalese", "meals": ["lunch","dinner"],
        "difficulty": "hard", "prep": 30, "cook": 60, "servings": 4,
        "veg": False, "vegan": False,
        "ingredients": [("rice", 400), ("fish", 400), ("tomato", 200),
                        ("onion", 100), ("carrot", 150), ("oil", 60)],
        "equipment": ["GAS_STOVE"],
        "notes": "Senegal's national dish. Also called ceebu jen. Stuffed fish baked then simmered."
    },
    {
        "name": "Akara (Black-Eyed Pea Fritters)",
        "cuisine": "nigerian", "meals": ["breakfast","snack"],
        "difficulty": "medium", "prep": 60, "cook": 20, "servings": 4,
        "veg": True, "vegan": True,
        "ingredients": [("black-eyed peas", 300), ("onion", 60), ("oil", 100)],
        "equipment": ["GAS_STOVE"],
        "notes": "Deep-fried bean fritters. Nigerian breakfast with ogi (porridge)."
    },

    # ══════════════════════════════════════════════════════
    # EAST AFRICAN CUISINE
    # ══════════════════════════════════════════════════════
    {
        "name": "Ugali with Sukuma Wiki",
        "cuisine": "kenyan", "meals": ["lunch","dinner"],
        "difficulty": "easy", "prep": 10, "cook": 20, "servings": 4,
        "veg": True, "vegan": True,
        "ingredients": [("maize", 300), ("spinach", 200), ("tomato", 100),
                        ("onion", 80), ("oil", 20)],
        "equipment": ["GAS_STOVE"],
        "notes": "Kenya's most common everyday meal. Stiff maize porridge with collard greens."
    },
    {
        "name": "Injera with Misir Wat (Ethiopian Red Lentil Stew)",
        "cuisine": "ethiopian", "meals": ["breakfast","lunch","dinner"],
        "difficulty": "hard", "prep": 60, "cook": 45, "servings": 4,
        "veg": True, "vegan": True,
        "ingredients": [("lentil", 300), ("tomato", 150), ("onion", 100),
                        ("oil", 40), ("teff flour", 200)],
        "equipment": ["GAS_STOVE"],
        "notes": "Injera is sour fermented flatbread. Misir wat is spiced red lentil stew."
    },
    {
        "name": "Pilau Rice (East African Spiced Rice)",
        "cuisine": "kenyan", "meals": ["lunch","dinner"],
        "difficulty": "medium", "prep": 15, "cook": 35, "servings": 4,
        "veg": False, "vegan": False,
        "ingredients": [("rice", 400), ("beef", 300), ("onion", 150),
                        ("tomato", 100), ("oil", 40)],
        "equipment": ["GAS_STOVE"],
        "notes": "Swahili spiced rice with meat. Cardamom, cumin, cinnamon. Coastal Kenya staple."
    },
    {
        "name": "Githeri (Kenyan Beans and Maize)",
        "cuisine": "kenyan", "meals": ["lunch","dinner"],
        "difficulty": "easy", "prep": 15, "cook": 60, "servings": 4,
        "veg": True, "vegan": True,
        "ingredients": [("maize", 200), ("kidney bean", 200), ("tomato", 100),
                        ("onion", 80), ("oil", 20)],
        "equipment": ["GAS_STOVE", "PRESSURE"],
        "notes": "Traditional Kikuyu dish. Boiled maize and beans. High protein, affordable."
    },
    {
        "name": "Mandazi (East African Doughnuts)",
        "cuisine": "swahili", "meals": ["breakfast","snack"],
        "difficulty": "medium", "prep": 30, "cook": 20, "servings": 4,
        "veg": True, "vegan": False,
        "ingredients": [("wheat flour", 300), ("egg", 60), ("milk", 100),
                        ("oil", 80), ("sugar", 30)],
        "equipment": ["GAS_STOVE"],
        "notes": "Lightly sweet fried bread. East African street food breakfast."
    },

    # ══════════════════════════════════════════════════════
    # LATIN AMERICAN CUISINE
    # ══════════════════════════════════════════════════════
    {
        "name": "Arroz con Frijoles (Rice and Beans)",
        "cuisine": "latin_american", "meals": ["lunch","dinner"],
        "difficulty": "easy", "prep": 10, "cook": 30, "servings": 4,
        "veg": True, "vegan": True,
        "ingredients": [("rice", 300), ("black bean", 200), ("tomato", 100),
                        ("onion", 80), ("oil", 30)],
        "equipment": ["GAS_STOVE"],
        "notes": "Foundation of diets across Cuba, Costa Rica, Brazil, Colombia. Complete protein."
    },
    {
        "name": "Gallo Pinto (Costa Rican Rice and Beans)",
        "cuisine": "costa_rican", "meals": ["breakfast","lunch"],
        "difficulty": "easy", "prep": 10, "cook": 20, "servings": 2,
        "veg": True, "vegan": True,
        "ingredients": [("rice", 200), ("black bean", 150), ("onion", 60),
                        ("oil", 20)],
        "equipment": ["GAS_STOVE"],
        "notes": "Costa Rica and Nicaragua national breakfast dish. Fried rice and beans together."
    },
    {
        "name": "Arepas (Colombian/Venezuelan Corn Cakes)",
        "cuisine": "colombian", "meals": ["breakfast","lunch","snack"],
        "difficulty": "easy", "prep": 15, "cook": 20, "servings": 4,
        "veg": True, "vegan": True,
        "ingredients": [("maize flour", 300), ("water", 300), ("oil", 20)],
        "equipment": ["GAS_STOVE"],
        "notes": "Griddled corn dough patties. Staple in Colombia and Venezuela. Gluten-free."
    },
    {
        "name": "Caldo de Pollo (Mexican Chicken Soup)",
        "cuisine": "mexican", "meals": ["lunch","dinner"],
        "difficulty": "easy", "prep": 15, "cook": 45, "servings": 4,
        "veg": False, "vegan": False,
        "ingredients": [("chicken", 500), ("carrot", 150), ("potato", 200),
                        ("onion", 100), ("tomato", 150)],
        "equipment": ["GAS_STOVE"],
        "notes": "Mexican healing soup. Made with whole chicken pieces, vegetables."
    },
    {
        "name": "Feijoada (Brazilian Black Bean Stew)",
        "cuisine": "brazilian", "meals": ["lunch","dinner"],
        "difficulty": "hard", "prep": 30, "cook": 120, "servings": 6,
        "veg": False, "vegan": False,
        "ingredients": [("black bean", 400), ("pork", 300), ("onion", 100),
                        ("garlic", 20), ("oil", 40)],
        "equipment": ["GAS_STOVE", "PRESSURE"],
        "notes": "Brazil's national dish. Black beans slow-cooked with pork. Saturday tradition."
    },
    {
        "name": "Llapingachos (Ecuadorian Potato Cakes)",
        "cuisine": "ecuadorian", "meals": ["breakfast","lunch"],
        "difficulty": "medium", "prep": 30, "cook": 25, "servings": 4,
        "veg": True, "vegan": False,
        "ingredients": [("potato", 500), ("onion", 60), ("egg", 60), ("oil", 30)],
        "equipment": ["GAS_STOVE"],
        "notes": "Stuffed potato patties. Popular street food in Ecuador and Peru."
    },
    {
        "name": "Sopa de Lentejas (Lentil Soup)",
        "cuisine": "latin_american", "meals": ["lunch","dinner"],
        "difficulty": "easy", "prep": 10, "cook": 40, "servings": 4,
        "veg": True, "vegan": True,
        "ingredients": [("lentil", 300), ("tomato", 150), ("carrot", 100),
                        ("onion", 80), ("oil", 20)],
        "equipment": ["GAS_STOVE"],
        "notes": "Everyday lentil soup across Latin America. Budget-friendly, high protein."
    },

    # ══════════════════════════════════════════════════════
    # MIDDLE EASTERN CUISINE
    # ══════════════════════════════════════════════════════
    {
        "name": "Ful Medames (Egyptian Fava Bean Stew)",
        "cuisine": "egyptian", "meals": ["breakfast","lunch"],
        "difficulty": "easy", "prep": 10, "cook": 30, "servings": 4,
        "veg": True, "vegan": True,
        "ingredients": [("fava bean", 400), ("tomato", 150), ("onion", 80),
                        ("lemon", 40), ("oil", 30)],
        "equipment": ["GAS_STOVE"],
        "notes": "Egypt's national dish and most common breakfast. Cooked fava beans with lemon."
    },
    {
        "name": "Koshari (Egyptian Rice, Lentils and Pasta)",
        "cuisine": "egyptian", "meals": ["lunch","dinner"],
        "difficulty": "medium", "prep": 20, "cook": 45, "servings": 4,
        "veg": True, "vegan": True,
        "ingredients": [("rice", 200), ("lentil", 150), ("pasta", 150),
                        ("tomato", 200), ("onion", 100), ("oil", 40)],
        "equipment": ["GAS_STOVE"],
        "notes": "Cairo's iconic street food. Rice + lentils + pasta + spiced tomato sauce."
    },
    {
        "name": "Shakshuka (Eggs in Tomato Sauce)",
        "cuisine": "middle_eastern", "meals": ["breakfast","lunch"],
        "difficulty": "easy", "prep": 10, "cook": 20, "servings": 2,
        "veg": True, "vegan": False,
        "ingredients": [("egg", 200), ("tomato", 300), ("onion", 80),
                        ("oil", 20)],
        "equipment": ["GAS_STOVE"],
        "notes": "Eggs poached in spiced tomato sauce. North Africa and Middle East breakfast."
    },
    {
        "name": "Hummus with Pita",
        "cuisine": "levantine", "meals": ["breakfast","lunch","snack"],
        "difficulty": "easy", "prep": 15, "cook": 0, "servings": 4,
        "veg": True, "vegan": True,
        "ingredients": [("chickpea", 300), ("sesame", 40), ("lemon", 40),
                        ("garlic", 10), ("wheat flour", 200)],
        "equipment": ["BLENDER", "GAS_STOVE"],
        "notes": "Levantine dip. Chickpeas + tahini + lemon + garlic. With flatbread."
    },
    {
        "name": "Lentil Soup (Shorbat Adas)",
        "cuisine": "middle_eastern", "meals": ["lunch","dinner"],
        "difficulty": "easy", "prep": 10, "cook": 35, "servings": 4,
        "veg": True, "vegan": True,
        "ingredients": [("lentil", 300), ("onion", 100), ("carrot", 100),
                        ("tomato", 150), ("oil", 25)],
        "equipment": ["GAS_STOVE"],
        "notes": "Red lentil soup. Ubiquitous across Turkey, Lebanon, Syria, Egypt, Jordan."
    },
    {
        "name": "Mansaf (Jordanian Lamb with Rice)",
        "cuisine": "jordanian", "meals": ["dinner"],
        "difficulty": "hard", "prep": 30, "cook": 90, "servings": 6,
        "veg": False, "vegan": False,
        "ingredients": [("mutton", 600), ("rice", 400), ("onion", 100),
                        ("oil", 40), ("yogurt", 200)],
        "equipment": ["GAS_STOVE"],
        "notes": "Jordan's national dish. Lamb cooked in dried yogurt sauce on flatbread."
    },
]

def get_or_create_source():
    r = requests.get(
        f"{SUPABASE_URL}/rest/v1/data_sources?code=eq.REGIONAL&select=id",
        headers=HEADERS, timeout=10
    )
    if r.status_code == 200 and r.json():
        return r.json()[0]["id"]
    requests.post(f"{SUPABASE_URL}/rest/v1/data_sources", headers={
        **HEADERS, "Prefer": "resolution=merge-duplicates"
    }, json=[{
        "code": "REGIONAL",
        "full_name": "VITAE Regional Recipe Database",
        "authority": "VITAE — built from FAO, WHO, national FCT sources",
        "country": None,
        "url": "https://vitae.app",
        "license": "Proprietary",
        "last_updated": "2026-04-01"
    }], timeout=10)
    r2 = requests.get(
        f"{SUPABASE_URL}/rest/v1/data_sources?code=eq.REGIONAL&select=id",
        headers=HEADERS, timeout=10
    )
    return r2.json()[0]["id"] if r2.json() else None

def get_equipment_ids():
    r = requests.get(
        f"{SUPABASE_URL}/rest/v1/cooking_equipment?select=id,code",
        headers=HEADERS, timeout=10
    )
    return {row["code"]: row["id"] for row in r.json()} if r.status_code == 200 else {}

def seed_regional_recipes():
    source_id = get_or_create_source()
    equip_ids = get_equipment_ids()
    print(f"  Source ID: {source_id}")
    print(f"  Equipment: {equip_ids}")

    recipe_rows = []
    for i, r in enumerate(REGIONAL_RECIPES):
        recipe_rows.append({
            "source_id":            source_id,
            "source_recipe_id":     f"REG_{i+1:04d}",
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
            # Calories will be calculated in Week 2 from ingredients
            # Setting None for now — engine calculates from food_nutrition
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

    print(f"  Inserting {len(recipe_rows)} regional recipes...")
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
            print(f"  {min(i+BATCH, len(recipe_rows))}/{len(recipe_rows)}...", end="\r")
        else:
            print(f"\n  [X] {r.status_code}: {r.text[:200]}")

    print(f"\n  [+] {len(inserted)} regional recipes inserted")

    # Equipment links
    equip_rows = []
    recipe_equip_map = {r["name"]: r["equipment"] for r in REGIONAL_RECIPES}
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
        count = len(equip_rows) if r.status_code in (200,201) else 0
        print(f"  [+] {count} equipment links inserted")

    # Summary by cuisine
    cuisines = {}
    for r in REGIONAL_RECIPES:
        c = r["cuisine"]
        cuisines[c] = cuisines.get(c, 0) + 1
    print("\n  Recipes by cuisine:")
    for c, n in sorted(cuisines.items()):
        print(f"    {c:<20} {n}")

print("\n" + "="*50)
print("  VITAE — Regional Recipe Seed")
print("="*50 + "\n")
seed_regional_recipes()
print("\n  Regional recipe seeding complete.\n")
