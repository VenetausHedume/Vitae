import os, requests, re
from dotenv import load_dotenv
load_dotenv()

with open("scripts/seed_east_asian_recipes.py", encoding="utf-8") as f:
    content = f.read()
# Find Tofu Dengaku block
m = re.search(r'"name":\s*"Tofu Dengaku[^}]+?"ingredients":\s*\[([^\]]+)\]', content, re.DOTALL)
if m:
    print("FROM SEED FILE:")
    print("  Tofu Dengaku ingredients:", m.group(1).strip())

print("\nFROM INGREDIENT_MAP:")
import sys
sys.path.insert(0, "scripts")
from ingredient_map import INGREDIENT_FOOD_IDS
for ing in ["tofu", "oil", "onion"]:
    print(f"  {ing} -> food_id {INGREDIENT_FOOD_IDS.get(ing)}")
