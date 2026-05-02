"""
VITAE — USDA Foundation Foods Import Script
=============================================
Source: USDA FoodData Central — Foundation Foods
URL:    https://fdc.nal.usda.gov/download-datasets/
License: CC0 Public Domain

SETUP BEFORE RUNNING:
1. Go to https://fdc.nal.usda.gov/download-datasets/
2. Under "Foundation Foods" click "Download CSV"
3. Extract the ZIP into: vitae/data-sources/usda/
4. You need these files:
   - food.csv
   - food_nutrient.csv
   - nutrient.csv

Usage: python scripts/import_usda.py
"""

import os, sys, csv, json, requests
from dotenv import load_dotenv
from pathlib import Path

load_dotenv()

SUPABASE_URL = os.getenv("SUPABASE_URL")
SERVICE_KEY  = os.getenv("SUPABASE_SERVICE_KEY")

if not SERVICE_KEY:
    print("\n  ERROR: SUPABASE_SERVICE_KEY not found in .env\n")
    sys.exit(1)

HEADERS = {
    "apikey": SERVICE_KEY,
    "Authorization": f"Bearer {SERVICE_KEY}",
    "Content-Type": "application/json",
    "Prefer": "resolution=merge-duplicates"
}

# ── Paths ─────────────────────────────────────────────────────────────────────
BASE = Path(__file__).parent.parent
USDA_DIR  = BASE / "data-sources" / "usda"
FOOD_CSV  = USDA_DIR / "food.csv"
NUTR_CSV  = USDA_DIR / "food_nutrient.csv"
NLIST_CSV = USDA_DIR / "nutrient.csv"

# ── USDA Nutrient ID → our field name mapping ─────────────────────────────────
# Source: https://fdc.nal.usda.gov/food-details/747447/nutrients
NUTRIENT_MAP = {
    "1008": "calories_kcal",     # Energy (kcal)
    "1003": "protein_g",         # Protein
    "1005": "carbohydrate_g",    # Carbohydrate, by difference
    "1004": "fat_g",             # Total lipid (fat)
    "1079": "fibre_g",           # Fiber, total dietary
    "1089": "iron_mg",           # Iron, Fe
    "1087": "calcium_mg",        # Calcium, Ca
    "1162": "vitamin_c_mg",      # Vitamin C, total ascorbic acid
    "1106": "vitamin_a_mcg",     # Vitamin A, RAE
    "1178": "vitamin_b12_mcg",   # Vitamin B-12
    "1177": "folate_mcg",        # Folate, total
}

# ── Culinary role mapping by USDA food category ───────────────────────────────
# Maps USDA food_category_id to our culinary_role code
# We'll fetch actual role IDs from DB after mapping
CATEGORY_ROLE_MAP = {
    "Cereal Grains and Pasta":          "GRAIN",
    "Legumes and Legume Products":      "LEGUME",
    "Vegetables and Vegetable Products":"VEGETABLE",
    "Fruits and Fruit Juices":          "FRUIT",
    "Beef Products":                    "PROTEIN_A",
    "Poultry Products":                 "PROTEIN_A",
    "Finfish and Shellfish Products":   "PROTEIN_A",
    "Pork Products":                    "PROTEIN_A",
    "Lamb, Veal, and Game Products":    "PROTEIN_A",
    "Dairy and Egg Products":           "DAIRY",
    "Fats and Oils":                    "FAT_OIL",
    "Nut and Seed Products":            "NUT_SEED",
    "Spices and Herbs":                 "HERB_SPICE",
    "Beverages":                        "LIQUID",
    "Sweets":                           "SWEETENER",
    "Sausages and Luncheon Meats":      "PROTEIN_A",
    "Soups, Sauces, and Gravies":       "LIQUID",
    "Snacks":                           "GRAIN",
    "Baby Foods":                       "GRAIN",
    "Fast Foods":                       "GRAIN",
    "Meals, Entrees, and Side Dishes":  "GRAIN",
    "Restaurant Foods":                 "GRAIN",
}

def check_files():
    missing = []
    for f in [FOOD_CSV, NUTR_CSV, NLIST_CSV]:
        if not f.exists():
            missing.append(str(f))
    if missing:
        print("\n  Missing files:")
        for m in missing:
            print(f"    {m}")
        print("\n  Download Foundation Foods CSV from:")
        print("  https://fdc.nal.usda.gov/download-datasets/")
        print("  Extract into vitae/data-sources/usda/\n")
        return False
    return True

def get_role_ids():
    """Fetch culinary role IDs from Supabase."""
    r = requests.get(
        f"{SUPABASE_URL}/rest/v1/culinary_roles?select=id,code",
        headers=HEADERS, timeout=10
    )
    if r.status_code != 200:
        print(f"  [X] Could not fetch culinary roles: {r.status_code}")
        return {}
    return {row["code"]: row["id"] for row in r.json()}

def get_source_id():
    """Get USDA data source ID from Supabase."""
    r = requests.get(
        f"{SUPABASE_URL}/rest/v1/data_sources?code=eq.USDA&select=id",
        headers=HEADERS, timeout=10
    )
    if r.status_code == 200 and r.json():
        return r.json()[0]["id"]
    return None

def load_nutrient_values():
    """Load nutrient values from food_nutrient.csv indexed by fdc_id."""
    print("  Loading nutrient values...")
    nutrients = {}  # fdc_id -> {our_field: value}

    with open(NUTR_CSV, encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            fdc_id = row.get("fdc_id", "").strip()
            nutr_id = row.get("nutrient_id", "").strip()
            amount = row.get("amount", "").strip()

            if nutr_id in NUTRIENT_MAP and amount:
                field = NUTRIENT_MAP[nutr_id]
                try:
                    val = float(amount)
                    if fdc_id not in nutrients:
                        nutrients[fdc_id] = {}
                    nutrients[fdc_id][field] = round(val, 4)
                except ValueError:
                    pass

    print(f"  Loaded nutrients for {len(nutrients)} foods")
    return nutrients

def import_foods():
    if not check_files():
        return

    role_ids  = get_role_ids()
    source_id = get_source_id()

    if not role_ids:
        print("  [X] Could not fetch role IDs — is the schema loaded?")
        return
    if not source_id:
        print("  [X] USDA not found in data_sources — is seed data loaded?")
        return

    nutrients = load_nutrient_values()

    default_role_id = role_ids.get("GRAIN")  # fallback role

    foods_batch   = []
    nutrition_batch = []
    inserted = 0
    skipped  = 0

    print("  Processing food.csv...")

    with open(FOOD_CSV, encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            fdc_id      = row.get("fdc_id", "").strip()
            description = row.get("description", "").strip()
            data_type   = row.get("data_type", "").strip()
            category    = row.get("food_category", "").strip()

            # Foundation Foods only — highest quality data
            if data_type != "foundation_food":
                continue

            if not description or not fdc_id:
                skipped += 1
                continue

            # Map category to culinary role
            role_code = CATEGORY_ROLE_MAP.get(category, "GRAIN")
            role_id   = role_ids.get(role_code, default_role_id)

            # Clean up description — USDA uses ALL CAPS for some entries
            name = description.title()

            food_row = {
                "source_id":       source_id,
                "source_food_id":  fdc_id,
                "name_en":         name,
                "name_local":      {},
                "culinary_role_id": role_id,
                "food_group":      category.lower()[:50] if category else None,
                "is_raw":          True,
                "is_active":       True,
            }
            foods_batch.append(food_row)

    if not foods_batch:
        print("  [X] No Foundation Foods found in food.csv")
        print("  Make sure you downloaded the Foundation Foods dataset, not Branded Foods")
        return

    print(f"  Found {len(foods_batch)} Foundation Foods. Inserting...")

    # Insert in batches of 50
    BATCH = 50
    inserted_foods = []

    for i in range(0, len(foods_batch), BATCH):
        batch = foods_batch[i:i+BATCH]
        r = requests.post(
            f"{SUPABASE_URL}/rest/v1/foods",
            headers={**HEADERS, "Prefer": "return=representation,resolution=merge-duplicates"},
            json=batch,
            timeout=30
        )
        if r.status_code in (200, 201):
            inserted_foods.extend(r.json())
            inserted += len(batch)
            print(f"  Inserted {min(i+BATCH, len(foods_batch))}/{len(foods_batch)}...", end="\r")
        else:
            print(f"\n  [X] Batch {i//BATCH+1} failed: {r.status_code} — {r.text[:150]}")

    print(f"\n  [+] {inserted} foods inserted")

    # Now insert nutrition data
    print("  Inserting nutrition data...")
    nutr_inserted = 0

    # Build map of source_food_id -> db id
    # First try from insert results, then fetch from DB if empty
    food_id_map = {f["source_food_id"]: f["id"] for f in inserted_foods if "id" in f}

    if not food_id_map:
        print("  Fetching existing food IDs from database...")
        r = requests.get(
            f"{SUPABASE_URL}/rest/v1/foods?source_id=eq.{source_id}&select=id,source_food_id&limit=1000",
            headers=HEADERS, timeout=30
        )
        if r.status_code == 200:
            food_id_map = {f["source_food_id"]: f["id"] for f in r.json()}
            print(f"  Found {len(food_id_map)} existing foods")

    # All nutrition fields — every row must have ALL keys (null if missing)
    # Supabase rejects batches where rows have different keys
    NUTR_FIELDS = [
        "calories_kcal","protein_g","carbohydrate_g","fat_g","fibre_g",
        "iron_mg","calcium_mg","vitamin_c_mg","vitamin_a_mcg",
        "vitamin_b12_mcg","folate_mcg"
    ]

    nutr_batch = []
    for fdc_id, nutr_vals in nutrients.items():
        db_id = food_id_map.get(fdc_id)
        if not db_id:
            continue
        nutr_row = {"food_id": db_id, "per_grams": 100, "source_id": source_id}
        # Always include every field — use None for missing values
        for field in NUTR_FIELDS:
            nutr_row[field] = nutr_vals.get(field, None)
        nutr_batch.append(nutr_row)

    for i in range(0, len(nutr_batch), BATCH):
        batch = nutr_batch[i:i+BATCH]
        r = requests.post(
            f"{SUPABASE_URL}/rest/v1/food_nutrition",
            headers={**HEADERS, "Prefer": "resolution=merge-duplicates"},
            json=batch,
            timeout=30
        )
        if r.status_code in (200, 201):
            nutr_inserted += len(batch)
            print(f"  Nutrition: {min(i+BATCH, len(nutr_batch))}/{len(nutr_batch)}...", end="\r")
        else:
            print(f"\n  [X] Nutrition batch failed: {r.status_code} — {r.text[:150]}")

    print(f"\n  [+] {nutr_inserted} nutrition records inserted")


# ── Run ───────────────────────────────────────────────────────────────────────
print("\n" + "=" * 50)
print("  VITAE — USDA Foundation Foods Import")
print("=" * 50 + "\n")

import_foods()

print("\n  USDA import complete.\n")   