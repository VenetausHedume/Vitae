"""
VITAE — Australia AFCD Import Script (v2)
==========================================
Reads two files:
  - AFCD Release 3 - Food Details.xlsx    (names, groups, food IDs)
  - AFCD Release 3 - Nutrient profiles.xlsx (nutrient values per food)

Source: Food Standards Australia New Zealand (FSANZ)
License: CC BY 3.0 AU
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
    "Prefer": "resolution=merge-duplicates"
}

try:
    import openpyxl
except ImportError:
    os.system("python -m pip install openpyxl")
    import openpyxl

BASE      = Path(__file__).parent.parent
AFCD_DIR  = BASE / "data-sources" / "afcd"
FOOD_FILE = AFCD_DIR / "AFCD Release 3 - Food Details.xlsx"
NUTR_FILE = AFCD_DIR / "AFCD Release 3 - Nutrient profiles.xlsx"

AFCD_ROLE_MAP = {
    "Cereal products and dishes":    "GRAIN",
    "Fats and oils":                 "FAT_OIL",
    "Fish and seafood":              "PROTEIN_A",
    "Fruit products and dishes":     "FRUIT",
    "Fruits":                        "FRUIT",
    "Legumes and pulses":            "LEGUME",
    "Meat, poultry and game":        "PROTEIN_A",
    "Milk products and dishes":      "DAIRY",
    "Miscellaneous":                 "VEGETABLE",
    "Nuts and seeds":                "NUT_SEED",
    "Vegetables":                    "VEGETABLE",
    "Vegetable products and dishes": "VEGETABLE",
    "Sugar products and dishes":     "SWEETENER",
    "Snack foods":                   "GRAIN",
    "Beverages":                     "LIQUID",
    "Soups, stocks and sauces":      "LIQUID",
    "Eggs":                          "PROTEIN_A",
    "Herbs and spices":              "HERB_SPICE",
}

def safe_float(val):
    if val is None:
        return None
    s = str(val).strip()
    if s in ("", "-", "N/A", "N", "Tr", "tr", "0"):
        return None
    try:
        return round(float(s.replace(",", "")), 4)
    except (ValueError, TypeError):
        return None

def read_sheet(filepath, sheet_name=None):
    """Read a specific sheet from Excel file, return (headers, rows)."""
    wb = openpyxl.load_workbook(filepath, read_only=True, data_only=True)

    if sheet_name and sheet_name in wb.sheetnames:
        ws = wb[sheet_name]
    else:
        # Skip cover/contents sheets, find the data sheet
        for name in wb.sheetnames:
            if name.lower() not in ("contents", "cover", "readme", "about"):
                ws = wb[name]
                break
        else:
            ws = wb.active

    rows = list(ws.iter_rows(values_only=True))
    wb.close()
    if not rows:
        return [], []

    # Find the actual header row — look for row with multiple non-empty cells
    for i, row in enumerate(rows):
        non_empty = sum(1 for c in row if c is not None and str(c).strip())
        if non_empty >= 3:
            headers = [str(c or "").strip() for c in row]
            return headers, rows[i+1:]
    return [], []

def find_col(headers, *keywords):
    """Find column index matching any of the keywords (case-insensitive)."""
    for kw in keywords:
        for i, h in enumerate(headers):
            if kw.lower() in h.lower():
                return i
    return None

def get_role_ids():
    r = requests.get(f"{SUPABASE_URL}/rest/v1/culinary_roles?select=id,code", headers=HEADERS, timeout=10)
    return {row["code"]: row["id"] for row in r.json()} if r.status_code == 200 else {}

def ensure_source_id():
    r = requests.get(f"{SUPABASE_URL}/rest/v1/data_sources?code=eq.AFCD&select=id", headers=HEADERS, timeout=10)
    if r.status_code == 200 and r.json():
        return r.json()[0]["id"]
    # Insert if missing
    requests.post(f"{SUPABASE_URL}/rest/v1/data_sources", headers=HEADERS, json=[{
        "code": "AFCD", "full_name": "Australian Food Composition Database Release 3",
        "authority": "Food Standards Australia New Zealand", "country": "AU",
        "url": "https://www.foodstandards.gov.au/science-data/food-nutrient-databases/afcd",
        "license": "CC BY 3.0 AU", "last_updated": "2023-01-01"
    }], timeout=10)
    r2 = requests.get(f"{SUPABASE_URL}/rest/v1/data_sources?code=eq.AFCD&select=id", headers=HEADERS, timeout=10)
    return r2.json()[0]["id"] if r2.json() else None

def import_afcd():
    print("  Reading Food Details file...")
    food_headers, food_rows = read_sheet(FOOD_FILE, 'Food details')
    print(f"  Food Details columns: {food_headers[:8]}")

    # Find key columns in food details
    id_col    = find_col(food_headers, "public food key", "food id", "foodid")
    name_col  = find_col(food_headers, "food name", "name", "description")
    group_col = find_col(food_headers, "major food group", "food group", "group")

    print(f"  ID col: {id_col}, Name col: {name_col}, Group col: {group_col}")

    # Build food info dict keyed by food ID
    food_info = {}
    for row in food_rows:
        if not row or (id_col is not None and not row[id_col]):
            continue
        fid   = str(row[id_col] if id_col is not None else "").strip()
        name  = str(row[name_col] if name_col is not None else "").strip()
        group = str(row[group_col] if group_col is not None else "").strip()
        if fid and name:
            food_info[fid] = {"name": name, "group": group}

    print(f"  Found {len(food_info)} foods in Food Details")

    print("  Reading Nutrient Profiles file...")
    nutr_headers, nutr_rows = read_sheet(NUTR_FILE, 'All solids & liquids per 100 g')
    print(f"  Nutrient Profiles columns: {nutr_headers[:10]}")

    # Find nutrient columns
    nid_col    = find_col(nutr_headers, "public food key", "food id", "foodid")
    kcal_col   = find_col(nutr_headers, "energy, with dietary fibre (kj)", "energy (kj)", "energy")
    prot_col   = find_col(nutr_headers, "protein")
    fat_col    = find_col(nutr_headers, "total fat", "fat, total", "fat")
    carb_col   = find_col(nutr_headers, "available carbohydrates", "carbohydrate")
    fibre_col  = find_col(nutr_headers, "dietary fibre", "fibre", "fiber")
    iron_col   = find_col(nutr_headers, "iron")
    calc_col   = find_col(nutr_headers, "calcium")
    vitc_col   = find_col(nutr_headers, "vitamin c", "ascorbic")
    vita_col   = find_col(nutr_headers, "vitamin a retinol", "retinol equiv", "vitamin a")
    b12_col    = find_col(nutr_headers, "vitamin b12", "cobalamin")
    fol_col    = find_col(nutr_headers, "total folates", "folate")

    print(f"  Energy col: {kcal_col}, Protein col: {prot_col}, Fat col: {fat_col}")

    # Build nutrient dict keyed by food ID
    nutr_info = {}
    for row in nutr_rows:
        if not row or (nid_col is not None and not row[nid_col]):
            continue
        fid = str(row[nid_col] if nid_col is not None else "").strip()
        if not fid:
            continue

        # AFCD uses kJ — convert to kcal
        kj   = safe_float(row[kcal_col] if kcal_col is not None else None)
        kcal = round(kj / 4.184, 2) if kj else None

        nutr_info[fid] = {
            "calories_kcal":   kcal,
            "protein_g":       safe_float(row[prot_col] if prot_col is not None else None),
            "fat_g":           safe_float(row[fat_col] if fat_col is not None else None),
            "carbohydrate_g":  safe_float(row[carb_col] if carb_col is not None else None),
            "fibre_g":         safe_float(row[fibre_col] if fibre_col is not None else None),
            "iron_mg":         safe_float(row[iron_col] if iron_col is not None else None),
            "calcium_mg":      safe_float(row[calc_col] if calc_col is not None else None),
            "vitamin_c_mg":    safe_float(row[vitc_col] if vitc_col is not None else None),
            "vitamin_a_mcg":   safe_float(row[vita_col] if vita_col is not None else None),
            "vitamin_b12_mcg": safe_float(row[b12_col] if b12_col is not None else None),
            "folate_mcg":      safe_float(row[fol_col] if fol_col is not None else None),
        }

    print(f"  Found nutrients for {len(nutr_info)} foods")

    role_ids  = get_role_ids()
    source_id = ensure_source_id()
    default_role = role_ids.get("VEGETABLE")

    # Build food + nutrition records
    foods_batch = []
    nutr_batch  = []
    NUTR_FIELDS = ["calories_kcal","protein_g","carbohydrate_g","fat_g",
                   "fibre_g","iron_mg","calcium_mg","vitamin_c_mg",
                   "vitamin_a_mcg","vitamin_b12_mcg","folate_mcg"]

    for fid, info in food_info.items():
        role_code = AFCD_ROLE_MAP.get(info["group"], "VEGETABLE")
        role_id   = role_ids.get(role_code, default_role)

        foods_batch.append({
            "source_id":        source_id,
            "source_food_id":   fid,
            "name_en":          info["name"],
            "name_local":       {},
            "culinary_role_id": role_id,
            "food_group":       info["group"][:50] if info["group"] else None,
            "is_raw":           True,
            "is_active":        True,
        })

        n = nutr_info.get(fid, {})
        nutr_row = {"source_food_id_temp": fid, "per_grams": 100, "source_id": source_id}
        for field in NUTR_FIELDS:
            nutr_row[field] = n.get(field, None)
        nutr_batch.append(nutr_row)

    print(f"  Inserting {len(foods_batch)} Australian foods...")
    BATCH = 50
    inserted_foods = []

    for i in range(0, len(foods_batch), BATCH):
        batch = foods_batch[i:i+BATCH]
        r = requests.post(
            f"{SUPABASE_URL}/rest/v1/foods",
            headers={**HEADERS, "Prefer": "return=representation,resolution=merge-duplicates"},
            json=batch, timeout=30
        )
        if r.status_code in (200, 201):
            inserted_foods.extend(r.json())
            print(f"  Foods: {min(i+BATCH, len(foods_batch))}/{len(foods_batch)}...", end="\r")
        else:
            print(f"\n  [X] {r.status_code} — {r.text[:150]}")

    print(f"\n  [+] {len(inserted_foods)} foods inserted")

    food_id_map = {f["source_food_id"]: f["id"] for f in inserted_foods if "id" in f}
    nutr_records = []
    for n in nutr_batch:
        temp = n.pop("source_food_id_temp")
        db_id = food_id_map.get(temp)
        if not db_id:
            continue
        n["food_id"] = db_id
        nutr_records.append(n)

    nutr_inserted = 0
    for i in range(0, len(nutr_records), BATCH):
        batch = nutr_records[i:i+BATCH]
        r = requests.post(
            f"{SUPABASE_URL}/rest/v1/food_nutrition",
            headers={**HEADERS, "Prefer": "resolution=merge-duplicates"},
            json=batch, timeout=30
        )
        if r.status_code in (200, 201):
            nutr_inserted += len(batch)
            print(f"  Nutrition: {min(i+BATCH, len(nutr_records))}/{len(nutr_records)}...", end="\r")

    print(f"\n  [+] {nutr_inserted} nutrition records inserted")

print("\n" + "="*50)
print("  VITAE — Australia AFCD Import")
print("="*50 + "\n")
import_afcd()
print("\n  AFCD import complete.\n")
