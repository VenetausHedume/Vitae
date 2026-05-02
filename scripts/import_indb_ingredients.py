"""
VITAE — Import INDB Recipe Ingredients (rate-limited version)
==============================================================
Batch size: 30 rows. 2-second delay between batches.
Checks existing records first to enable resume if interrupted.
"""
import os, json, time, re, requests, openpyxl
from dotenv import load_dotenv
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

load_dotenv()
URL  = os.getenv("SUPABASE_URL")
KEY  = os.getenv("SUPABASE_SERVICE_KEY")
BATCH = 30
DELAY = 2  # seconds between batches

session = requests.Session()
retries = Retry(total=5, backoff_factor=2, status_forcelist=[502, 503, 504])
session.mount("https://", HTTPAdapter(max_retries=retries, pool_connections=1, pool_maxsize=1))

HDRS = {
    "apikey": KEY,
    "Authorization": f"Bearer {KEY}",
    "Content-Type": "application/json",
    "Prefer": "return=representation",
}
HDRS_GET = {"apikey": KEY, "Authorization": f"Bearer {KEY}"}


def api_get(path):
    for attempt in range(5):
        try:
            r = session.get(f"{URL}/rest/v1/{path}", headers=HDRS_GET, timeout=30)
            return r
        except Exception:
            wait = 3 * (attempt + 1)
            print(f"    GET retry {attempt+1}, waiting {wait}s...")
            time.sleep(wait)
    return None


def api_post(path, data):
    for attempt in range(5):
        try:
            r = session.post(f"{URL}/rest/v1/{path}", headers=HDRS, json=data, timeout=30)
            return r
        except Exception:
            wait = 3 * (attempt + 1)
            print(f"    POST retry {attempt+1}, waiting {wait}s...")
            time.sleep(wait)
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
    print("  VITAE — Import INDB Recipe Ingredients")
    print("=" * 60)

    with open("scripts/indb_complete_map.json") as f:
        code_to_food_id = {k: int(v) for k, v in json.load(f).items()}
    print(f"  Loaded mapping: {len(code_to_food_id)} codes")

    # Check how many ingredient records already exist
    r = api_get("recipe_ingredients?select=id&limit=1&offset=0")
    if r and r.status_code == 200:
        # Get count via header
        r2 = session.get(
            f"{URL}/rest/v1/recipe_ingredients?select=id",
            headers={**HDRS_GET, "Prefer": "count=exact", "Range": "0-0"},
            timeout=30
        )
        count_header = r2.headers.get("Content-Range", "")
        existing_count = int(count_header.split("/")[1]) if "/" in count_header else 0
        print(f"  Existing ingredient records: {existing_count}")
    else:
        existing_count = 0

    # Fetch recipes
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

    # If we already have records, get which recipe_ids are already populated
    existing_recipe_ids = set()
    if existing_count > 0:
        print("  Checking which recipes already have ingredients...")
        offset = 0
        while True:
            r = api_get(f"recipe_ingredients?select=recipe_id&limit=1000&offset={offset}")
            if r is None or r.status_code != 200:
                break
            batch = r.json()
            if not batch:
                break
            for row in batch:
                existing_recipe_ids.add(row["recipe_id"])
            offset += 1000
            time.sleep(0.5)
        print(f"  Recipes already with ingredients: {len(existing_recipe_ids)}")

    # Load and process ingredients
    wb = openpyxl.load_workbook("data-sources/indb/recipes.xlsx", read_only=True)
    data = list(wb.active.iter_rows(values_only=True))[1:]
    print(f"  Ingredient rows: {len(data)}")

    records = []
    skip_r = 0
    skip_f = 0
    skip_existing = 0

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

        # Skip if this recipe already has ingredients
        if recipe_id in existing_recipe_ids:
            skip_existing += 1
            continue

        food_id = code_to_food_id.get(food_code)
        if not food_id:
            skip_f += 1
            continue

        grams = convert_to_grams(amount, unit, ingr_name)
        is_opt = "(to taste)" in unit.lower() or "(optional)" in ingr_name.lower()

        records.append({
            "recipe_id": recipe_id,
            "food_id": food_id,
            "quantity_g": grams,
            "is_optional": is_opt,
        })

    print(f"\n  New records to insert: {len(records)}")
    print(f"  Skipped (already done): {skip_existing}")
    print(f"  Skipped (no recipe): {skip_r}")
    print(f"  Skipped (no food): {skip_f}")

    if not records:
        print("\n  Nothing to insert — all done!")
        return

    # Insert with aggressive rate limiting
    print(f"\n  Inserting {len(records)} records (batch={BATCH}, delay={DELAY}s)...")
    inserted = 0
    failed = 0
    for i in range(0, len(records), BATCH):
        batch = records[i:i+BATCH]
        r = api_post("recipe_ingredients", batch)
        if r and r.status_code in (200, 201):
            inserted += len(r.json())
        else:
            st = r.status_code if r else "err"
            tx = r.text[:80] if r else "connection failed"
            print(f"    [X] Batch {i//BATCH}: {st} {tx}")
            failed += 1

        # Progress every 10 batches
        done = min(i + BATCH, len(records))
        if done % (BATCH * 10) < BATCH:
            print(f"    {done}/{len(records)} ({inserted} inserted)...")

        time.sleep(DELAY)

    print(f"\n  [+] {inserted} ingredient records inserted")
    if failed:
        print(f"  [!] {failed} batches failed — run again to retry (will skip completed)")
    print(f"  Done. Run count.py to verify.")


if __name__ == "__main__":
    main()
