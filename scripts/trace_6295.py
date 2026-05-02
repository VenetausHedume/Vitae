import os, requests
from dotenv import load_dotenv
load_dotenv()
h = {"apikey": os.getenv("SUPABASE_SERVICE_KEY"),
     "Authorization": "Bearer " + os.getenv("SUPABASE_SERVICE_KEY")}
url = os.getenv("SUPABASE_URL")

# Raw check on recipe_ingredients for recipe_id 6295
r = requests.get(url + "/rest/v1/recipe_ingredients?recipe_id=eq.6295&select=*", headers=h)
print("All recipe_ingredients rows for recipe_id 6295 (Tofu Dengaku):")
for row in r.json():
    print(f"  {row}")

# Also check if id 6295 in our SQL file at all
import re
with open("scripts/fix_regional_ingredients.sql", encoding="utf-8") as f:
    sql = f.read()
# Look for (6295, or (6295 anywhere
matches = re.findall(r'\(6295,\s*(\d+),\s*([\d.]+)\)', sql)
print(f"\nIn SQL file, (6295, food_id, qty) entries: {len(matches)}")
for fid, q in matches[:10]:
    print(f"  recipe_id=6295 food_id={fid} qty={q}")
