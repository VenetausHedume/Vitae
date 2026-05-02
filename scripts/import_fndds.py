"""
VITAE — USDA FNDDS Recipe Import Script
=========================================
Source: USDA Food and Nutrient Database for Dietary Studies (FNDDS) 2021-2023
Authority: USDA Agricultural Research Service
License: Public domain (CC0)
URL: https://fdc.nal.usda.gov/download-datasets

Files used:
  - food.csv              — food names and descriptions
  - food_nutrient.csv     — nutrient values per food
  - nutrient.csv          — nutrient ID to name mapping
  - wweia_food_category.csv — food categories

Note: FNDDS contains composite dishes (recipes) that Americans actually eat.
These are pre-calculated from ingredients by USDA nutrition scientists.
We import them as recipes with pre-calculated per-serving nutrition.

Usage: python scripts/import_fndds.py
"""

import os, sys, csv, requests
from pathlib import Path
from dotenv import load_dotenv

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
    "Prefer": "resolution=merge-duplicates,return=representation"
}

BASE      = Path(__file__).parent.parent
FNDDS_DIR = BASE / "data-sources" / "fndds"

# ── Nutrient IDs we care about ────────────────────────────────────────────────
# Legacy USDA nutrient numbering used in food_nutrient.csv
NUTRIENT_IDS = {
    "calories_kcal":   "208",
    "protein_g":       "203",
    "fat_g":           "204",
    "carbohydrate_g":  "205",
    "fibre_g":         "291",
    "calcium_mg":      "301",
    "iron_mg":         "303",
    "vitamin_a_mcg":   "320",   # Retinol
    "vitamin_c_mg":    "401",
    "folate_mcg":      "435",
}

# ── Category → cuisine + meal type mapping ────────────────────────────────────
# WWEIA food category codes → cuisine type and meal type
CATEGORY_MAP = {
    # Grains
    "1800": ("western", ["breakfast"]),         # Cooked grains
    "1802": ("western", ["breakfast"]),         # Cold cereals
    "2000": ("western", ["lunch","dinner"]),    # Pasta, cooked
    "2002": ("western", ["lunch","dinner"]),    # Pasta mixtures
    "2200": ("western", ["lunch","dinner"]),    # Rice, cooked
    "2202": ("western", ["lunch","dinner"]),    # Rice mixtures
    # Protein
    "2400": ("western", ["lunch","dinner"]),    # Beef mixtures
    "2402": ("western", ["lunch","dinner"]),    # Beef, not mixed
    "2404": ("western", ["lunch","dinner"]),    # Pork mixtures
    "2600": ("western", ["lunch","dinner"]),    # Chicken mixtures
    "2602": ("western", ["lunch","dinner"]),    # Chicken, not mixed
    "2604": ("western", ["lunch","dinner"]),    # Turkey
    "2800": ("western", ["lunch","dinner"]),    # Fish mixtures
    "2802": ("western", ["lunch","dinner"]),    # Fish, not mixed
    "3200": ("western", ["breakfast","lunch"]), # Eggs
    # Vegetables
    "6400": ("western", ["lunch","dinner"]),    # Lettuce salads
    "6402": ("western", ["lunch","dinner"]),    # Vegetable salads
    "6200": ("western", ["lunch","dinner"]),    # Tomatoes
    "6000": ("western", ["lunch","dinner"]),    # Broccoli, cauliflower
    # Sandwiches / snacks
    "5600": ("western", ["lunch","snack"]),     # Sandwiches
    "5800": ("western", ["snack"]),             # Crackers, snacks
    # Soups
    "5200": ("western", ["lunch","dinner"]),    # Soups
    # Dairy
    "3600": ("western", ["breakfast","snack"]), # Milk, plain
    "4200": ("western", ["snack","dessert"]),   # Ice cream
    # Desserts / sweets
    "5000": ("western", ["dessert"]),           # Cakes
    "5002": ("western", ["dessert"]),           # Cookies
    "5400": ("western", ["dessert"]),           # Pies
    # Beverages
    "9200": ("western", ["breakfast"]),         # Coffee
    "9202": ("western", ["breakfast"]),         # Tea
    "9400": ("western", ["snack"]),             # Soft drinks
    "9600": ("western", ["breakfast","snack"]), # Juice
}

# ── Vegetarian/vegan detection ────────────────────────────────────────────────
NON_VEG = [
    "beef", "pork", "chicken", "turkey", "fish", "salmon", "tuna", "shrimp",
    "crab", "lobster", "clam", "oyster", "anchovy", "sardine", "bacon",
    "ham", "sausage", "hot dog", "frankfurter", "pepperoni", "salami",
    "meat", "lamb", "veal", "duck", "goose", "venison", "bison",
]
DAIRY_EGG = ["milk", "cheese", "butter", "cream", "egg", "yogurt", "whey"]

def detect_veg_vegan(name):
    name_lower = name.lower()
    is_veg   = not any(k in name_lower for k in NON_VEG)
    is_vegan = is_veg and not any(k in name_lower for k in DAIRY_EGG)
    return is_veg, is_vegan

def get_source_id():
    r = requests.get(
        f"{SUPABASE_URL}/rest/v1/data_sources?code=eq.FNDDS&select=id",
        headers=HEADERS, timeout=10
    )
    if r.status_code == 200 and r.json():
        return r.json()[0]["id"]
    requests.post(f"{SUPABASE_URL}/rest/v1/data_sources", headers={
        **HEADERS, "Prefer": "resolution=merge-duplicates"
    }, json=[{
        "code": "FNDDS",
        "full_name": "USDA Food and Nutrient Database for Dietary Studies 2021-2023",
        "authority": "USDA Agricultural Research Service",
        "country": "US",
        "url": "https://fdc.nal.usda.gov/download-datasets",
        "license": "CC0 Public Domain",
        "last_updated": "2024-10-31"
    }], timeout=10)
    r2 = requests.get(
        f"{SUPABASE_URL}/rest/v1/data_sources?code=eq.FNDDS&select=id",
        headers=HEADERS, timeout=10
    )
    return r2.json()[0]["id"] if r2.json() else None

def get_equipment_ids():
    r = requests.get(
        f"{SUPABASE_URL}/rest/v1/cooking_equipment?select=id,code",
        headers=HEADERS, timeout=10
    )
    return {row["code"]: row["id"] for row in r.json()} if r.status_code == 200 else {}

def import_fndds():
    source_id = get_source_id()
    equip_ids = get_equipment_ids()
    stove_id  = equip_ids.get("GAS_STOVE") or equip_ids.get("ELEC_STOVE")
    micro_id  = equip_ids.get("MICROWAVE")

    print(f"  Source ID: {source_id}")

    # ── Step 1: Load food categories ──────────────────────────────────────────
    print("  Loading food categories...")
    categories = {}
    with open(FNDDS_DIR / "wweia_food_category.csv", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            categories[row["wweia_food_category"]] = row.get("wweia_food_category_description", "")

    # ── Step 2: Load all foods ────────────────────────────────────────────────
    print("  Loading food list...")
    foods = {}
    with open(FNDDS_DIR / "food.csv", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            foods[row["fdc_id"]] = {
                "name":     row["description"],
                "category": row.get("food_category_id", ""),
            }

    print(f"  Found {len(foods)} foods")

    # ── Step 3: Load nutrient values ──────────────────────────────────────────
    print("  Loading nutrient values (this takes a moment)...")
    target_ids = set(NUTRIENT_IDS.values())
    nutrients  = {}  # fdc_id → {field: value}

    with open(FNDDS_DIR / "food_nutrient.csv", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            nid   = row.get("nutrient_id", "")
            fdc   = row.get("fdc_id", "")
            if nid not in target_ids:
                continue
            if fdc not in nutrients:
                nutrients[fdc] = {}
            try:
                val = float(row.get("amount", 0) or 0)
            except ValueError:
                val = None
            # Map nutrient_id to field name
            for field, tid in NUTRIENT_IDS.items():
                if tid == nid:
                    nutrients[fdc][field] = round(val, 4) if val else None

    print(f"  Loaded nutrients for {len(nutrients)} foods")

    # ── Step 4: Build recipe records ─────────────────────────────────────────
    # Filter: only foods that have calorie data (i.e. real composite dishes)
    # Skip single ingredients like "Milk, human", "Salt"
    SKIP_KEYWORDS = [
        "water,", "salt,", "sugar,", "oil,", "butter,", "flour,",
        "milk, human", "infant formula", "baby food",
    ]

    recipe_rows  = []
    equip_rows   = []
    skipped      = 0

    for fdc_id, food in foods.items():
        name = food["name"]
        name_lower = name.lower()

        # Skip basic ingredients and special items
        if any(name_lower.startswith(k) for k in SKIP_KEYWORDS):
            skipped += 1
            continue

        # Skip if no calorie data
        nutr = nutrients.get(fdc_id, {})
        kcal = nutr.get("calories_kcal")
        if not kcal or kcal < 10:
            skipped += 1
            continue

        cat_code     = food["category"]
        cat_info     = CATEGORY_MAP.get(cat_code, ("western", ["lunch", "dinner"]))
        cuisine_type = cat_info[0]
        meal_types   = cat_info[1]
        is_veg, is_vegan = detect_veg_vegan(name)

        recipe_rows.append({
            "source_id":            source_id,
            "source_recipe_id":     f"FNDDS_{fdc_id}",
            "name":                 name,
            "name_local":           {},
            "cuisine_type":         cuisine_type,
            "meal_type":            meal_types,
            "difficulty":           "easy",
            "prep_time_mins":       10,
            "cook_time_mins":       20,
            "servings":             1,
            "serving_size_g":       None,
            "calories_per_serving": kcal,
            "protein_per_serving":  nutr.get("protein_g"),
            "carbs_per_serving":    nutr.get("carbohydrate_g"),
            "fat_per_serving":      nutr.get("fat_g"),
            "fibre_per_serving":    nutr.get("fibre_g"),
            "is_vegetarian":        is_veg,
            "is_vegan":             is_vegan,
            "is_gluten_free":       False,
            "is_active":            True,
            "instructions":         f"USDA FNDDS composite dish. Category: {categories.get(cat_code, 'General')}.",
        })

    print(f"  Prepared {len(recipe_rows)} recipe records ({skipped} skipped)")
    print(f"  Inserting recipes in batches...")

    BATCH = 100
    inserted = []
    for i in range(0, len(recipe_rows), BATCH):
        batch = recipe_rows[i:i+BATCH]
        r = requests.post(
            f"{SUPABASE_URL}/rest/v1/recipes",
            headers=HEADERS, json=batch, timeout=60
        )
        if r.status_code in (200, 201):
            inserted.extend(r.json())
            pct = round(len(inserted) / len(recipe_rows) * 100)
            print(f"  {len(inserted)}/{len(recipe_rows)} ({pct}%)...", end="\r")
        else:
            print(f"\n  [X] {r.status_code}: {r.text[:200]}")

    print(f"\n  [+] {len(inserted)} recipes inserted")

    # Equipment links — most Western dishes use stove or microwave
    if stove_id and inserted:
        MICROWAVE_KEYWORDS = ["frozen", "microwave", "instant", "ready", "reheated"]
        equip_rows = []
        for recipe in inserted:
            name_lower = recipe["name"].lower()
            eid = micro_id if (micro_id and any(k in name_lower for k in MICROWAVE_KEYWORDS)) else stove_id
            if eid:
                equip_rows.append({
                    "recipe_id":    recipe["id"],
                    "equipment_id": eid,
                    "is_required":  True,
                })

        eq_inserted = 0
        for i in range(0, len(equip_rows), 200):
            batch = equip_rows[i:i+200]
            r = requests.post(
                f"{SUPABASE_URL}/rest/v1/recipe_equipment",
                headers={**HEADERS, "Prefer": "resolution=merge-duplicates"},
                json=batch, timeout=60
            )
            if r.status_code in (200, 201):
                eq_inserted += len(batch)

        print(f"  [+] {eq_inserted} equipment links inserted")

    veg   = sum(1 for r in recipe_rows if r["is_vegetarian"])
    vegan = sum(1 for r in recipe_rows if r["is_vegan"])
    print(f"\n  Summary:")
    print(f"    Vegetarian: {veg} | Vegan: {vegan} | Non-veg: {len(recipe_rows)-veg}")

print("\n" + "="*50)
print("  VITAE — USDA FNDDS Recipe Import")
print("="*50 + "\n")
import_fndds()
print("\n  FNDDS import complete.\n")
