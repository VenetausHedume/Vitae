"""
Generate SQL to fix missing recipe_ingredients for the 397 regional recipes.
"""
import os, sys, re, requests
from dotenv import load_dotenv
sys.path.insert(0, 'scripts')
from ingredient_map import INGREDIENT_FOOD_IDS

load_dotenv()
h = {"apikey": os.getenv("SUPABASE_SERVICE_KEY"),
     "Authorization": "Bearer " + os.getenv("SUPABASE_SERVICE_KEY")}
url = os.getenv("SUPABASE_URL")

# Step 1: Parse all 4 seed files - extract (name, ingredients) pairs
SEED_FILES = [
    "scripts/seed_east_asian_recipes.py",
    "scripts/seed_southeast_asian_recipes.py",
    "scripts/seed_latin_american_recipes.py",
    "scripts/seed_african_me_recipes.py",
]

def parse_seed_file(path):
    """Extract list of (recipe_name, [(ingredient, qty), ...]) from a seed file."""
    with open(path, encoding="utf-8") as f:
        content = f.read()
    results = []
    # Match recipe dicts: {"name": "...", ..., "ingredients": [...], ...}
    pattern = r'\{\s*"name"\s*:\s*"([^"]+)"[^{]*?"ingredients"\s*:\s*\[([^\]]+)\]'
    for m in re.finditer(pattern, content, re.DOTALL):
        name = m.group(1)
        ing_block = m.group(2)
        ings = []
        for im in re.finditer(r'\(\s*"([^"]+)"\s*,\s*(\d+(?:\.\d+)?)\s*\)', ing_block):
            ings.append((im.group(1).strip().lower(), float(im.group(2))))
        results.append((name, ings))
    return results

all_recipes = []
for f in SEED_FILES:
    parsed = parse_seed_file(f)
    print(f"  {f}: {len(parsed)} recipes parsed")
    all_recipes.extend(parsed)
print(f"\nTotal parsed: {len(all_recipes)}")

# Step 2: Fetch existing regional recipes from DB (name -> id)
print("\nFetching existing regional recipe IDs from DB...")
name_to_id = {}
offset = 0
while True:
    r = requests.get(url + f"/rest/v1/recipes?source_id=eq.10&select=id,name&limit=500&offset={offset}", headers=h)
    batch = r.json()
    if not batch: break
    for rec in batch:
        name_to_id[rec["name"]] = rec["id"]
    if len(batch) < 500: break
    offset += 500
print(f"  {len(name_to_id)} regional recipes in DB")

# Step 3: Get recipe_ids that currently have NO ingredients
print("\nIdentifying recipes without ingredients...")
missing = []
for name, ings in all_recipes:
    if name in name_to_id:
        rid = name_to_id[name]
        r = requests.get(url + f"/rest/v1/recipe_ingredients?recipe_id=eq.{rid}&select=food_id&limit=1", headers=h)
        if not r.json():
            missing.append((rid, name, ings))
print(f"  {len(missing)} recipes need ingredient inserts")

# Step 4: Generate SQL INSERT statements
print("\nGenerating SQL...")
unmapped_ings = set()
rows_to_insert = []

for rid, name, ings in missing:
    for ing_name, qty in ings:
        # Try exact match first
        fid = INGREDIENT_FOOD_IDS.get(ing_name)
        if not fid:
            # Try singular/plural variations
            for variant in [ing_name.rstrip("s"), ing_name + "s"]:
                fid = INGREDIENT_FOOD_IDS.get(variant)
                if fid: break
        if fid:
            rows_to_insert.append((rid, fid, qty))
        else:
            unmapped_ings.add(ing_name)

print(f"  {len(rows_to_insert)} ingredient rows to insert")
print(f"  {len(unmapped_ings)} unique ingredient names had no mapping:")
for ing in sorted(unmapped_ings):
    print(f"    - '{ing}'")

# Step 5: Write SQL file
with open("scripts/fix_regional_ingredients.sql", "w", encoding="utf-8") as f:
    f.write("-- Auto-generated: insert missing recipe_ingredients for regional recipes\n")
    f.write(f"-- Total rows: {len(rows_to_insert)}\n\n")
    # Insert in batches of 500 per statement
    batch_size = 500
    for i in range(0, len(rows_to_insert), batch_size):
        batch = rows_to_insert[i:i+batch_size]
        f.write("INSERT INTO recipe_ingredients (recipe_id, food_id, quantity_g) VALUES\n")
        vals = [f"  ({r}, {fid}, {q})" for r, fid, q in batch]
        f.write(",\n".join(vals))
        f.write("\nON CONFLICT DO NOTHING;\n\n")

print(f"\nSQL written to: scripts/fix_regional_ingredients.sql")
print("Paste this file into Supabase SQL Editor to execute.")
