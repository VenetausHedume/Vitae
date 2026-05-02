"""
VITAE — INDB Indian Recipe Import Script
==========================================
Source: Indian Nutrient Databank (INDB)
Authority: Funded by Bill & Melinda Gates Foundation
Published: Current Developments in Nutrition, 2024 (peer-reviewed)
License: Open access — CC0
GitHub: https://github.com/lindsayjaacks/Indian-Nutrient-Databank-INDB-

File used: INDB.xlsx — 1,014 recipes with nutrition per 100g and per serving.

Regional acceptance:
- All recipes tagged as cuisine_type = 'indian'
- Available in: IN, PK, BD, LK, NP (South Asia always)
- Available in Indian diaspora cities worldwide (metro tier)
- Vegetarian/vegan flags auto-detected from food_code prefix + name
- Equipment: gas stove + pressure cooker assumed (most common in India)

Usage: python scripts/import_indb.py
"""

import os, sys, requests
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

try:
    import openpyxl
except ImportError:
    os.system("pip install openpyxl --break-system-packages")
    import openpyxl

BASE      = Path(__file__).parent.parent
INDB_FILE = BASE / "data-sources" / "indb" / "INDB.xlsx"

# ── Cuisine type mapping by food code prefix ──────────────────────────────────
# ASC = Art & Science of Cooking (North Indian focus)
# BFP = Basic Food Preparation (pan-Indian)
# OSR = Open Source Recipes (websites — mixed regional)
PREFIX_CUISINE = {
    "ASC": "north_indian",
    "BFP": "pan_indian",
    "OSR": "indian",
}

# ── Meal type detection by name keywords ─────────────────────────────────────
BREAKFAST_KEYWORDS = [
    "chai", "coffee", "tea", "upma", "poha", "idli", "dosa", "paratha",
    "uttapam", "pesarattu", "aloo paratha", "bread", "toast", "porridge",
    "daliya", "oats", "cornflakes", "sheera", "halwa", "puri"
]
DESSERT_KEYWORDS = [
    "halwa", "kheer", "payasam", "ladoo", "barfi", "gulab jamun", "rasgulla",
    "jalebi", "mysore pak", "peda", "modak", "sandesh", "rasmalai", "shrikhand",
    "kulfi", "ice cream", "cake", "pudding", "sweet", "mithai", "burfi"
]
SNACK_KEYWORDS = [
    "chaat", "bhel", "samosa", "pakora", "bhajia", "vada", "cutlet",
    "tikki", "kebab", "roll", "sandwich", "dhokla", "kachori", "mathri",
    "murukku", "chakli", "chivda", "namkeen", "mixture", "peanut", "chips"
]

# ── Vegetarian detection ──────────────────────────────────────────────────────
NON_VEG_KEYWORDS = [
    "chicken", "mutton", "lamb", "beef", "pork", "fish", "prawn", "shrimp",
    "egg", "crab", "lobster", "meat", "keema", "kheema", "seekh", "nihari",
    "rogan josh", "biryani meat", "fish curry", "fish fry", "egg curry",
    "omelette", "boiled egg", "scrambled", "sardine", "anchovy", "tuna"
]
VEGAN_NEGATIVE_KEYWORDS = [
    "milk", "curd", "yogurt", "yoghurt", "paneer", "ghee", "butter",
    "cream", "cheese", "kheer", "lassi", "chaas", "buttermilk", "raita",
    "egg", "honey"
]

def detect_meal_types(name):
    name_lower = name.lower()
    types = ["lunch", "dinner"]  # default for Indian dishes
    if any(k in name_lower for k in BREAKFAST_KEYWORDS):
        types = ["breakfast"]
    if any(k in name_lower for k in DESSERT_KEYWORDS):
        types = ["dessert"]
    if any(k in name_lower for k in SNACK_KEYWORDS):
        types = ["snack"]
    return types

def detect_vegetarian(name):
    name_lower = name.lower()
    return not any(k in name_lower for k in NON_VEG_KEYWORDS)

def detect_vegan(name, is_veg):
    if not is_veg:
        return False
    name_lower = name.lower()
    return not any(k in name_lower for k in VEGAN_NEGATIVE_KEYWORDS)

def safe_float(val):
    if val is None or str(val).strip() in ("", "None", "nan", "NA"):
        return None
    try:
        return round(float(str(val).strip()), 4)
    except (ValueError, TypeError):
        return None

def get_source_id():
    # Check if INDB source exists
    r = requests.get(
        f"{SUPABASE_URL}/rest/v1/data_sources?code=eq.INDB&select=id",
        headers=HEADERS, timeout=10
    )
    if r.status_code == 200 and r.json():
        return r.json()[0]["id"]
    # Insert it
    requests.post(f"{SUPABASE_URL}/rest/v1/data_sources", headers={
        **HEADERS, "Prefer": "resolution=merge-duplicates"
    }, json=[{
        "code": "INDB",
        "full_name": "Indian Nutrient Databank",
        "authority": "Anuvaad Solutions / Gates Foundation",
        "country": "IN",
        "url": "https://github.com/lindsayjaacks/Indian-Nutrient-Databank-INDB-",
        "license": "CC0",
        "last_updated": "2024-06-01"
    }], timeout=10)
    r2 = requests.get(
        f"{SUPABASE_URL}/rest/v1/data_sources?code=eq.INDB&select=id",
        headers=HEADERS, timeout=10
    )
    return r2.json()[0]["id"] if r2.json() else None

def get_equipment_ids():
    r = requests.get(
        f"{SUPABASE_URL}/rest/v1/cooking_equipment?select=id,code",
        headers=HEADERS, timeout=10
    )
    return {row["code"]: row["id"] for row in r.json()} if r.status_code == 200 else {}

def import_indb():
    if not INDB_FILE.exists():
        print(f"  [X] File not found: {INDB_FILE}")
        return

    source_id   = get_source_id()
    equip_ids   = get_equipment_ids()
    gas_id      = equip_ids.get("GAS_STOVE")
    pressure_id = equip_ids.get("PRESSURE")

    print(f"  Source ID: {source_id}")
    print(f"  Reading INDB.xlsx...")

    wb   = openpyxl.load_workbook(INDB_FILE, read_only=True, data_only=True)
    ws   = wb.active
    rows = list(ws.iter_rows(values_only=True))
    wb.close()

    headers = [str(c or "").strip() for c in rows[0]]
    col = {h: i for i, h in enumerate(headers)}

    print(f"  Found {len(rows)-1} recipes")

    recipe_rows = []
    equip_rows  = []

    for row in rows[1:]:
        if not row or not row[col.get("food_code", 0)]:
            continue

        food_code = str(row[col["food_code"]] or "").strip()
        food_name = str(row[col["food_name"]] or "").strip()
        if not food_name:
            continue

        prefix       = food_code[:3] if len(food_code) >= 3 else "OSR"
        cuisine_type = PREFIX_CUISINE.get(prefix, "indian")
        meal_types   = detect_meal_types(food_name)
        is_veg       = detect_vegetarian(food_name)
        is_vegan     = detect_vegan(food_name, is_veg)

        # Serving info
        serving_unit = str(row[col.get("servings_unit", -1)] or "1 serving").strip()

        # Calories per serving
        kcal_serving = safe_float(row[col.get("unit_serving_energy_kcal", -1)])
        kcal_100g    = safe_float(row[col.get("energy_kcal", -1)])

        # Use per-serving values for the recipe record
        recipe_rows.append({
            "source_id":           source_id,
            "source_recipe_id":    food_code,
            "name":                food_name,
            "name_local":          {},
            "cuisine_type":        cuisine_type,
            "meal_type":           meal_types,
            "difficulty":          "medium",
            "prep_time_mins":      15,
            "cook_time_mins":      30,
            "servings":            1,
            "serving_size_g":      None,
            "calories_per_serving": kcal_serving or kcal_100g,
            "protein_per_serving": safe_float(row[col.get("unit_serving_protein_g", -1)]),
            "carbs_per_serving":   safe_float(row[col.get("unit_serving_carb_g", -1)]),
            "fat_per_serving":     safe_float(row[col.get("unit_serving_fat_g", -1)]),
            "fibre_per_serving":   safe_float(row[col.get("unit_serving_fibre_g", -1)]),
            "is_vegetarian":       is_veg,
            "is_vegan":            is_vegan,
            "is_gluten_free":      False,
            "is_active":           True,
            "instructions":        f"Traditional Indian recipe. Serving unit: {serving_unit}.",
        })

    print(f"  Prepared {len(recipe_rows)} recipe records")
    print(f"  Inserting recipes...")

    BATCH = 50
    inserted = []
    for i in range(0, len(recipe_rows), BATCH):
        batch = recipe_rows[i:i+BATCH]
        r = requests.post(
            f"{SUPABASE_URL}/rest/v1/recipes",
            headers=HEADERS, json=batch, timeout=30
        )
        if r.status_code in (200, 201):
            inserted.extend(r.json())
            print(f"  Recipes: {min(i+BATCH, len(recipe_rows))}/{len(recipe_rows)}...", end="\r")
        else:
            print(f"\n  [X] {r.status_code}: {r.text[:200]}")

    print(f"\n  [+] {len(inserted)} recipes inserted")

    # Insert equipment requirements for each recipe
    # Indian recipes primarily need gas stove; many need pressure cooker
    PRESSURE_KEYWORDS = [
        "dal", "rajma", "chana", "chole", "biryani", "pulao", "khichdi",
        "meat curry", "chicken curry", "mutton", "nihari", "haleem"
    ]

    if gas_id and inserted:
        equip_rows = []
        for recipe in inserted:
            equip_rows.append({
                "recipe_id":    recipe["id"],
                "equipment_id": gas_id,
                "is_required":  True,
            })
            # Add pressure cooker for relevant recipes
            name_lower = recipe["name"].lower()
            if pressure_id and any(k in name_lower for k in PRESSURE_KEYWORDS):
                equip_rows.append({
                    "recipe_id":    recipe["id"],
                    "equipment_id": pressure_id,
                    "is_required":  False,  # helpful but not essential
                })

        print(f"  Inserting {len(equip_rows)} equipment links...")
        equip_inserted = 0
        for i in range(0, len(equip_rows), 100):
            batch = equip_rows[i:i+100]
            r = requests.post(
                f"{SUPABASE_URL}/rest/v1/recipe_equipment",
                headers={**HEADERS, "Prefer": "resolution=merge-duplicates"},
                json=batch, timeout=30
            )
            if r.status_code in (200, 201):
                equip_inserted += len(batch)

        print(f"  [+] {equip_inserted} equipment links inserted")

    # Summary
    veg_count   = sum(1 for r in recipe_rows if r["is_vegetarian"])
    vegan_count = sum(1 for r in recipe_rows if r["is_vegan"])
    print(f"\n  Summary:")
    print(f"    Vegetarian recipes:  {veg_count}")
    print(f"    Vegan recipes:       {vegan_count}")
    print(f"    Non-veg recipes:     {len(recipe_rows) - veg_count}")

print("\n" + "="*50)
print("  VITAE — INDB Indian Recipe Import")
print("="*50 + "\n")
import_indb()
print("\n  INDB import complete.\n")
