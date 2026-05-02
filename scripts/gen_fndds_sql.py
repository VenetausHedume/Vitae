"""
VITAE — Generate SQL for FNDDS Recipe Ingredients
==================================================
Reads input_food.csv (18,584 ingredient rows) and generates a SQL file
to insert recipe_ingredients records.

Recipe matching: FNDDS fdc_id -> our recipes.source_recipe_id (with FNDDS_ prefix)
Ingredient matching: sr_code -> SR Legacy foods.source_food_id (NDB number)
Gram weights: already calculated in input_food.csv (no unit conversion needed)
"""
import os, csv, requests, time
from dotenv import load_dotenv
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

load_dotenv()
URL = os.getenv("SUPABASE_URL")
KEY = os.getenv("SUPABASE_SERVICE_KEY")

session = requests.Session()
retries = Retry(total=5, backoff_factor=2, status_forcelist=[502, 503, 504])
session.mount("https://", HTTPAdapter(max_retries=retries))
HDRS_GET = {"apikey": KEY, "Authorization": f"Bearer {KEY}"}


def api_get(path):
    for attempt in range(5):
        try:
            return session.get(f"{URL}/rest/v1/{path}", headers=HDRS_GET, timeout=30)
        except Exception:
            time.sleep(3)
    return None


def main():
    print("=" * 60)
    print("  VITAE — Generate FNDDS Ingredients SQL")
    print("=" * 60)

    # Step 1: Get FNDDS recipes from DB (source_id = 9)
    print("  Fetching FNDDS recipes from DB...")
    recipe_map = {}  # fdc_id -> recipe db id
    offset = 0
    while True:
        r = api_get(f"recipes?source_id=eq.9&select=id,source_recipe_id&limit=1000&offset={offset}")
        if not r or r.status_code != 200:
            break
        batch = r.json()
        if not batch:
            break
        for rec in batch:
            # source_recipe_id format: "FNDDS_2705384" — strip prefix to get fdc_id
            srid = rec["source_recipe_id"]
            if srid and srid.startswith("FNDDS_"):
                fdc_id = srid[6:]
                recipe_map[fdc_id] = rec["id"]
        offset += 1000
        time.sleep(0.5)
    print(f"  FNDDS recipes mapped: {len(recipe_map)}")

    # Step 2: Get SR Legacy foods from DB (source_id = 13)
    print("  Fetching SR Legacy foods from DB...")
    food_map = {}  # NDB number -> food db id
    offset = 0
    while True:
        r = api_get(f"foods?source_id=eq.13&select=id,source_food_id&limit=1000&offset={offset}")
        if not r or r.status_code != 200:
            break
        batch = r.json()
        if not batch:
            break
        for f in batch:
            food_map[f["source_food_id"]] = f["id"]
        offset += 1000
        time.sleep(0.5)
    print(f"  SR Legacy foods mapped: {len(food_map)}")

    # Step 3: Read input_food.csv and process
    print("\n  Reading input_food.csv...")
    rows = []
    with open("data-sources/fndds/input_food.csv", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            rows.append(row)
    print(f"  Total ingredient rows: {len(rows)}")

    # Step 4: Match each row
    values = []
    skip_recipe = 0
    skip_food = 0
    skip_weight = 0

    for row in rows:
        fdc_id = row.get("fdc_id", "").strip()
        sr_code = row.get("sr_code", "").strip()
        gram_weight = row.get("gram_weight", "").strip()

        recipe_id = recipe_map.get(fdc_id)
        if not recipe_id:
            skip_recipe += 1
            continue

        food_id = food_map.get(sr_code)
        if not food_id:
            skip_food += 1
            continue

        try:
            grams = float(gram_weight)
            if grams <= 0:
                skip_weight += 1
                continue
        except (ValueError, TypeError):
            skip_weight += 1
            continue

        values.append(f"({recipe_id}, {food_id}, {round(grams, 2)}, false)")

    print(f"\n  Records ready: {len(values)}")
    print(f"  Skipped (no recipe): {skip_recipe}")
    print(f"  Skipped (no food): {skip_food}")
    print(f"  Skipped (bad weight): {skip_weight}")

    # Step 5: Generate SQL file in chunks
    sql_path = "database/fndds_ingredients.sql"
    chunk_size = 500
    with open(sql_path, "w") as f:
        f.write("-- VITAE: FNDDS Recipe Ingredients\n")
        f.write("-- Auto-generated. Run in Supabase SQL Editor.\n\n")
        f.write("-- Clear any partial FNDDS data first:\n")
        f.write("DELETE FROM recipe_ingredients WHERE recipe_id IN (\n")
        f.write("  SELECT id FROM recipes WHERE source_id = 9\n")
        f.write(");\n\n")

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
    print(f"  1. Open {sql_path} in VS Code")
    print(f"  2. Copy all contents")
    print(f"  3. Paste into Supabase SQL Editor and Run")


if __name__ == "__main__":
    main()
