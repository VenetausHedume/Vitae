import os, sys, re, requests
from dotenv import load_dotenv
sys.path.insert(0, 'scripts')
from ingredient_map import INGREDIENT_FOOD_IDS
load_dotenv()
h = {"apikey": os.getenv("SUPABASE_SERVICE_KEY"),
     "Authorization": "Bearer " + os.getenv("SUPABASE_SERVICE_KEY")}
url = os.getenv("SUPABASE_URL")

# Parse ALL 5 seed files (including the original)
SEED_FILES = [
    "scripts/seed_regional_recipes.py",
    "scripts/seed_east_asian_recipes.py",
    "scripts/seed_southeast_asian_recipes.py",
    "scripts/seed_latin_american_recipes.py",
    "scripts/seed_african_me_recipes.py",
]
def parse(path):
    with open(path, encoding="utf-8") as f: content = f.read()
    out = []
    pat = r'\{\s*"name"\s*:\s*"([^"]+)"[^{]*?"ingredients"\s*:\s*\[([^\]]+)\]'
    for m in re.finditer(pat, content, re.DOTALL):
        ings = [(im.group(1).strip().lower(), float(im.group(2))) 
                for im in re.finditer(r'\(\s*"([^"]+)"\s*,\s*(\d+(?:\.\d+)?)\s*\)', m.group(2))]
        out.append((m.group(1), ings))
    return out

all_recipes = []
for f in SEED_FILES:
    p = parse(f)
    print(f"  {f}: {len(p)}")
    all_recipes.extend(p)

# Map names -> IDs
name_to_id = {}
offset = 0
while True:
    r = requests.get(url + f"/rest/v1/recipes?source_id=eq.10&select=id,name&limit=500&offset={offset}", headers=h)
    batch = r.json()
    if not batch: break
    for rec in batch: name_to_id[rec["name"]] = rec["id"]
    if len(batch) < 500: break
    offset += 500
print(f"DB regional recipes: {len(name_to_id)}")

# Generate SQL
rows = []
unmapped = set()
for name, ings in all_recipes:
    if name not in name_to_id: continue
    rid = name_to_id[name]
    for ing, qty in ings:
        fid = INGREDIENT_FOOD_IDS.get(ing) or INGREDIENT_FOOD_IDS.get(ing.rstrip("s")) or INGREDIENT_FOOD_IDS.get(ing+"s")
        if fid: rows.append((rid, fid, qty))
        else: unmapped.add(ing)

print(f"Total ingredient rows: {len(rows)}")
print(f"Unmapped ingredients: {len(unmapped)}: {sorted(unmapped)}")

# Write SQL
with open("scripts/full_regional_ingredients.sql", "w", encoding="utf-8") as f:
    f.write("-- Clear old + insert fresh ingredients for all regional recipes\n")
    f.write("DELETE FROM recipe_ingredients WHERE recipe_id IN (SELECT id FROM recipes WHERE source_id = 10);\n\n")
    for i in range(0, len(rows), 500):
        batch = rows[i:i+500]
        f.write("INSERT INTO recipe_ingredients (recipe_id, food_id, quantity_g) VALUES\n")
        f.write(",\n".join(f"  ({r}, {fid}, {q})" for r, fid, q in batch))
        f.write("\nON CONFLICT DO NOTHING;\n\n")
print("Saved: scripts/full_regional_ingredients.sql")
