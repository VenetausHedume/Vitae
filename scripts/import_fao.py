"""
VITAE — FAO/INFOODS BioFoodComp Import Script
===============================================
Source: FAO/INFOODS Food Composition Database for Biodiversity v4.0
Authority: Food and Agriculture Organization — United Nations
License: FAO Open License — free for non-commercial use with attribution
URL: https://www.fao.org/infoods/infoods/tables-and-databases/faoinfoods-databases/en/

Covers: Africa, SE Asia, Latin America, Pacific Islands, Middle East —
foods not covered by USDA, IFCT, or AFCD.

Usage: python scripts/import_fao.py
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

BASE     = Path(__file__).parent.parent
FAO_FILE = BASE / "data-sources" / "fao" / "BioFoodComp4.0.xlsx"

# Sheet name → culinary role mapping
SHEET_ROLE_MAP = {
    "01 Cereals":                   "GRAIN",
    "02 Starchy Roots & Tubers":    "GRAIN",
    "03 Legumes":                   "LEGUME",
    "04 Nuts & Seeds":              "NUT_SEED",
    "05 Vegetables":                "VEGETABLE",
    "06 Fruits":                    "FRUIT",
    "07 Meat":                      "PROTEIN_A",
    "08 Eggs":                      "PROTEIN_A",
    "09 Fish & Shellfish":          "PROTEIN_A",
    "10_Milk":                      "DAIRY",
    "11 Herbs & Spices":            "HERB_SPICE",
    "12 Miscellaneous":             "VEGETABLE",
}

# Skip these sheets — not food data
SKIP_SHEETS = {"Copyright", "Codes", "Components", "Bibliography",
               "09 Fish & Shellfish_Fatty acids"}

def safe_float(val):
    if val is None:
        return None
    s = str(val).strip()
    if s in ("", "-", "N/A", "N", "Tr", "tr", "nd", "ND", "0"):
        return None
    try:
        return round(float(s.replace(",", "")), 4)
    except (ValueError, TypeError):
        return None

def find_col(headers, *keywords):
    for kw in keywords:
        for i, h in enumerate(headers):
            if kw.lower() in h.lower():
                return i
    return None

def get_role_ids():
    r = requests.get(f"{SUPABASE_URL}/rest/v1/culinary_roles?select=id,code",
                     headers=HEADERS, timeout=10)
    return {row["code"]: row["id"] for row in r.json()} if r.status_code == 200 else {}

def ensure_source_id():
    r = requests.get(f"{SUPABASE_URL}/rest/v1/data_sources?code=eq.FAO&select=id",
                     headers=HEADERS, timeout=10)
    if r.status_code == 200 and r.json():
        return r.json()[0]["id"]
    requests.post(f"{SUPABASE_URL}/rest/v1/data_sources", headers=HEADERS, json=[{
        "code": "FAO",
        "full_name": "FAO/INFOODS Food Composition Database for Biodiversity v4.0",
        "authority": "Food and Agriculture Organization of the United Nations",
        "country": None,
        "url": "https://www.fao.org/infoods/infoods/tables-and-databases/faoinfoods-databases/en/",
        "license": "FAO Open License",
        "last_updated": "2023-01-01"
    }], timeout=10)
    r2 = requests.get(f"{SUPABASE_URL}/rest/v1/data_sources?code=eq.FAO&select=id",
                      headers=HEADERS, timeout=10)
    return r2.json()[0]["id"] if r2.json() else None

def import_fao():
    if not FAO_FILE.exists():
        print(f"  [X] File not found: {FAO_FILE}")
        return

    role_ids  = get_role_ids()
    source_id = ensure_source_id()
    default_role = role_ids.get("VEGETABLE")

    wb = openpyxl.load_workbook(FAO_FILE, read_only=True, data_only=True)

    NUTR_FIELDS = ["calories_kcal","protein_g","carbohydrate_g","fat_g",
                   "fibre_g","iron_mg","calcium_mg","vitamin_c_mg",
                   "vitamin_a_mcg","vitamin_b12_mcg","folate_mcg"]

    BATCH = 50
    total_foods = 0
    total_nutr  = 0

    for sheet_name in wb.sheetnames:
        if sheet_name in SKIP_SHEETS:
            continue

        role_code = SHEET_ROLE_MAP.get(sheet_name, "VEGETABLE")
        role_id   = role_ids.get(role_code, default_role)

        ws   = wb[sheet_name]
        rows = list(ws.iter_rows(values_only=True))

        if not rows:
            continue

        # Find header row — look for row with "food name" or "scientific name"
        header_idx = None
        headers    = []
        for i, row in enumerate(rows[:20]):
            row_str = " ".join(str(c or "").lower() for c in row)
            if any(kw in row_str for kw in ["food name", "scientific name", "country"]):
                headers    = [str(c or "").strip() for c in row]
                header_idx = i
                break

        if header_idx is None:
            print(f"  [!] Could not find header in sheet: {sheet_name}")
            continue

        # Map columns
        name_col   = find_col(headers, "food name in english", "food name", "name")
        sci_col    = find_col(headers, "scientific name", "scientific", "species")
        country_col= find_col(headers, "country", "origin", "region")
        energy_col = find_col(headers, "energy", "enerc", "kcal", "kj")
        prot_col   = find_col(headers, "protein", "prot")
        fat_col    = find_col(headers, "fat", "lipid")
        carb_col   = find_col(headers, "carbohydrate", "carb", "cho")
        fibre_col  = find_col(headers, "fibre", "fiber", "dietary")
        iron_col   = find_col(headers, "iron", " fe ")
        calc_col   = find_col(headers, "calcium", " ca ")
        vitc_col   = find_col(headers, "vitamin c", "ascorbic", "vitc")
        vita_col   = find_col(headers, "vitamin a", "retinol", "vita")
        b12_col    = find_col(headers, "b12", "cobalamin", "vitb12")
        fol_col    = find_col(headers, "folate", "folic", "fol")

        if name_col is None:
            print(f"  [!] No name column in: {sheet_name} — headers: {headers[:6]}")
            continue

        foods_batch = []
        nutr_batch  = []
        seen_names  = set()

        for row in rows[header_idx + 1:]:
            if not row or not row[name_col]:
                continue

            name = str(row[name_col] or "").strip()
            if not name or name.lower() in ("food name", "name"):
                continue

            # Deduplicate by name within this sheet
            if name in seen_names:
                continue
            seen_names.add(name)

            country = str(row[country_col] or "").strip() if country_col is not None else ""
            source_fid = f"FAO_{sheet_name[:3]}_{name[:40]}"

            foods_batch.append({
                "source_id":        source_id,
                "source_food_id":   source_fid,
                "name_en":          name,
                "name_local":       {},
                "culinary_role_id": role_id,
                "food_group":       sheet_name,
                "description":      f"Origin: {country}" if country else None,
                "is_raw":           True,
                "is_active":        True,
            })

            # Energy — try to detect if kJ and convert
            raw_energy = safe_float(row[energy_col] if energy_col is not None else None)
            # FAO BioFoodComp uses kJ
            kcal = round(raw_energy / 4.184, 2) if raw_energy and raw_energy > 100 else raw_energy

            nutr_row = {"source_food_id_temp": source_fid, "per_grams": 100, "source_id": source_id}
            for field, col in [
                ("calories_kcal",   kcal),
                ("protein_g",       safe_float(row[prot_col] if prot_col is not None else None)),
                ("fat_g",           safe_float(row[fat_col] if fat_col is not None else None)),
                ("carbohydrate_g",  safe_float(row[carb_col] if carb_col is not None else None)),
                ("fibre_g",         safe_float(row[fibre_col] if fibre_col is not None else None)),
                ("iron_mg",         safe_float(row[iron_col] if iron_col is not None else None)),
                ("calcium_mg",      safe_float(row[calc_col] if calc_col is not None else None)),
                ("vitamin_c_mg",    safe_float(row[vitc_col] if vitc_col is not None else None)),
                ("vitamin_a_mcg",   safe_float(row[vita_col] if vita_col is not None else None)),
                ("vitamin_b12_mcg", safe_float(row[b12_col] if b12_col is not None else None)),
                ("folate_mcg",      safe_float(row[fol_col] if fol_col is not None else None)),
            ]:
                nutr_row[field] = col if field != "calories_kcal" else kcal
            nutr_batch.append(nutr_row)

        if not foods_batch:
            print(f"  [!] No foods parsed from: {sheet_name} (empty or incomplete)")
            continue

        # Insert foods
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

        total_foods += len(inserted_foods)
        food_id_map = {f["source_food_id"]: f["id"] for f in inserted_foods if "id" in f}

        # Insert nutrition
        nutr_records = []
        for n in nutr_batch:
            temp  = n.pop("source_food_id_temp")
            db_id = food_id_map.get(temp)
            if not db_id:
                continue
            n["food_id"] = db_id
            nutr_records.append(n)

        for i in range(0, len(nutr_records), BATCH):
            batch = nutr_records[i:i+BATCH]
            r = requests.post(
                f"{SUPABASE_URL}/rest/v1/food_nutrition",
                headers={**HEADERS, "Prefer": "resolution=merge-duplicates"},
                json=batch, timeout=30
            )
            if r.status_code in (200, 201):
                total_nutr += len(batch)

        print(f"  {sheet_name:<35} {len(inserted_foods)} foods")

    wb.close()
    print(f"\n  [+] {total_foods} FAO foods inserted")
    print(f"  [+] {total_nutr} nutrition records inserted")

print("\n" + "="*50)
print("  VITAE — FAO/INFOODS BioFoodComp Import")
print("="*50 + "\n")
import_fao()
print("\n  FAO import complete.\n")
