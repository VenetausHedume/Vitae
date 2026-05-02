import os, sys, re, requests
from dotenv import load_dotenv
sys.path.insert(0, 'scripts')
from ingredient_map import INGREDIENT_FOOD_IDS
load_dotenv()

# Parse all 5 seed files for ingredient names
SEED_FILES = [
    "scripts/seed_regional_recipes.py",
    "scripts/seed_east_asian_recipes.py",
    "scripts/seed_southeast_asian_recipes.py",
    "scripts/seed_latin_american_recipes.py",
    "scripts/seed_african_me_recipes.py",
]

all_ingredients = set()
for path in SEED_FILES:
    with open(path, encoding="utf-8") as f:
        content = f.read()
    for m in re.finditer(r'\(\s*"([^"]+)"\s*,\s*\d', content):
        all_ingredients.add(m.group(1).strip().lower())

print(f"Unique ingredients across all recipes: {len(all_ingredients)}")
print(f"Ingredients in our map: {len(INGREDIENT_FOOD_IDS)}")

mapped = set(INGREDIENT_FOOD_IDS.keys())
missing = all_ingredients - mapped
extra = mapped - all_ingredients

print(f"\nMISSING from map ({len(missing)}):")
for m in sorted(missing):
    print(f"  - {m}")

print(f"\nIn map but not in recipes ({len(extra)}):")
for e in sorted(extra):
    print(f"  + {e}")
