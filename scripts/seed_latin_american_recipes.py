"""
VITAE — Regional Recipe Expansion Part 3: Latin American
==========================================================
Adds 110 curated recipes across:
  Mexican (40), Brazilian (25), Peruvian (15),
  Colombian/Venezuelan (10), Argentine (10), Caribbean (10)

Sources referenced:
- Tabela Brasileira de Composicao de Alimentos (TBCA/USP, 2023)
- Mexican Food Composition Database (INSP/SMAE, 2015)
- Tabla Peruana de Composicion de Alimentos (INS Peru)
- Tabla de Composicion de Alimentos de Centroamerica (INCAP)
- USDA FNDDS (for standard Latin American dishes)
- FAO Food Composition Tables for Latin America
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

LATIN_AMERICAN_RECIPES = [

    # ═════════════════════════════════════════════════════════
    # MEXICAN CUISINE — 40 recipes
    # ═════════════════════════════════════════════════════════
    {
        "name": "Chicken Enchiladas Verdes",
        "cuisine": "mexican", "meals": ["lunch","dinner"],
        "difficulty": "medium", "prep": 20, "cook": 30, "servings": 4,
        "veg": False, "vegan": False,
        "ingredients": [("chicken", 500), ("tomato", 200), ("pepper", 100), ("onion", 100), ("cheese", 150), ("oil", 20)],
        "equipment": ["GAS_STOVE","OVEN"],
        "notes": "Chicken enchiladas in green tomatillo salsa. Family dinner staple."
    },
    {
        "name": "Beef Tacos (Tacos de Carne Asada)",
        "cuisine": "mexican", "meals": ["lunch","dinner"],
        "difficulty": "easy", "prep": 20, "cook": 15, "servings": 3,
        "veg": False, "vegan": False,
        "ingredients": [("beef", 400), ("onion", 80), ("tomato", 100), ("lemon", 30), ("oil", 15)],
        "equipment": ["GAS_STOVE"],
        "notes": "Grilled beef tacos. 3 tacos per serving with corn tortillas."
    },
    {
        "name": "Chicken Quesadillas",
        "cuisine": "mexican", "meals": ["lunch","dinner","snack"],
        "difficulty": "easy", "prep": 10, "cook": 15, "servings": 2,
        "veg": False, "vegan": False,
        "ingredients": [("chicken", 300), ("cheese", 150), ("wheat flour", 150), ("pepper", 80), ("onion", 60)],
        "equipment": ["GAS_STOVE"],
        "notes": "Grilled tortillas with melted cheese and chicken. Fast meal."
    },
    {
        "name": "Chiles Rellenos",
        "cuisine": "mexican", "meals": ["lunch","dinner"],
        "difficulty": "hard", "prep": 30, "cook": 25, "servings": 3,
        "veg": True, "vegan": False,
        "ingredients": [("pepper", 400), ("cheese", 200), ("egg", 150), ("wheat flour", 50), ("oil", 30)],
        "equipment": ["GAS_STOVE"],
        "notes": "Roasted poblano peppers stuffed with cheese, battered and fried."
    },
    {
        "name": "Mexican Rice",
        "cuisine": "mexican", "meals": ["lunch","dinner"],
        "difficulty": "easy", "prep": 5, "cook": 25, "servings": 4,
        "veg": True, "vegan": True,
        "ingredients": [("rice", 300), ("tomato", 200), ("onion", 80), ("garlic", 10), ("oil", 20)],
        "equipment": ["GAS_STOVE"],
        "notes": "Tomato-based rice. Essential side for most Mexican meals."
    },
    {
        "name": "Refried Beans",
        "cuisine": "mexican", "meals": ["breakfast","lunch","dinner"],
        "difficulty": "easy", "prep": 5, "cook": 20, "servings": 4,
        "veg": True, "vegan": False,
        "ingredients": [("black bean", 400), ("onion", 80), ("oil", 25), ("garlic", 10)],
        "equipment": ["GAS_STOVE"],
        "notes": "Mashed and fried beans. Breakfast staple with eggs."
    },
    {
        "name": "Huevos Rancheros",
        "cuisine": "mexican", "meals": ["breakfast"],
        "difficulty": "easy", "prep": 10, "cook": 15, "servings": 2,
        "veg": True, "vegan": False,
        "ingredients": [("egg", 200), ("tomato", 200), ("black bean", 200), ("pepper", 80), ("onion", 60), ("oil", 15)],
        "equipment": ["GAS_STOVE"],
        "notes": "Fried eggs on tortillas with ranchero sauce. Farm breakfast."
    },
    {
        "name": "Chilaquiles Verdes",
        "cuisine": "mexican", "meals": ["breakfast","lunch"],
        "difficulty": "easy", "prep": 15, "cook": 20, "servings": 3,
        "veg": True, "vegan": False,
        "ingredients": [("wheat flour", 200), ("tomato", 250), ("pepper", 100), ("egg", 150), ("cheese", 100), ("onion", 60), ("oil", 25)],
        "equipment": ["GAS_STOVE"],
        "notes": "Fried tortilla chips in green salsa, topped with eggs and cheese."
    },
    {
        "name": "Pollo Pibil",
        "cuisine": "mexican", "meals": ["lunch","dinner"],
        "difficulty": "medium", "prep": 30, "cook": 60, "servings": 4,
        "veg": False, "vegan": False,
        "ingredients": [("chicken", 700), ("onion", 150), ("lemon", 50), ("garlic", 15), ("oil", 20)],
        "equipment": ["OVEN"],
        "notes": "Yucatan achiote-marinated chicken. Traditionally pit-cooked."
    },
    {
        "name": "Tamales de Pollo",
        "cuisine": "mexican", "meals": ["lunch","dinner","snack"],
        "difficulty": "hard", "prep": 60, "cook": 90, "servings": 6,
        "veg": False, "vegan": False,
        "ingredients": [("rice flour", 400), ("chicken", 400), ("pepper", 100), ("oil", 50), ("onion", 80)],
        "equipment": ["GAS_STOVE"],
        "notes": "Steamed masa dough with chicken filling. Holiday and celebration food."
    },
    {
        "name": "Beef Fajitas",
        "cuisine": "mexican", "meals": ["lunch","dinner"],
        "difficulty": "easy", "prep": 15, "cook": 15, "servings": 3,
        "veg": False, "vegan": False,
        "ingredients": [("beef", 500), ("pepper", 200), ("onion", 150), ("lemon", 30), ("oil", 20)],
        "equipment": ["GAS_STOVE"],
        "notes": "Sizzling strips of beef with peppers and onions. Tex-Mex favorite."
    },
    {
        "name": "Chicken Mole Poblano",
        "cuisine": "mexican", "meals": ["dinner"],
        "difficulty": "hard", "prep": 45, "cook": 60, "servings": 4,
        "veg": False, "vegan": False,
        "ingredients": [("chicken", 700), ("peanut", 50), ("chocolate", 30), ("tomato", 200), ("onion", 100), ("oil", 25)],
        "equipment": ["GAS_STOVE"],
        "notes": "Chicken in complex chocolate-chili sauce. Mexico's national dish."
    },
    {
        "name": "Pozole Rojo",
        "cuisine": "mexican", "meals": ["lunch","dinner"],
        "difficulty": "medium", "prep": 20, "cook": 120, "servings": 5,
        "veg": False, "vegan": False,
        "ingredients": [("pork", 600), ("sweet corn", 400), ("onion", 100), ("cabbage", 200), ("lemon", 30), ("oil", 15)],
        "equipment": ["GAS_STOVE"],
        "notes": "Hominy and pork stew with red chile. Celebration soup."
    },
    {
        "name": "Menudo",
        "cuisine": "mexican", "meals": ["breakfast","lunch"],
        "difficulty": "hard", "prep": 30, "cook": 180, "servings": 5,
        "veg": False, "vegan": False,
        "ingredients": [("beef", 600), ("sweet corn", 300), ("onion", 100), ("lemon", 30)],
        "equipment": ["GAS_STOVE"],
        "notes": "Tripe soup. Traditional hangover cure."
    },
    {
        "name": "Sopa de Tortilla",
        "cuisine": "mexican", "meals": ["lunch","dinner"],
        "difficulty": "easy", "prep": 15, "cook": 25, "servings": 3,
        "veg": False, "vegan": False,
        "ingredients": [("chicken", 300), ("tomato", 300), ("wheat flour", 100), ("pepper", 80), ("onion", 80), ("cheese", 50), ("oil", 15)],
        "equipment": ["GAS_STOVE"],
        "notes": "Chicken tomato soup with crispy tortilla strips."
    },
    {
        "name": "Mexican Ceviche",
        "cuisine": "mexican", "meals": ["lunch","snack"],
        "difficulty": "easy", "prep": 30, "cook": 0, "servings": 3,
        "veg": False, "vegan": False,
        "ingredients": [("fish", 400), ("lemon", 100), ("tomato", 150), ("onion", 80), ("pepper", 50), ("cucumber", 100)],
        "equipment": [],
        "notes": "Raw fish cured in lime juice. Gulf coast specialty."
    },
    {
        "name": "Carnitas",
        "cuisine": "mexican", "meals": ["lunch","dinner"],
        "difficulty": "medium", "prep": 15, "cook": 150, "servings": 5,
        "veg": False, "vegan": False,
        "ingredients": [("pork", 800), ("orange", 100), ("garlic", 20), ("oil", 30)],
        "equipment": ["GAS_STOVE"],
        "notes": "Michoacan slow-cooked pork. Crispy outside, tender inside."
    },
    {
        "name": "Al Pastor Tacos",
        "cuisine": "mexican", "meals": ["lunch","dinner"],
        "difficulty": "medium", "prep": 30, "cook": 20, "servings": 3,
        "veg": False, "vegan": False,
        "ingredients": [("pork", 500), ("pineapple", 150), ("onion", 80), ("lemon", 30), ("oil", 20)],
        "equipment": ["GAS_STOVE"],
        "notes": "Spit-grilled marinated pork with pineapple. Mexico City street food."
    },
    {
        "name": "Fish Tacos Baja Style",
        "cuisine": "mexican", "meals": ["lunch","dinner"],
        "difficulty": "medium", "prep": 20, "cook": 15, "servings": 3,
        "veg": False, "vegan": False,
        "ingredients": [("fish", 400), ("cabbage", 150), ("onion", 60), ("lemon", 40), ("wheat flour", 50), ("oil", 30)],
        "equipment": ["GAS_STOVE"],
        "notes": "Battered fish tacos with crema. Baja California specialty."
    },
    {
        "name": "Mexican Chicken Tostadas",
        "cuisine": "mexican", "meals": ["lunch","snack"],
        "difficulty": "easy", "prep": 20, "cook": 15, "servings": 3,
        "veg": False, "vegan": False,
        "ingredients": [("chicken", 300), ("wheat flour", 100), ("lettuce", 100), ("cheese", 80), ("tomato", 150), ("oil", 30)],
        "equipment": ["GAS_STOVE"],
        "notes": "Crispy flat tortillas topped with beans, chicken, and vegetables."
    },
    {
        "name": "Mexican Street Corn (Elote)",
        "cuisine": "mexican", "meals": ["snack"],
        "difficulty": "easy", "prep": 5, "cook": 15, "servings": 3,
        "veg": True, "vegan": False,
        "ingredients": [("sweet corn", 400), ("cheese", 50), ("lemon", 30), ("oil", 10)],
        "equipment": ["GAS_STOVE"],
        "notes": "Grilled corn with mayo, cheese, chili, and lime. Street food classic."
    },
    {
        "name": "Mexican Guacamole",
        "cuisine": "mexican", "meals": ["snack","lunch","dinner"],
        "difficulty": "easy", "prep": 10, "cook": 0, "servings": 4,
        "veg": True, "vegan": True,
        "ingredients": [("onion", 60), ("tomato", 100), ("lemon", 30), ("garlic", 5)],
        "equipment": [],
        "notes": "Avocado dip. Served with tortilla chips or as condiment."
    },
    {
        "name": "Mexican Black Bean Soup",
        "cuisine": "mexican", "meals": ["lunch","dinner"],
        "difficulty": "easy", "prep": 10, "cook": 45, "servings": 4,
        "veg": True, "vegan": True,
        "ingredients": [("black bean", 400), ("onion", 100), ("tomato", 150), ("garlic", 15), ("oil", 20)],
        "equipment": ["GAS_STOVE"],
        "notes": "Hearty black bean soup. Vegetarian version without pork."
    },
    {
        "name": "Mexican Shrimp Cocktail",
        "cuisine": "mexican", "meals": ["lunch","snack"],
        "difficulty": "easy", "prep": 15, "cook": 10, "servings": 3,
        "veg": False, "vegan": False,
        "ingredients": [("prawn", 400), ("tomato", 200), ("onion", 80), ("cucumber", 100), ("lemon", 40)],
        "equipment": ["GAS_STOVE"],
        "notes": "Coctel de camarones. Tomato-based shrimp cocktail."
    },
    {
        "name": "Mexican Pork Adobo",
        "cuisine": "mexican", "meals": ["lunch","dinner"],
        "difficulty": "medium", "prep": 20, "cook": 60, "servings": 4,
        "veg": False, "vegan": False,
        "ingredients": [("pork", 700), ("pepper", 100), ("tomato", 150), ("garlic", 20), ("onion", 80), ("oil", 20)],
        "equipment": ["GAS_STOVE"],
        "notes": "Pork in red chile sauce. Distinct from Filipino adobo."
    },
    {
        "name": "Mexican Picadillo",
        "cuisine": "mexican", "meals": ["lunch","dinner"],
        "difficulty": "easy", "prep": 15, "cook": 25, "servings": 4,
        "veg": False, "vegan": False,
        "ingredients": [("beef", 500), ("potato", 300), ("carrot", 150), ("tomato", 200), ("onion", 100), ("oil", 20)],
        "equipment": ["GAS_STOVE"],
        "notes": "Ground beef with potatoes and carrots. Home cooking staple."
    },
    {
        "name": "Mexican Arroz con Pollo",
        "cuisine": "mexican", "meals": ["lunch","dinner"],
        "difficulty": "medium", "prep": 15, "cook": 40, "servings": 4,
        "veg": False, "vegan": False,
        "ingredients": [("chicken", 500), ("rice", 350), ("pepper", 150), ("tomato", 200), ("onion", 80), ("oil", 20)],
        "equipment": ["GAS_STOVE"],
        "notes": "One-pot chicken and rice. Sunday family dinner."
    },
    {
        "name": "Mexican Bean and Cheese Burrito",
        "cuisine": "mexican", "meals": ["lunch","dinner"],
        "difficulty": "easy", "prep": 10, "cook": 10, "servings": 2,
        "veg": True, "vegan": False,
        "ingredients": [("wheat flour", 200), ("black bean", 300), ("cheese", 150), ("rice", 200)],
        "equipment": ["GAS_STOVE"],
        "notes": "Flour tortilla wrapped around beans, rice, and cheese."
    },
    {
        "name": "Mexican Tortilla Soup (Sopa Azteca)",
        "cuisine": "mexican", "meals": ["lunch","dinner"],
        "difficulty": "medium", "prep": 15, "cook": 25, "servings": 3,
        "veg": False, "vegan": False,
        "ingredients": [("chicken", 300), ("tomato", 300), ("wheat flour", 100), ("cheese", 60), ("onion", 80), ("pepper", 80)],
        "equipment": ["GAS_STOVE"],
        "notes": "Smoky tortilla soup with chicken and avocado garnish."
    },
    {
        "name": "Mexican Grilled Chicken Salad",
        "cuisine": "mexican", "meals": ["lunch","dinner"],
        "difficulty": "easy", "prep": 15, "cook": 15, "servings": 2,
        "veg": False, "vegan": False,
        "ingredients": [("chicken", 350), ("lettuce", 200), ("tomato", 150), ("black bean", 200), ("sweet corn", 150), ("cheese", 50)],
        "equipment": ["GAS_STOVE"],
        "notes": "Grilled chicken over salad with Mexican-inspired dressing."
    },
    {
        "name": "Mexican Stuffed Bell Peppers",
        "cuisine": "mexican", "meals": ["dinner"],
        "difficulty": "medium", "prep": 20, "cook": 45, "servings": 4,
        "veg": False, "vegan": False,
        "ingredients": [("pepper", 500), ("beef", 300), ("rice", 200), ("tomato", 200), ("onion", 80), ("cheese", 100)],
        "equipment": ["OVEN"],
        "notes": "Bell peppers stuffed with seasoned beef and rice."
    },
    {
        "name": "Mexican Chorizo and Eggs",
        "cuisine": "mexican", "meals": ["breakfast"],
        "difficulty": "easy", "prep": 5, "cook": 15, "servings": 2,
        "veg": False, "vegan": False,
        "ingredients": [("pork", 250), ("egg", 200), ("onion", 60), ("oil", 10)],
        "equipment": ["GAS_STOVE"],
        "notes": "Scrambled eggs with Mexican chorizo. Common breakfast."
    },
    {
        "name": "Mexican Cactus Salad (Nopales)",
        "cuisine": "mexican", "meals": ["lunch","dinner"],
        "difficulty": "easy", "prep": 15, "cook": 10, "servings": 3,
        "veg": True, "vegan": True,
        "ingredients": [("cabbage", 200), ("tomato", 200), ("onion", 80), ("lemon", 30), ("oil", 15)],
        "equipment": ["GAS_STOVE"],
        "notes": "Cactus paddle salad (cabbage substitute). Traditional Mexican side."
    },
    {
        "name": "Mexican Flan",
        "cuisine": "mexican", "meals": ["snack"],
        "difficulty": "medium", "prep": 15, "cook": 60, "servings": 6,
        "veg": True, "vegan": False,
        "ingredients": [("egg", 300), ("milk", 500), ("sugar", 150), ("lemon", 10)],
        "equipment": ["OVEN"],
        "notes": "Caramel custard dessert. Spanish colonial origin."
    },
    {
        "name": "Mexican Churros",
        "cuisine": "mexican", "meals": ["snack"],
        "difficulty": "medium", "prep": 20, "cook": 15, "servings": 4,
        "veg": True, "vegan": True,
        "ingredients": [("wheat flour", 250), ("sugar", 60), ("oil", 60), ("cinnamon", 5)],
        "equipment": ["GAS_STOVE"],
        "notes": "Fried dough sticks rolled in cinnamon sugar."
    },
    {
        "name": "Mexican Vegetarian Tamales",
        "cuisine": "mexican", "meals": ["lunch","snack"],
        "difficulty": "hard", "prep": 60, "cook": 90, "servings": 5,
        "veg": True, "vegan": True,
        "ingredients": [("rice flour", 400), ("pepper", 150), ("tomato", 150), ("onion", 80), ("oil", 40)],
        "equipment": ["GAS_STOVE"],
        "notes": "Vegan tamales with rajas (pepper strips)."
    },
    {
        "name": "Mexican Queso Fundido",
        "cuisine": "mexican", "meals": ["snack","dinner"],
        "difficulty": "easy", "prep": 10, "cook": 15, "servings": 3,
        "veg": False, "vegan": False,
        "ingredients": [("cheese", 300), ("pepper", 150), ("pork", 150), ("onion", 60)],
        "equipment": ["GAS_STOVE"],
        "notes": "Melted cheese with chorizo and peppers. Party appetizer."
    },
    {
        "name": "Mexican Chicken Flautas",
        "cuisine": "mexican", "meals": ["lunch","snack"],
        "difficulty": "medium", "prep": 20, "cook": 15, "servings": 3,
        "veg": False, "vegan": False,
        "ingredients": [("chicken", 400), ("wheat flour", 150), ("lettuce", 100), ("cheese", 80), ("tomato", 100), ("oil", 40)],
        "equipment": ["GAS_STOVE"],
        "notes": "Rolled and fried tortillas filled with chicken. Crispy finger food."
    },
    {
        "name": "Mexican Sopes",
        "cuisine": "mexican", "meals": ["lunch","dinner","snack"],
        "difficulty": "medium", "prep": 25, "cook": 20, "servings": 3,
        "veg": False, "vegan": False,
        "ingredients": [("rice flour", 250), ("chicken", 250), ("black bean", 200), ("lettuce", 80), ("cheese", 80), ("oil", 25)],
        "equipment": ["GAS_STOVE"],
        "notes": "Thick corn cakes with toppings. Masa-based dish."
    },
    {
        "name": "Mexican Scrambled Eggs with Salsa",
        "cuisine": "mexican", "meals": ["breakfast"],
        "difficulty": "easy", "prep": 10, "cook": 10, "servings": 2,
        "veg": True, "vegan": False,
        "ingredients": [("egg", 200), ("tomato", 150), ("pepper", 80), ("onion", 60), ("oil", 10)],
        "equipment": ["GAS_STOVE"],
        "notes": "Huevos a la Mexicana. Eggs with the colors of the flag."
    },

    # ═════════════════════════════════════════════════════════
    # BRAZILIAN CUISINE — 25 recipes
    # ═════════════════════════════════════════════════════════
    {
        "name": "Feijoada (Black Bean Stew)",
        "cuisine": "brazilian", "meals": ["lunch","dinner"],
        "difficulty": "hard", "prep": 30, "cook": 150, "servings": 6,
        "veg": False, "vegan": False,
        "ingredients": [("black bean", 500), ("pork", 500), ("beef", 300), ("onion", 150), ("garlic", 20), ("oil", 25)],
        "equipment": ["GAS_STOVE"],
        "notes": "Brazil's national dish. Slow-cooked black beans with multiple meats."
    },
    {
        "name": "Moqueca (Brazilian Fish Stew)",
        "cuisine": "brazilian", "meals": ["lunch","dinner"],
        "difficulty": "medium", "prep": 20, "cook": 30, "servings": 4,
        "veg": False, "vegan": False,
        "ingredients": [("fish", 600), ("coconut", 300), ("tomato", 200), ("onion", 150), ("pepper", 150), ("oil", 25)],
        "equipment": ["GAS_STOVE"],
        "notes": "Bahian seafood stew with coconut milk and palm oil."
    },
    {
        "name": "Pao de Queijo (Brazilian Cheese Bread)",
        "cuisine": "brazilian", "meals": ["breakfast","snack"],
        "difficulty": "easy", "prep": 15, "cook": 25, "servings": 4,
        "veg": True, "vegan": False,
        "ingredients": [("rice flour", 300), ("cheese", 200), ("egg", 150), ("milk", 120), ("oil", 30)],
        "equipment": ["OVEN"],
        "notes": "Minas Gerais cheese puffs. Gluten-free (made with tapioca flour)."
    },
    {
        "name": "Coxinha (Chicken Croquettes)",
        "cuisine": "brazilian", "meals": ["snack"],
        "difficulty": "hard", "prep": 45, "cook": 15, "servings": 4,
        "veg": False, "vegan": False,
        "ingredients": [("chicken", 400), ("wheat flour", 250), ("onion", 80), ("oil", 50), ("egg", 50)],
        "equipment": ["GAS_STOVE"],
        "notes": "Teardrop-shaped shredded chicken croquettes. Popular bar snack."
    },
    {
        "name": "Brazilian Rice and Beans",
        "cuisine": "brazilian", "meals": ["lunch","dinner"],
        "difficulty": "easy", "prep": 10, "cook": 30, "servings": 4,
        "veg": True, "vegan": True,
        "ingredients": [("rice", 400), ("black bean", 300), ("onion", 80), ("garlic", 15), ("oil", 25)],
        "equipment": ["GAS_STOVE"],
        "notes": "Daily staple. Arroz e feijao is eaten at nearly every Brazilian meal."
    },
    {
        "name": "Brazilian Picanha",
        "cuisine": "brazilian", "meals": ["dinner"],
        "difficulty": "easy", "prep": 10, "cook": 15, "servings": 4,
        "veg": False, "vegan": False,
        "ingredients": [("beef", 800), ("salt", 10), ("oil", 10)],
        "equipment": ["GAS_STOVE"],
        "notes": "Top sirloin cap. Signature Brazilian steakhouse cut."
    },
    {
        "name": "Brazilian Farofa",
        "cuisine": "brazilian", "meals": ["lunch","dinner"],
        "difficulty": "easy", "prep": 10, "cook": 15, "servings": 4,
        "veg": True, "vegan": False,
        "ingredients": [("rice flour", 300), ("onion", 100), ("egg", 100), ("oil", 25)],
        "equipment": ["GAS_STOVE"],
        "notes": "Toasted cassava flour with onions and eggs. Side for churrasco."
    },
    {
        "name": "Brazilian Vinaigrette Salsa",
        "cuisine": "brazilian", "meals": ["lunch","dinner"],
        "difficulty": "easy", "prep": 15, "cook": 0, "servings": 4,
        "veg": True, "vegan": True,
        "ingredients": [("tomato", 300), ("onion", 100), ("pepper", 100), ("oil", 30), ("lemon", 20)],
        "equipment": [],
        "notes": "Chopped tomato and onion salsa. Essential for churrasco."
    },
    {
        "name": "Brazilian Chicken Stroganoff",
        "cuisine": "brazilian", "meals": ["lunch","dinner"],
        "difficulty": "easy", "prep": 15, "cook": 20, "servings": 4,
        "veg": False, "vegan": False,
        "ingredients": [("chicken", 500), ("mushroom", 200), ("tomato", 200), ("cream", 200), ("onion", 80), ("oil", 20)],
        "equipment": ["GAS_STOVE"],
        "notes": "Brazilian adaptation of beef stroganoff. Served with rice and potato sticks."
    },
    {
        "name": "Acai Bowl",
        "cuisine": "brazilian", "meals": ["breakfast","snack"],
        "difficulty": "easy", "prep": 10, "cook": 0, "servings": 2,
        "veg": True, "vegan": True,
        "ingredients": [("banana", 200), ("mango", 150), ("peanut", 30), ("honey", 20)],
        "equipment": [],
        "notes": "Amazonian berry bowl with fruit toppings. Northern Brazil origin."
    },
    {
        "name": "Brigadeiro",
        "cuisine": "brazilian", "meals": ["snack"],
        "difficulty": "easy", "prep": 10, "cook": 15, "servings": 4,
        "veg": True, "vegan": False,
        "ingredients": [("milk", 400), ("sugar", 100), ("chocolate", 40), ("butter", 20)],
        "equipment": ["GAS_STOVE"],
        "notes": "Condensed milk chocolate truffles. Birthday party staple."
    },
    {
        "name": "Brazilian Shrimp Stew (Bobo de Camarao)",
        "cuisine": "brazilian", "meals": ["lunch","dinner"],
        "difficulty": "medium", "prep": 20, "cook": 30, "servings": 3,
        "veg": False, "vegan": False,
        "ingredients": [("prawn", 500), ("coconut", 250), ("potato", 300), ("onion", 100), ("tomato", 150), ("oil", 20)],
        "equipment": ["GAS_STOVE"],
        "notes": "Bahian shrimp and cassava puree stew. Afro-Brazilian dish."
    },
    {
        "name": "Brazilian Grilled Cheese (Queijo Coalho)",
        "cuisine": "brazilian", "meals": ["snack"],
        "difficulty": "easy", "prep": 5, "cook": 10, "servings": 3,
        "veg": True, "vegan": False,
        "ingredients": [("cheese", 400), ("honey", 30)],
        "equipment": ["GAS_STOVE"],
        "notes": "Grilled skewered cheese. Beach vendor snack."
    },
    {
        "name": "Pao na Chapa",
        "cuisine": "brazilian", "meals": ["breakfast"],
        "difficulty": "easy", "prep": 5, "cook": 5, "servings": 2,
        "veg": True, "vegan": False,
        "ingredients": [("wheat flour", 200), ("butter", 40)],
        "equipment": ["GAS_STOVE"],
        "notes": "Grilled French bread with butter. Cafe breakfast staple."
    },
    {
        "name": "Brazilian Beef Stew (Cozido)",
        "cuisine": "brazilian", "meals": ["lunch","dinner"],
        "difficulty": "easy", "prep": 15, "cook": 120, "servings": 5,
        "veg": False, "vegan": False,
        "ingredients": [("beef", 800), ("potato", 400), ("carrot", 200), ("cabbage", 200), ("onion", 100), ("pumpkin", 200)],
        "equipment": ["GAS_STOVE"],
        "notes": "Portuguese-origin meat and vegetable boil."
    },
    {
        "name": "Brazilian Collard Greens",
        "cuisine": "brazilian", "meals": ["lunch","dinner"],
        "difficulty": "easy", "prep": 10, "cook": 10, "servings": 4,
        "veg": True, "vegan": False,
        "ingredients": [("spinach", 400), ("garlic", 15), ("oil", 20), ("onion", 40)],
        "equipment": ["GAS_STOVE"],
        "notes": "Couve refogada. Thinly sliced greens sauteed with garlic. Feijoada side."
    },
    {
        "name": "Brazilian Fish Steamed in Banana Leaf",
        "cuisine": "brazilian", "meals": ["dinner"],
        "difficulty": "medium", "prep": 20, "cook": 25, "servings": 3,
        "veg": False, "vegan": False,
        "ingredients": [("fish", 500), ("lemon", 40), ("onion", 80), ("tomato", 150), ("oil", 15)],
        "equipment": ["GAS_STOVE"],
        "notes": "Amazonian technique. Fish wrapped in banana leaves."
    },
    {
        "name": "Brazilian Egg Custard (Pudim)",
        "cuisine": "brazilian", "meals": ["snack"],
        "difficulty": "medium", "prep": 15, "cook": 60, "servings": 6,
        "veg": True, "vegan": False,
        "ingredients": [("egg", 300), ("milk", 500), ("sugar", 120)],
        "equipment": ["OVEN"],
        "notes": "Condensed milk flan. National dessert."
    },
    {
        "name": "Brazilian Fried Cassava",
        "cuisine": "brazilian", "meals": ["snack","lunch"],
        "difficulty": "easy", "prep": 10, "cook": 20, "servings": 3,
        "veg": True, "vegan": True,
        "ingredients": [("potato", 500), ("oil", 40), ("salt", 5)],
        "equipment": ["GAS_STOVE"],
        "notes": "Mandioca frita. Boiled then fried cassava (substituted with potato)."
    },
    {
        "name": "Brazilian Heart of Palm Salad",
        "cuisine": "brazilian", "meals": ["lunch","dinner"],
        "difficulty": "easy", "prep": 15, "cook": 0, "servings": 3,
        "veg": True, "vegan": True,
        "ingredients": [("lettuce", 200), ("tomato", 200), ("onion", 60), ("oil", 20), ("lemon", 20)],
        "equipment": [],
        "notes": "Salada de palmito. Light side salad with heart of palm."
    },
    {
        "name": "Brazilian Pasta with Shrimp",
        "cuisine": "brazilian", "meals": ["lunch","dinner"],
        "difficulty": "easy", "prep": 15, "cook": 20, "servings": 3,
        "veg": False, "vegan": False,
        "ingredients": [("wheat flour", 300), ("prawn", 400), ("tomato", 200), ("garlic", 15), ("oil", 25)],
        "equipment": ["GAS_STOVE"],
        "notes": "Italian-Brazilian fusion. Very popular Sunday lunch."
    },
    {
        "name": "Brazilian Chicken Pie (Empadao)",
        "cuisine": "brazilian", "meals": ["lunch","snack"],
        "difficulty": "hard", "prep": 45, "cook": 45, "servings": 6,
        "veg": False, "vegan": False,
        "ingredients": [("wheat flour", 400), ("chicken", 500), ("onion", 100), ("butter", 100), ("egg", 100)],
        "equipment": ["OVEN"],
        "notes": "Chicken pot pie Brazilian style."
    },
    {
        "name": "Brazilian Vatapa",
        "cuisine": "brazilian", "meals": ["dinner"],
        "difficulty": "medium", "prep": 20, "cook": 40, "servings": 4,
        "veg": False, "vegan": False,
        "ingredients": [("prawn", 400), ("wheat flour", 100), ("peanut", 80), ("coconut", 200), ("onion", 80), ("oil", 25)],
        "equipment": ["GAS_STOVE"],
        "notes": "Afro-Brazilian shrimp and peanut stew. Bahia specialty."
    },
    {
        "name": "Brazilian Corn Cake (Bolo de Milho)",
        "cuisine": "brazilian", "meals": ["breakfast","snack"],
        "difficulty": "easy", "prep": 15, "cook": 45, "servings": 6,
        "veg": True, "vegan": False,
        "ingredients": [("sweet corn", 400), ("egg", 150), ("milk", 200), ("sugar", 100), ("oil", 50), ("wheat flour", 100)],
        "equipment": ["OVEN"],
        "notes": "Fresh corn cake. June festival (Festa Junina) specialty."
    },
    {
        "name": "Caipirinha Chicken Marinade",
        "cuisine": "brazilian", "meals": ["dinner"],
        "difficulty": "easy", "prep": 30, "cook": 20, "servings": 3,
        "veg": False, "vegan": False,
        "ingredients": [("chicken", 500), ("lemon", 60), ("sugar", 20), ("garlic", 15), ("oil", 20)],
        "equipment": ["GAS_STOVE"],
        "notes": "Grilled chicken marinated with cachaca, lime, and sugar."
    },

    # ═════════════════════════════════════════════════════════
    # PERUVIAN CUISINE — 15 recipes
    # ═════════════════════════════════════════════════════════
    {
        "name": "Ceviche Peruano",
        "cuisine": "peruvian", "meals": ["lunch"],
        "difficulty": "medium", "prep": 30, "cook": 0, "servings": 3,
        "veg": False, "vegan": False,
        "ingredients": [("fish", 500), ("lemon", 150), ("onion", 100), ("pepper", 80), ("sweet corn", 150)],
        "equipment": [],
        "notes": "Peru's national dish. Fresh fish cured in lime with aji. Served with sweet potato."
    },
    {
        "name": "Lomo Saltado",
        "cuisine": "peruvian", "meals": ["lunch","dinner"],
        "difficulty": "medium", "prep": 15, "cook": 20, "servings": 3,
        "veg": False, "vegan": False,
        "ingredients": [("beef", 400), ("potato", 400), ("tomato", 200), ("onion", 150), ("pepper", 100), ("oil", 25)],
        "equipment": ["GAS_STOVE"],
        "notes": "Chinese-Peruvian fusion stir-fry. Beef with french fries and rice."
    },
    {
        "name": "Aji de Gallina",
        "cuisine": "peruvian", "meals": ["lunch","dinner"],
        "difficulty": "medium", "prep": 20, "cook": 30, "servings": 4,
        "veg": False, "vegan": False,
        "ingredients": [("chicken", 500), ("wheat flour", 50), ("milk", 300), ("peanut", 50), ("pepper", 80), ("onion", 100), ("potato", 300), ("egg", 100)],
        "equipment": ["GAS_STOVE"],
        "notes": "Creamy chicken in aji amarillo sauce. Lima classic."
    },
    {
        "name": "Papa a la Huancaina",
        "cuisine": "peruvian", "meals": ["lunch"],
        "difficulty": "easy", "prep": 15, "cook": 20, "servings": 3,
        "veg": True, "vegan": False,
        "ingredients": [("potato", 600), ("cheese", 200), ("milk", 150), ("pepper", 80), ("egg", 100), ("oil", 20)],
        "equipment": ["GAS_STOVE"],
        "notes": "Potatoes in spicy cheese sauce. Appetizer or light lunch."
    },
    {
        "name": "Causa Rellena",
        "cuisine": "peruvian", "meals": ["lunch"],
        "difficulty": "medium", "prep": 30, "cook": 20, "servings": 4,
        "veg": False, "vegan": False,
        "ingredients": [("potato", 600), ("chicken", 300), ("egg", 150), ("lemon", 30), ("pepper", 50), ("oil", 20)],
        "equipment": ["GAS_STOVE"],
        "notes": "Layered cold potato dish with chicken or fish filling."
    },
    {
        "name": "Anticuchos",
        "cuisine": "peruvian", "meals": ["dinner","snack"],
        "difficulty": "medium", "prep": 30, "cook": 15, "servings": 3,
        "veg": False, "vegan": False,
        "ingredients": [("beef", 500), ("pepper", 80), ("garlic", 20), ("oil", 20), ("potato", 300)],
        "equipment": ["GAS_STOVE"],
        "notes": "Grilled beef heart skewers (substituted with beef). Street food."
    },
    {
        "name": "Arroz con Pollo Peruano",
        "cuisine": "peruvian", "meals": ["lunch","dinner"],
        "difficulty": "medium", "prep": 15, "cook": 40, "servings": 4,
        "veg": False, "vegan": False,
        "ingredients": [("chicken", 500), ("rice", 400), ("pepper", 100), ("onion", 100), ("pea", 100), ("oil", 20)],
        "equipment": ["GAS_STOVE"],
        "notes": "Green cilantro rice with chicken. Sunday family meal."
    },
    {
        "name": "Peruvian Chicken Soup (Aguadito)",
        "cuisine": "peruvian", "meals": ["breakfast","lunch"],
        "difficulty": "easy", "prep": 15, "cook": 45, "servings": 4,
        "veg": False, "vegan": False,
        "ingredients": [("chicken", 500), ("rice", 150), ("pea", 100), ("carrot", 150), ("potato", 200), ("onion", 80)],
        "equipment": ["GAS_STOVE"],
        "notes": "Green herb chicken soup. Hangover cure and comfort food."
    },
    {
        "name": "Quinoa Peruvian Salad",
        "cuisine": "peruvian", "meals": ["lunch","dinner"],
        "difficulty": "easy", "prep": 15, "cook": 20, "servings": 3,
        "veg": True, "vegan": True,
        "ingredients": [("rice", 200), ("tomato", 150), ("cucumber", 100), ("pepper", 80), ("onion", 60), ("lemon", 30), ("oil", 20)],
        "equipment": ["GAS_STOVE"],
        "notes": "Quinoa salad. Rice as substitute for quinoa."
    },
    {
        "name": "Peruvian Green Rice (Arroz Verde)",
        "cuisine": "peruvian", "meals": ["lunch","dinner"],
        "difficulty": "easy", "prep": 10, "cook": 25, "servings": 4,
        "veg": True, "vegan": True,
        "ingredients": [("rice", 400), ("spinach", 200), ("onion", 80), ("garlic", 15), ("oil", 20)],
        "equipment": ["GAS_STOVE"],
        "notes": "Rice cooked with cilantro and spinach. Side dish."
    },
    {
        "name": "Peruvian Pork Stew (Adobo)",
        "cuisine": "peruvian", "meals": ["lunch","dinner"],
        "difficulty": "medium", "prep": 30, "cook": 60, "servings": 4,
        "veg": False, "vegan": False,
        "ingredients": [("pork", 700), ("onion", 150), ("pepper", 100), ("garlic", 20), ("oil", 25)],
        "equipment": ["GAS_STOVE"],
        "notes": "Arequipa-style pork stew marinated in chicha. Breakfast dish there."
    },
    {
        "name": "Peruvian Sweet Potato Empanadas",
        "cuisine": "peruvian", "meals": ["lunch","snack"],
        "difficulty": "medium", "prep": 30, "cook": 25, "servings": 4,
        "veg": True, "vegan": False,
        "ingredients": [("wheat flour", 300), ("potato", 400), ("onion", 80), ("cheese", 100), ("egg", 50), ("oil", 30)],
        "equipment": ["OVEN"],
        "notes": "Sweet potato empanadas. Peruvian street snack."
    },
    {
        "name": "Peruvian Chicken Rice Bowl",
        "cuisine": "peruvian", "meals": ["lunch","dinner"],
        "difficulty": "easy", "prep": 15, "cook": 25, "servings": 2,
        "veg": False, "vegan": False,
        "ingredients": [("chicken", 400), ("rice", 300), ("black bean", 200), ("tomato", 150), ("onion", 60), ("lemon", 20)],
        "equipment": ["GAS_STOVE"],
        "notes": "Traditional Lima chicken and rice with beans."
    },
    {
        "name": "Peruvian Tiradito",
        "cuisine": "peruvian", "meals": ["lunch"],
        "difficulty": "medium", "prep": 20, "cook": 0, "servings": 3,
        "veg": False, "vegan": False,
        "ingredients": [("fish", 400), ("lemon", 80), ("pepper", 50), ("oil", 15), ("onion", 40)],
        "equipment": [],
        "notes": "Japanese-Peruvian fusion. Thinly sliced raw fish with aji sauce."
    },
    {
        "name": "Peruvian Stuffed Peppers (Rocoto Relleno)",
        "cuisine": "peruvian", "meals": ["dinner"],
        "difficulty": "hard", "prep": 30, "cook": 45, "servings": 3,
        "veg": False, "vegan": False,
        "ingredients": [("pepper", 400), ("beef", 300), ("potato", 200), ("cheese", 100), ("egg", 100), ("onion", 80), ("oil", 20)],
        "equipment": ["OVEN"],
        "notes": "Arequipa specialty. Very spicy stuffed red peppers."
    },

    # ═════════════════════════════════════════════════════════
    # COLOMBIAN/VENEZUELAN — 10 recipes
    # ═════════════════════════════════════════════════════════
    {
        "name": "Arepas con Queso",
        "cuisine": "colombian", "meals": ["breakfast","lunch","snack"],
        "difficulty": "easy", "prep": 15, "cook": 15, "servings": 3,
        "veg": True, "vegan": False,
        "ingredients": [("rice flour", 300), ("cheese", 200), ("butter", 30)],
        "equipment": ["GAS_STOVE"],
        "notes": "Corn cakes stuffed with cheese. Colombian/Venezuelan staple."
    },
    {
        "name": "Bandeja Paisa",
        "cuisine": "colombian", "meals": ["lunch","dinner"],
        "difficulty": "medium", "prep": 20, "cook": 45, "servings": 2,
        "veg": False, "vegan": False,
        "ingredients": [("beef", 300), ("pork", 150), ("black bean", 250), ("rice", 300), ("egg", 100), ("banana", 150)],
        "equipment": ["GAS_STOVE"],
        "notes": "Colombia's most famous dish. Massive platter of beans, rice, meat, plantain, egg."
    },
    {
        "name": "Ajiaco (Colombian Chicken Soup)",
        "cuisine": "colombian", "meals": ["lunch","dinner"],
        "difficulty": "medium", "prep": 20, "cook": 60, "servings": 4,
        "veg": False, "vegan": False,
        "ingredients": [("chicken", 500), ("potato", 600), ("sweet corn", 300), ("onion", 80)],
        "equipment": ["GAS_STOVE"],
        "notes": "Bogota soup with three potato varieties and corn."
    },
    {
        "name": "Sancocho",
        "cuisine": "colombian", "meals": ["lunch","dinner"],
        "difficulty": "medium", "prep": 20, "cook": 90, "servings": 5,
        "veg": False, "vegan": False,
        "ingredients": [("chicken", 600), ("potato", 400), ("banana", 200), ("carrot", 200), ("sweet corn", 200), ("onion", 100)],
        "equipment": ["GAS_STOVE"],
        "notes": "Latin American hearty stew. Variations across Colombia, Venezuela, DR."
    },
    {
        "name": "Colombian Empanadas",
        "cuisine": "colombian", "meals": ["lunch","snack"],
        "difficulty": "medium", "prep": 30, "cook": 20, "servings": 4,
        "veg": False, "vegan": False,
        "ingredients": [("rice flour", 300), ("beef", 300), ("potato", 200), ("onion", 80), ("oil", 40)],
        "equipment": ["GAS_STOVE"],
        "notes": "Fried corn flour empanadas with beef and potato."
    },
    {
        "name": "Venezuelan Pabellon Criollo",
        "cuisine": "colombian", "meals": ["lunch","dinner"],
        "difficulty": "medium", "prep": 20, "cook": 120, "servings": 4,
        "veg": False, "vegan": False,
        "ingredients": [("beef", 500), ("black bean", 300), ("rice", 400), ("banana", 200), ("onion", 100), ("oil", 25)],
        "equipment": ["GAS_STOVE"],
        "notes": "Venezuela's national dish. Shredded beef, beans, rice, fried plantain."
    },
    {
        "name": "Colombian Chicken Stew (Pollo Sudado)",
        "cuisine": "colombian", "meals": ["lunch","dinner"],
        "difficulty": "easy", "prep": 15, "cook": 40, "servings": 4,
        "veg": False, "vegan": False,
        "ingredients": [("chicken", 600), ("potato", 400), ("carrot", 200), ("tomato", 200), ("onion", 100), ("oil", 20)],
        "equipment": ["GAS_STOVE"],
        "notes": "Steamed chicken with vegetables in tomato sauce. Weekday dinner."
    },
    {
        "name": "Venezuelan Cachapas",
        "cuisine": "colombian", "meals": ["breakfast","lunch","dinner"],
        "difficulty": "easy", "prep": 10, "cook": 15, "servings": 3,
        "veg": True, "vegan": False,
        "ingredients": [("sweet corn", 400), ("cheese", 200), ("milk", 100), ("egg", 100), ("butter", 30)],
        "equipment": ["GAS_STOVE"],
        "notes": "Sweet fresh corn pancakes stuffed with cheese."
    },
    {
        "name": "Colombian Rice with Coconut",
        "cuisine": "colombian", "meals": ["lunch","dinner"],
        "difficulty": "easy", "prep": 10, "cook": 30, "servings": 4,
        "veg": True, "vegan": True,
        "ingredients": [("rice", 400), ("coconut", 200), ("sugar", 20), ("onion", 50)],
        "equipment": ["GAS_STOVE"],
        "notes": "Caribbean Colombia coconut rice. Side for fish dishes."
    },
    {
        "name": "Venezuelan Arepa Reina Pepiada",
        "cuisine": "colombian", "meals": ["breakfast","lunch"],
        "difficulty": "easy", "prep": 15, "cook": 15, "servings": 2,
        "veg": False, "vegan": False,
        "ingredients": [("rice flour", 250), ("chicken", 300), ("onion", 60), ("lemon", 20), ("oil", 15)],
        "equipment": ["GAS_STOVE"],
        "notes": "Corn arepas stuffed with chicken and avocado salad."
    },

    # ═════════════════════════════════════════════════════════
    # ARGENTINE — 10 recipes
    # ═════════════════════════════════════════════════════════
    {
        "name": "Argentine Asado (Grilled Beef)",
        "cuisine": "latin_american", "meals": ["lunch","dinner"],
        "difficulty": "easy", "prep": 15, "cook": 45, "servings": 5,
        "veg": False, "vegan": False,
        "ingredients": [("beef", 1000), ("salt", 15), ("oil", 15)],
        "equipment": ["GAS_STOVE"],
        "notes": "Argentine BBQ. The heart of Argentine cuisine and culture."
    },
    {
        "name": "Argentine Empanadas",
        "cuisine": "latin_american", "meals": ["lunch","snack"],
        "difficulty": "medium", "prep": 45, "cook": 25, "servings": 4,
        "veg": False, "vegan": False,
        "ingredients": [("wheat flour", 400), ("beef", 400), ("onion", 200), ("egg", 100), ("butter", 100)],
        "equipment": ["OVEN"],
        "notes": "Argentine beef empanadas. Each province has its own style."
    },
    {
        "name": "Milanesa",
        "cuisine": "latin_american", "meals": ["lunch","dinner"],
        "difficulty": "easy", "prep": 15, "cook": 15, "servings": 3,
        "veg": False, "vegan": False,
        "ingredients": [("beef", 500), ("wheat flour", 100), ("egg", 100), ("oil", 40)],
        "equipment": ["GAS_STOVE"],
        "notes": "Breaded beef cutlet. Italian-Argentine everyday dinner."
    },
    {
        "name": "Choripan",
        "cuisine": "latin_american", "meals": ["lunch","snack"],
        "difficulty": "easy", "prep": 5, "cook": 15, "servings": 2,
        "veg": False, "vegan": False,
        "ingredients": [("pork", 300), ("wheat flour", 200), ("onion", 60), ("tomato", 100)],
        "equipment": ["GAS_STOVE"],
        "notes": "Chorizo sandwich with chimichurri. Street food and asado starter."
    },
    {
        "name": "Argentine Chimichurri Sauce",
        "cuisine": "latin_american", "meals": ["lunch","dinner"],
        "difficulty": "easy", "prep": 10, "cook": 0, "servings": 6,
        "veg": True, "vegan": True,
        "ingredients": [("garlic", 20), ("onion", 40), ("oil", 80), ("lemon", 20)],
        "equipment": [],
        "notes": "Parsley-garlic oil sauce. Essential asado condiment."
    },
    {
        "name": "Argentine Provoleta",
        "cuisine": "latin_american", "meals": ["snack","dinner"],
        "difficulty": "easy", "prep": 5, "cook": 10, "servings": 3,
        "veg": True, "vegan": False,
        "ingredients": [("cheese", 400), ("oil", 10)],
        "equipment": ["GAS_STOVE"],
        "notes": "Grilled cheese round. Appetizer at asado."
    },
    {
        "name": "Argentine Locro",
        "cuisine": "latin_american", "meals": ["lunch","dinner"],
        "difficulty": "medium", "prep": 20, "cook": 120, "servings": 5,
        "veg": False, "vegan": False,
        "ingredients": [("beef", 400), ("pork", 200), ("sweet corn", 400), ("pumpkin", 300), ("black bean", 200), ("onion", 100)],
        "equipment": ["GAS_STOVE"],
        "notes": "Thick stew for Argentine national day. Indigenous origin."
    },
    {
        "name": "Argentine Carbonada",
        "cuisine": "latin_american", "meals": ["lunch","dinner"],
        "difficulty": "medium", "prep": 20, "cook": 60, "servings": 5,
        "veg": False, "vegan": False,
        "ingredients": [("beef", 500), ("pumpkin", 400), ("sweet corn", 200), ("potato", 300), ("pepper", 100), ("onion", 100)],
        "equipment": ["GAS_STOVE"],
        "notes": "Beef stew in pumpkin shell. Pampas specialty."
    },
    {
        "name": "Argentine Dulce de Leche",
        "cuisine": "latin_american", "meals": ["snack"],
        "difficulty": "easy", "prep": 5, "cook": 120, "servings": 6,
        "veg": True, "vegan": False,
        "ingredients": [("milk", 1000), ("sugar", 300)],
        "equipment": ["GAS_STOVE"],
        "notes": "Caramelized milk. Argentine national sweet, used in many desserts."
    },
    {
        "name": "Argentine Pasta with Tuco",
        "cuisine": "latin_american", "meals": ["lunch","dinner"],
        "difficulty": "easy", "prep": 15, "cook": 25, "servings": 3,
        "veg": False, "vegan": False,
        "ingredients": [("wheat flour", 300), ("beef", 300), ("tomato", 300), ("onion", 80), ("oil", 20)],
        "equipment": ["GAS_STOVE"],
        "notes": "Italian-Argentine pasta with meat sauce. Sunday family meal."
    },

    # ═════════════════════════════════════════════════════════
    # CARIBBEAN — 10 recipes
    # ═════════════════════════════════════════════════════════
    {
        "name": "Jamaican Jerk Chicken",
        "cuisine": "caribbean", "meals": ["lunch","dinner"],
        "difficulty": "medium", "prep": 30, "cook": 30, "servings": 4,
        "veg": False, "vegan": False,
        "ingredients": [("chicken", 700), ("onion", 100), ("pepper", 80), ("ginger", 15), ("garlic", 20), ("oil", 25)],
        "equipment": ["GAS_STOVE"],
        "notes": "Jamaica's iconic grilled spiced chicken."
    },
    {
        "name": "Caribbean Rice and Peas",
        "cuisine": "caribbean", "meals": ["lunch","dinner"],
        "difficulty": "easy", "prep": 10, "cook": 30, "servings": 4,
        "veg": True, "vegan": True,
        "ingredients": [("rice", 400), ("black bean", 300), ("coconut", 200), ("onion", 60), ("garlic", 10)],
        "equipment": ["GAS_STOVE"],
        "notes": "Jamaican staple side. Rice cooked with red kidney beans and coconut milk."
    },
    {
        "name": "Cuban Ropa Vieja",
        "cuisine": "caribbean", "meals": ["lunch","dinner"],
        "difficulty": "medium", "prep": 20, "cook": 120, "servings": 4,
        "veg": False, "vegan": False,
        "ingredients": [("beef", 700), ("tomato", 300), ("pepper", 200), ("onion", 150), ("garlic", 15), ("oil", 25)],
        "equipment": ["GAS_STOVE"],
        "notes": "Cuba's national dish. Shredded beef in tomato sauce with peppers."
    },
    {
        "name": "Cuban Sandwich",
        "cuisine": "caribbean", "meals": ["lunch","dinner"],
        "difficulty": "easy", "prep": 10, "cook": 10, "servings": 2,
        "veg": False, "vegan": False,
        "ingredients": [("wheat flour", 200), ("pork", 200), ("cheese", 100), ("butter", 20)],
        "equipment": ["GAS_STOVE"],
        "notes": "Pressed sandwich with pork, ham, cheese, and pickles."
    },
    {
        "name": "Cuban Black Beans and Rice (Moros y Cristianos)",
        "cuisine": "caribbean", "meals": ["lunch","dinner"],
        "difficulty": "easy", "prep": 10, "cook": 30, "servings": 4,
        "veg": True, "vegan": True,
        "ingredients": [("rice", 400), ("black bean", 300), ("onion", 80), ("pepper", 80), ("garlic", 15), ("oil", 20)],
        "equipment": ["GAS_STOVE"],
        "notes": "Cuban national side dish. Rice and black beans cooked together."
    },
    {
        "name": "Puerto Rican Mofongo",
        "cuisine": "caribbean", "meals": ["lunch","dinner"],
        "difficulty": "medium", "prep": 15, "cook": 25, "servings": 3,
        "veg": False, "vegan": False,
        "ingredients": [("banana", 500), ("pork", 200), ("garlic", 20), ("oil", 30)],
        "equipment": ["GAS_STOVE"],
        "notes": "Mashed fried plantains with pork cracklings and garlic."
    },
    {
        "name": "Caribbean Curry Goat",
        "cuisine": "caribbean", "meals": ["lunch","dinner"],
        "difficulty": "medium", "prep": 20, "cook": 90, "servings": 4,
        "veg": False, "vegan": False,
        "ingredients": [("mutton", 700), ("potato", 300), ("onion", 100), ("garlic", 15), ("oil", 25)],
        "equipment": ["GAS_STOVE"],
        "notes": "Jamaican curry with goat. Indian-influenced by indentured laborers."
    },
    {
        "name": "Jamaican Ackee and Saltfish",
        "cuisine": "caribbean", "meals": ["breakfast"],
        "difficulty": "medium", "prep": 15, "cook": 20, "servings": 3,
        "veg": False, "vegan": False,
        "ingredients": [("fish", 300), ("tomato", 200), ("pepper", 100), ("onion", 100), ("oil", 20)],
        "equipment": ["GAS_STOVE"],
        "notes": "Jamaica's national breakfast. Ackee fruit with salt cod."
    },
    {
        "name": "Dominican Mangu",
        "cuisine": "caribbean", "meals": ["breakfast"],
        "difficulty": "easy", "prep": 10, "cook": 20, "servings": 2,
        "veg": True, "vegan": False,
        "ingredients": [("banana", 500), ("egg", 100), ("cheese", 80), ("onion", 60), ("oil", 15)],
        "equipment": ["GAS_STOVE"],
        "notes": "Mashed green plantains. Traditional Dominican breakfast (Los Tres Golpes)."
    },
    {
        "name": "Trinidadian Doubles",
        "cuisine": "caribbean", "meals": ["breakfast","snack"],
        "difficulty": "medium", "prep": 30, "cook": 20, "servings": 3,
        "veg": True, "vegan": True,
        "ingredients": [("wheat flour", 250), ("chickpea", 300), ("onion", 80), ("oil", 30), ("garlic", 10)],
        "equipment": ["GAS_STOVE"],
        "notes": "Street food flatbread with chickpea curry. Indian-Caribbean."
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

    new_recipes = [r for r in LATIN_AMERICAN_RECIPES if r["name"] not in existing_names]
    print(f"  New to insert: {len(new_recipes)} / {len(LATIN_AMERICAN_RECIPES)}")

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
    print("  VITAE — Latin American Recipe Expansion")
    print("="*55 + "\n")
    seed()
    print("\n  Latin American seeding complete.\n")
