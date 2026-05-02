"""
VITAE — IFCT 2017 Indian Foods Import Script
=============================================
Source: Indian Food Composition Tables 2017
        National Institute of Nutrition, Hyderabad
        ICMR — Ministry of Health & Family Welfare, Govt of India
License: ICMR Open Use — credit required

This script uses the ifct2017 npm package which has all 528 Indian
foods as structured JSON — no manual download needed.

SETUP:
  node must be installed. Download from: https://nodejs.org
  Then run: npm install ifct2017

Usage: python scripts/import_ifct.py
"""

import os, sys, json, csv, subprocess, requests, tempfile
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

# ── IFCT food group → our culinary role ──────────────────────────────────────
IFCT_ROLE_MAP = {
    "A": "GRAIN",        # Cereals and Millets
    "B": "LEGUME",       # Grain Legumes
    "C": "LEAFY",        # Green Leafy Vegetables
    "D": "VEGETABLE",    # Other Vegetables
    "E": "FRUIT",        # Fruits
    "F": "GRAIN",        # Roots and Tubers (closest is grain/starch)
    "G": "HERB_SPICE",   # Condiments and Spices
    "H": "NUT_SEED",     # Nuts and Oil Seeds
    "I": "SWEETENER",    # Sugars
    "J": "VEGETABLE",    # Mushrooms
    "K": "GRAIN",        # Miscellaneous
    "L": "DAIRY",        # Milk and Milk Products
    "M": "PROTEIN_A",    # Egg and Egg Products
    "N": "PROTEIN_A",    # Poultry
    "O": "PROTEIN_A",    # Animal Meat
    "P": "PROTEIN_A",    # Marine Fish
    "Q": "PROTEIN_A",    # Marine Shellfish
    "R": "PROTEIN_A",    # Marine Mollusks
    "S": "PROTEIN_A",    # Fresh Water Fish and Shellfish
    "T": "FAT_OIL",      # Edible Oils and Fats
}

# ── JS script to extract IFCT data ───────────────────────────────────────────
# No JS extractor needed — we read the CSV directly
EXTRACTOR_JS = None

def check_node():
    try:
        result = subprocess.run(["node", "--version"],
                                capture_output=True, text=True, timeout=10)
        if result.returncode == 0:
            print(f"  Node.js: {result.stdout.strip()}")
            return True
    except FileNotFoundError:
        pass
    print("  [X] Node.js not found.")
    print("  Download from: https://nodejs.org (LTS version)")
    return False

def install_ifct():
    base = Path(__file__).parent.parent
    node_modules = base / "node_modules" / "ifct2017"

    if node_modules.exists():
        print("  ifct2017 already installed")
        return True

    print("  Installing ifct2017 npm package...")
    result = subprocess.run(
        ["npm", "install", "ifct2017"],
        cwd=str(base),
        capture_output=True, text=True, timeout=120
    )
    if result.returncode == 0:
        print("  [+] ifct2017 installed")
        return True
    else:
        print(f"  [X] npm install failed: {result.stderr[:200]}")
        return False

def extract_ifct_data():
    """Read IFCT data directly from the CSV file in the npm package."""
    base = Path(__file__).parent.parent
    csv_path = base / "node_modules" / "@ifct2017" / "compositions" / "index.csv"

    if not csv_path.exists():
        print(f"  [X] IFCT CSV not found at: {csv_path}")
        print("  Run: npm install ifct2017")
        return None

    result = []

    with open(csv_path, encoding="utf-8") as f:
        reader = csv.DictReader(f)

        # The CSV headers contain both name and code separated by "; "
        # e.g. "Food Code; code", "Food Name; name", "Iron (Fe); fe"
        # We need to build a mapping from field code to column header
        fieldnames = reader.fieldnames
        code_to_col = {}
        for col in fieldnames:
            if "; " in col:
                parts = col.split("; ")
                field_code = parts[-1].strip()
                code_to_col[field_code] = col

        def get_val(row, field_code):
            col = code_to_col.get(field_code)
            if not col:
                return None
            val = row.get(col, "").strip()
            if val in ("", "0", "null", "NULL"):
                return None
            try:
                return round(float(val), 4)
            except ValueError:
                return None

        for row in reader:
            code_col = code_to_col.get("code", "Food Code; code")
            name_col = code_to_col.get("name", "Food Name; name")
            scie_col = code_to_col.get("scie", "Scientific Name; scie")
            lang_col = code_to_col.get("lang", "Local Name; lang")
            grup_col = code_to_col.get("grup", "Food Group; grup")

            code = row.get(code_col, "").strip().strip('"')
            name = row.get(name_col, "").strip().strip('"')
            scie = row.get(scie_col, "").strip().strip('"')
            lang = row.get(lang_col, "").strip().strip('"')
            grup = row.get(grup_col, "").strip().strip('"')

            if not code or not name:
                continue

            # Energy in IFCT is in kJ — convert to kcal (divide by 4.184)
            energy_kj = get_val(row, "enerc")
            calories = round(energy_kj / 4.184, 2) if energy_kj else None

            # Vitamin B12 — use vitb field (total B vitamins) as proxy
            # IFCT doesn't have a direct B12 field in this version
            vitb12 = get_val(row, "vitb12") or get_val(row, "vitb")

            # Folate — use folsum (total folates)
            folate = get_val(row, "folsum")

            # Vitamin A — use vita (total) or retol (retinol)
            vita = get_val(row, "vita") or get_val(row, "retol")

            result.append({
                "code":           code,
                "name":           name,
                "scientific_name": scie or None,
                "local_names":    lang or None,
                "group":          code[0] if code else "K",
                "group_name":     grup,
                "calories_kcal":  calories,
                "protein_g":      get_val(row, "protcnt"),
                "carbohydrate_g": get_val(row, "choavldf"),
                "fat_g":          get_val(row, "fatce"),
                "fibre_g":        get_val(row, "fibtg"),
                "iron_mg":        get_val(row, "fe"),
                "calcium_mg":     get_val(row, "ca"),
                "vitamin_c_mg":   get_val(row, "vitc"),
                "vitamin_a_mcg":  vita,
                "vitamin_b12_mcg": vitb12,
                "folate_mcg":     folate,
            })

    print(f"  Extracted {len(result)} Indian foods from IFCT 2017 CSV")
    return result

def get_role_ids():
    r = requests.get(
        f"{SUPABASE_URL}/rest/v1/culinary_roles?select=id,code",
        headers=HEADERS, timeout=10
    )
    return {row["code"]: row["id"] for row in r.json()} if r.status_code == 200 else {}

def get_source_id():
    r = requests.get(
        f"{SUPABASE_URL}/rest/v1/data_sources?code=eq.IFCT&select=id",
        headers=HEADERS, timeout=10
    )
    return r.json()[0]["id"] if r.status_code == 200 and r.json() else None

def parse_local_names(lang_str):
    """
    IFCT local names are in format:
    "A. Ahnaros; B. Anarasa; G. Anenas; H. Ananas; Kan. Ananas; Tel. Anasa pandu"
    We parse this into a JSON object keyed by language code.
    """
    if not lang_str:
        return {}

    lang_map = {
        "A.": "as",   # Assamese
        "B.": "bn",   # Bengali
        "G.": "gu",   # Gujarati
        "H.": "hi",   # Hindi
        "Kan.": "kn", # Kannada
        "Kash.": "ks",# Kashmiri
        "Kh.": "kh",  # Khasi
        "Kon.": "kok",# Konkani
        "Mal.": "ml", # Malayalam
        "M.": "mni",  # Manipuri
        "O.": "or",   # Odia
        "P.": "pa",   # Punjabi
        "Tam.": "ta", # Tamil
        "Tel.": "te", # Telugu
        "U.": "ur",   # Urdu
        "Mar.": "mr", # Marathi
        "Sin.": "si", # Sinhala
    }

    result = {}
    parts = [p.strip() for p in lang_str.split(";")]
    for part in parts:
        for prefix, code in lang_map.items():
            if part.startswith(prefix):
                name = part[len(prefix):].strip()
                if name:
                    result[code] = name
                break
    return result

def import_ifct():
    role_ids  = get_role_ids()
    source_id = get_source_id()

    if not role_ids:
        print("  [X] Could not fetch role IDs")
        return
    if not source_id:
        print("  [X] IFCT not found in data_sources")
        return

    ifct_data = extract_ifct_data()
    if not ifct_data:
        return

    foods_batch   = []
    nutrition_batch = []

    for food in ifct_data:
        group_code = food.get("group", "K")
        # Also try mapping by group name if code map fails
        group_name = food.get("group_name", "")
        role_code  = IFCT_ROLE_MAP.get(group_code, "VEGETABLE")
        role_id    = role_ids.get(role_code, role_ids.get("VEGETABLE"))

        local_names = parse_local_names(food.get("local_names"))

        food_row = {
            "source_id":        source_id,
            "source_food_id":   food["code"],
            "name_en":          food["name"],
            "name_local":       local_names,
            "culinary_role_id": role_id,
            "food_group":       food.get("group_name", f"ifct_group_{group_code}"),
            "description":      food.get("scientific_name"),
            "is_raw":           True,
            "is_active":        True,
        }
        foods_batch.append(food_row)

    print(f"  Inserting {len(foods_batch)} Indian foods...")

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
            print(f"  Foods: {min(i+BATCH, len(foods_batch))}/{len(foods_batch)}...", end="\r")
        else:
            print(f"\n  [X] Batch failed: {r.status_code} — {r.text[:150]}")

    print(f"\n  [+] {len(inserted_foods)} Indian foods inserted")

    # Insert nutrition
    food_id_map = {f["source_food_id"]: f["id"] for f in inserted_foods if "id" in f}
    nutr_batch = []

    for food in ifct_data:
        db_id = food_id_map.get(food["code"])
        if not db_id:
            continue

        nutr_row = {
            "food_id":        db_id,
            "per_grams":      100,
            "source_id":      source_id,
            "calories_kcal":  None,
            "protein_g":      None,
            "carbohydrate_g": None,
            "fat_g":          None,
            "fibre_g":        None,
            "iron_mg":        None,
            "calcium_mg":     None,
            "vitamin_c_mg":   None,
            "vitamin_a_mcg":  None,
            "vitamin_b12_mcg": None,
            "folate_mcg":     None,
        }
        for field in ["calories_kcal","protein_g","carbohydrate_g","fat_g",
                      "fibre_g","iron_mg","calcium_mg","vitamin_c_mg",
                      "vitamin_a_mcg","vitamin_b12_mcg","folate_mcg"]:
            val = food.get(field)
            try:
                nutr_row[field] = round(float(val), 4) if val is not None else None
            except (ValueError, TypeError):
                nutr_row[field] = None
        nutr_batch.append(nutr_row)

    nutr_inserted = 0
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

    print(f"\n  [+] {nutr_inserted} nutrition records inserted")


# ── Run ───────────────────────────────────────────────────────────────────────
print("\n" + "=" * 50)
print("  VITAE — IFCT 2017 Indian Foods Import")
print("=" * 50 + "\n")

if not check_node():
    sys.exit(1)

if not install_ifct():
    sys.exit(1)

import_ifct()

print("\n  IFCT import complete.\n")
