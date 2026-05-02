"""
VITAE — Generate SQL for INDB Recipe Ingredients
=================================================
Instead of using the REST API (which drops connections),
this generates a .sql file you paste into Supabase SQL Editor.
Runs server-side — no rate limits, no connection issues.

Step 1: Run this script → generates indb_ingredients.sql
Step 2: Open Supabase SQL Editor
Step 3: Paste the SQL and click Run
"""
import os, json, re, requests, time, openpyxl
from dotenv import load_dotenv
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

load_dotenv()
URL  = os.getenv("SUPABASE_URL")
KEY  = os.getenv("SUPABASE_SERVICE_KEY")

session = requests.Session()
retries = Retry(total=5, backoff_factor=2, status_forcelist=[502, 503, 504])
session.mount("https://", HTTPAdapter(max_retries=retries, pool_connections=1, pool_maxsize=1))
HDRS_GET = {"apikey": KEY, "Authorization": f"Bearer {KEY}"}


def api_get(path):
    for attempt in range(5):
        try:
            r = session.get(f"{URL}/rest/v1/{path}", headers=HDRS_GET, timeout=30)
            return r
        except Exception:
            time.sleep(3 * (attempt + 1))
    return None


NOS_WEIGHTS = {
    "egg": 50, "onion": 150, "tomato": 120, "potato": 150,
    "garlic": 5, "clove": 3, "chilli": 5, "chili": 5,
    "banana": 120, "apple": 180, "lemon": 60, "lime": 45,
    "orange": 130, "carrot": 80, "capsicum": 150, "pepper": 150,
    "bay leaf": 1, "bay": 1, "cardamom": 1, "cinnamon": 3,
    "cloves": 1, "bread": 30, "biscuit": 10, "wafer": 5,
    "cherry": 8, "date": 8, "olive": 5, "bun": 60,
    "sausage": 60, "drumstick": 100, "wing": 40,
    "spring onion": 15, "shallot": 30, "ginger": 10,
    "coconut": 400, "mango": 200, "pear": 170, "kiwi": 75,
    "cucumber": 200, "beetroot": 100, "turnip": 120,
    "broccoli": 150, "cauliflower": 600,
}

CUP_WEIGHTS = {
    "flour": 125, "rice": 185, "sugar": 200, "milk": 245,
    "water": 240, "oil": 220, "butter": 227, "cream": 240,
    "yogurt": 245, "oat": 80, "cocoa": 85, "coconut": 80,
    "bean": 180, "lentil": 190, "chickpea": 160, "pea": 145,
    "nut": 140, "almond": 140, "peanut": 145, "seed": 140,
    "cheese": 115, "bread": 120, "honey": 340, "default": 240,
}


def get_nos_weight(name):
    n = name.lower()
    for kw, w in NOS_WEIGHTS.items():
        if kw in n:
            return w
    return 50


def get_cup_weight(name):
    n = name.lower()
    for kw, w in CUP_WEIGHTS.items():
        if kw in n:
            return w
    return 240


def convert_to_grams(amount_str, unit_str, ingredient_name):
    try:
        amount = float(str(amount_str).strip().replace(",", ""))
    except (ValueError, TypeError):
        nums = re.findall(r"[\d.]+", str(amount_str or ""))
        amount = float(nums[0]) if nums else 0
        if amount == 0:
            return 10.0

    unit = str(unit_str or "").strip().lower()

    if unit in ("g", "gm", "gms", "gram", "grams"):
        return round(amount, 1)
    elif "ml" in unit:
        factor = 0.92 if "oil" in ingredient_name.lower() else 1.0
        return round(amount * factor, 1)
    elif "tsp" in unit:
        return round(amount * 5, 1)
    elif "tbsp" in unit:
        return round(amount * 15, 1)
    elif unit in ("cups", "cup"):
        return round(amount * get_cup_weight(ingredient_name), 1)
    elif unit in ("nos", "no", "no.", "number", "numbers", "pieces", "piece"):
        return round(amount * get_nos_weight(ingredient_name), 1)
    elif "slice" in unit:
        return round(amount * 30, 1)
    elif "sprig" in unit:
        return round(amount * 2, 1)
    elif unit == "circular":
        return round(amount * 20, 1)
    elif "cube" in unit:
        return round(amount * 10, 1)
    elif "bottle" in unit:
        return round(amount * 500, 1)
    elif unit == "":
        return round(amount, 1) if amount > 20 else round(amount * get_nos_weight(ingredient_name), 1)
    else:
        return round(amount * 10, 1)


def main():
    print("=" * 60)
    print("  VITAE — Generate INDB Ingredients SQL")
    print("=" * 60)

    # Load mapping
    with open("scripts/indb_complete_map.json") as f:
        code_to_food_id = {k: int(v) for k, v in json.load(f).items()}
    print(f"  Loaded mapping: {len(code_to_food_id)} codes")

    # Fetch recipes from DB
    print("  Fetching recipes...")
    all_recipes = []
    offset = 0
    while True:
        r = api_get(f"recipes?select=id,name&limit=500&offset={offset}")
        if r is None or r.status_code != 200:
            break
        batch = r.json()
        if not batch:
            break
        all_recipes.extend(batch)
        offset += 500
        time.sleep(1)

    print(f"  Recipes in DB: {len(all_recipes)}")
    recipe_name_to_id = {rec["name"].lower().strip(): rec["id"] for rec in all_recipes}

    # INDB recipe code -> DB id
    wb_names = openpyxl.load_workbook("data-sources/indb/recipes_names.xlsx", read_only=True)
    name_rows = list(wb_names.active.iter_rows(values_only=True))[1:]
    recipe_code_to_id = {}
    for row in name_rows:
        code = str(row[1] or "").strip()
        name = str(row[3] or "").strip().lower()
        if code and name and name in recipe_name_to_id:
            recipe_code_to_id[code] = recipe_name_to_id[name]
    print(f"  Matched recipe codes: {len(recipe_code_to_id)}")

    # Load ingredients
    wb = openpyxl.load_workbook("data-sources/indb/recipes.xlsx", read_only=True)
    data = list(wb.active.iter_rows(values_only=True))[1:]
    print(f"  Ingredient rows: {len(data)}")

    # Process
    values = []
    skip_r = 0
    skip_f = 0

    for row in data:
        recipe_code = str(row[1] or "").strip()
        ingr_name = str(row[4] or "").strip()
        amount = row[5]
        unit = str(row[6] or "").strip()
        food_code = str(row[9] or "").strip()

        recipe_id = recipe_code_to_id.get(recipe_code)
        if not recipe_id:
            skip_r += 1
            continue

        food_id = code_to_food_id.get(food_code)
        if not food_id:
            skip_f += 1
            continue

        grams = convert_to_grams(amount, unit, ingr_name)
        is_opt = "(to taste)" in unit.lower() or "(optional)" in ingr_name.lower()

        values.append(f"({recipe_id}, {food_id}, {grams}, {str(is_opt).lower()})")

    print(f"\n  Records: {len(values)}")
    print(f"  Skipped (no recipe): {skip_r}")
    print(f"  Skipped (no food): {skip_f}")

    # Generate SQL file — split into chunks of 500 to avoid SQL statement size limits
    sql_path = "database/indb_ingredients.sql"
    with open(sql_path, "w") as f:
        f.write("-- VITAE: INDB Recipe Ingredients\n")
        f.write("-- Auto-generated. Run in Supabase SQL Editor.\n")
        f.write("-- First clear any partial data from failed API imports:\n")
        f.write("DELETE FROM recipe_ingredients WHERE recipe_id IN (\n")
        f.write("  SELECT id FROM recipes WHERE source_food_id IS NOT NULL\n")
        f.write(");\n\n")

        chunk_size = 500
        for i in range(0, len(values), chunk_size):
            chunk = values[i:i+chunk_size]
            f.write(f"-- Chunk {i//chunk_size + 1}\n")
            f.write("INSERT INTO recipe_ingredients (recipe_id, food_id, quantity_g, is_optional) VALUES\n")
            f.write(",\n".join(chunk))
            f.write("\nON CONFLICT DO NOTHING;\n\n")

    file_size = os.path.getsize(sql_path)
    print(f"\n  SQL file: {sql_path}")
    print(f"  File size: {file_size // 1024} KB")
    print(f"  Chunks: {(len(values) + chunk_size - 1) // chunk_size}")
    print(f"\n  Next steps:")
    print(f"  1. Open Supabase SQL Editor")
    print(f"  2. Paste contents of {sql_path}")
    print(f"  3. Click Run")
    print(f"  4. Should see 'Success' — all {len(values)} rows inserted")


if __name__ == "__main__":
    main()
