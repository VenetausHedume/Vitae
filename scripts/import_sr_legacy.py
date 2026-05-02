"""
VITAE — Import USDA SR Legacy Foods
====================================
SR Legacy is the source database that FNDDS pulls ingredient data from.
By importing it, every FNDDS sr_code will map to a food in our database
with full nutrition data.

This is the same pattern as the USDA Foundation Foods import we did before,
just for the SR Legacy dataset.
"""
import os, csv, requests, time
from dotenv import load_dotenv
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

load_dotenv()
URL = os.getenv("SUPABASE_URL")
KEY = os.getenv("SUPABASE_SERVICE_KEY")
BATCH = 100

session = requests.Session()
retries = Retry(total=5, backoff_factor=2, status_forcelist=[502, 503, 504])
session.mount("https://", HTTPAdapter(max_retries=retries, pool_connections=2, pool_maxsize=2))

HDRS = {
    "apikey": KEY,
    "Authorization": f"Bearer {KEY}",
    "Content-Type": "application/json",
    "Prefer": "resolution=merge-duplicates,return=representation",
}
HDRS_GET = {"apikey": KEY, "Authorization": f"Bearer {KEY}"}

# SR Legacy uses the new FDC nutrient IDs
NUTRIENT_IDS = {
    "1008": "calories_kcal",     # Energy
    "1003": "protein_g",         # Protein
    "1004": "fat_g",             # Total fat
    "1005": "carbohydrate_g",    # Carbohydrate
    "1079": "fibre_g",           # Fiber, total dietary
    "1087": "calcium_mg",        # Calcium
    "1089": "iron_mg",           # Iron
    "1162": "vitamin_c_mg",      # Vitamin C
    "1106": "vitamin_a_mcg",     # Vitamin A RAE
    "1177": "folate_mcg",        # Folate total
    "1178": "vitamin_b12_mcg",   # B12
}


def api_get(path):
    for attempt in range(5):
        try:
            return session.get(f"{URL}/rest/v1/{path}", headers=HDRS_GET, timeout=30)
        except Exception:
            time.sleep(3 * (attempt + 1))
    return None


def api_post(path, data):
    for attempt in range(5):
        try:
            return session.post(f"{URL}/rest/v1/{path}", headers=HDRS, json=data, timeout=60)
        except Exception:
            time.sleep(3 * (attempt + 1))
    return None


def classify_role(name):
    """Assign culinary_role_id 1-12 based on food name."""
    n = name.lower()
    if any(w in n for w in ["salt", "spice", "cinnamon", "curry", "garam", "masala",
        "basil", "thyme", "oregano", "rosemary", "paprika", "saffron", "vinegar",
        "mustard pow", "fennel seed", "bay leaf", "vanilla", "caper", "ginger, ground",
        "shallot", "ajwain", "agar", "yeast", "balsamic", "anise", "sauce,",
        "ketchup", "dressing", "worcestershire", "soy sauce", "puree"]):
        return 10
    if any(w in n for w in ["sugar", "honey", "syrup", "chocolate", "candy", "candies",
        "ice cream", "jam,", "jelly", "marmalade"]):
        return 12
    if any(w in n for w in ["cheese", "milk", "cream,", "cream ", "yogurt", "yoghurt",
        "whey", "buttermilk", "mayonnaise", "sour cream", "ricotta", "mozzarella"]):
        return 7
    if any(w in n for w in ["oil,", "oil ", "butter,", "butter ", "ghee", "margarine",
        "lard", "shortening"]):
        return 8
    if any(w in n for w in ["chicken", "lamb", "mutton", "bacon", "ham,", "ham ",
        "pork", "salami", "sausage", "beef", "turkey", "veal", "duck", "goose",
        "fish", "tuna", "salmon", "shrimp", "crab", "lobster", "egg,"]):
        return 6
    if any(w in n for w in ["flour", "rice", "bread", "pasta", "oat", "wheat", "cereal",
        "couscous", "buckwheat", "sago", "porridge", "biscuit", "cracker",
        "tortilla", "noodle", "barley", "quinoa", "millet"]):
        return 1
    if any(w in n for w in ["bean", "chickpea", "lentil", "pea,", "peas,", "tofu",
        "soy", "peanut", "groundnut", "mung"]):
        return 2
    if any(w in n for w in ["nut", "almond", "hazelnut", "walnut", "cashew", "pistachio",
        "pecan", "macadamia", "brazil nut", "chia", "flax", "sesame seed", "sunflower seed"]):
        return 9
    if any(w in n for w in ["apple", "banana", "berry", "blueberr", "cherry", "grape",
        "kiwi", "lemon", "mango", "melon", "orange", "pear", "pineapple", "raspberry",
        "cranberry", "fruit", "papaya", "guava", "fig", "date", "raisin"]):
        return 5
    if any(w in n for w in ["kale", "watercress", "spinach", "lettuce", "arugula",
        "collard", "chard", "endive", "cabbage"]):
        return 3
    if any(w in n for w in ["broccoli", "onion", "tomato", "corn", "sweetcorn", "olive",
        "pickle", "beetroot", "beet", "turnip", "carrot", "potato", "pumpkin",
        "squash", "zucchini", "cucumber", "celery", "asparagus", "eggplant", "mushroom",
        "pepper, bell", "pepper, sweet", "garlic"]):
        return 4
    if any(w in n for w in ["juice", "tea,", "tea ", "coffee", "cola", "cocoa",
        "water,", "water ", "drink", "wine", "beer", "spirits"]):
        return 11
    return 4  # default vegetable


def safe_float(val):
    if val is None or val == "":
        return None
    try:
        return round(float(val), 4)
    except (ValueError, TypeError):
        return None


def get_or_create_source():
    r = session.get(
        f"{URL}/rest/v1/data_sources?code=eq.SR_LEGACY&select=id",
        headers=HDRS_GET, timeout=30
    )
    if r.json():
        return r.json()[0]["id"]

    r = session.post(
        f"{URL}/rest/v1/data_sources",
        headers=HDRS,
        json={
            "code": "SR_LEGACY",
            "full_name": "USDA SR Legacy Food Database",
            "authority": "USDA Agricultural Research Service",
            "country": "US",
            "url": "https://fdc.nal.usda.gov/download-datasets",
            "license": "Public Domain (CC0)",
            "notes": "Final SR Legacy release April 2018. Source for FNDDS ingredient nutrition.",
        },
        timeout=30
    )
    if r.status_code in (200, 201):
        return r.json()[0]["id"]
    print(f"  [!] Failed to create source: {r.status_code} {r.text[:120]}")
    return None


def main():
    print("=" * 60)
    print("  VITAE — Import USDA SR Legacy Foods")
    print("=" * 60)

    source_id = get_or_create_source()
    print(f"  SR_LEGACY source ID: {source_id}")
    if not source_id:
        return

    # Step 1: Load food.csv to get SR Legacy foods
    print(f"\n  Loading food.csv...")
    sr_foods = {}  # fdc_id -> {description, ...}
    with open("data-sources/sr_legacy/food.csv", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            if row.get("data_type") == "sr_legacy_food":
                sr_foods[row["fdc_id"]] = {
                    "fdc_id": row["fdc_id"],
                    "description": row["description"],
                }
    print(f"  SR Legacy foods in food.csv: {len(sr_foods)}")

    # Step 2: Load sr_legacy_food.csv to get NDB number (sr_code) for each fdc_id
    print(f"\n  Loading sr_legacy_food.csv (NDB numbers)...")
    fdc_to_ndb = {}
    with open("data-sources/sr_legacy/sr_legacy_food.csv", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            fdc_to_ndb[row["fdc_id"]] = row["NDB_number"]
    print(f"  NDB mappings: {len(fdc_to_ndb)}")

    # Step 3: Load food_nutrient.csv (large file)
    print(f"\n  Loading food_nutrient.csv (this takes a moment, ~36MB)...")
    fdc_nutrients = {}  # fdc_id -> {nutrient_field: value}
    relevant_ids = set(NUTRIENT_IDS.keys())
    count = 0
    with open("data-sources/sr_legacy/food_nutrient.csv", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            nutrient_id = row.get("nutrient_id")
            if nutrient_id in relevant_ids:
                fdc_id = row["fdc_id"]
                if fdc_id in sr_foods:
                    if fdc_id not in fdc_nutrients:
                        fdc_nutrients[fdc_id] = {}
                    field = NUTRIENT_IDS[nutrient_id]
                    fdc_nutrients[fdc_id][field] = safe_float(row.get("amount"))
                    count += 1
    print(f"  Loaded {count} nutrient values for {len(fdc_nutrients)} foods")

    # Step 4: Insert foods
    print(f"\n  Preparing food records...")
    food_records = []
    for fdc_id, food in sr_foods.items():
        ndb = fdc_to_ndb.get(fdc_id, fdc_id)  # NDB number is the sr_code FNDDS uses
        food_records.append({
            "source_id": source_id,
            "source_food_id": ndb,  # Use NDB number so it matches FNDDS sr_code
            "name_en": food["description"],
            "culinary_role_id": classify_role(food["description"]),
            "is_raw": "raw" in food["description"].lower(),
            "is_active": True,
        })

    print(f"  Total food records: {len(food_records)}")

    # Check existing
    existing = set()
    offset = 0
    while True:
        r = api_get(f"foods?source_id=eq.{source_id}&select=source_food_id&limit=1000&offset={offset}")
        if not r or r.status_code != 200:
            break
        batch = r.json()
        if not batch:
            break
        for f in batch:
            existing.add(f["source_food_id"])
        offset += 1000
        time.sleep(0.5)

    new_records = [f for f in food_records if f["source_food_id"] not in existing]
    print(f"  Already in DB: {len(existing)}, New to insert: {len(new_records)}")

    if new_records:
        print(f"\n  Inserting foods (batch={BATCH})...")
        inserted = 0
        for i in range(0, len(new_records), BATCH):
            batch = new_records[i:i+BATCH]
            r = api_post("foods", batch)
            if r and r.status_code in (200, 201):
                inserted += len(r.json())
            else:
                st = r.status_code if r else "err"
                tx = r.text[:80] if r else "no response"
                print(f"    [X] Batch {i//BATCH}: {st} {tx}")
            if (i + BATCH) % 1000 < BATCH:
                print(f"    {min(i+BATCH, len(new_records))}/{len(new_records)}...")
            time.sleep(0.3)
        print(f"  [+] {inserted} foods inserted")

    # Step 5: Build food_id map and insert nutrition
    print(f"\n  Building food_id map...")
    food_id_map = {}  # ndb -> food_id
    offset = 0
    while True:
        r = api_get(f"foods?source_id=eq.{source_id}&select=id,source_food_id&limit=1000&offset={offset}")
        if not r or r.status_code != 200:
            break
        batch = r.json()
        if not batch:
            break
        for f in batch:
            food_id_map[f["source_food_id"]] = f["id"]
        offset += 1000
        time.sleep(0.3)
    print(f"  Food map: {len(food_id_map)} entries")

    # Insert nutrition records
    print(f"\n  Preparing nutrition records...")
    NUTR_FIELDS = list(set(NUTRIENT_IDS.values()))
    nutr_records = []
    for fdc_id, nutrients in fdc_nutrients.items():
        ndb = fdc_to_ndb.get(fdc_id)
        if not ndb:
            continue
        food_id = food_id_map.get(ndb)
        if not food_id:
            continue
        rec = {"food_id": food_id, "per_grams": 100, "source_id": source_id}
        for field in NUTR_FIELDS:
            rec[field] = nutrients.get(field)
        nutr_records.append(rec)

    print(f"  Nutrition records: {len(nutr_records)}")
    print(f"\n  Inserting nutrition (batch={BATCH})...")
    inserted = 0
    for i in range(0, len(nutr_records), BATCH):
        batch = nutr_records[i:i+BATCH]
        r = api_post("food_nutrition", batch)
        if r and r.status_code in (200, 201):
            inserted += len(r.json())
        else:
            st = r.status_code if r else "err"
            tx = r.text[:80] if r else "no response"
            print(f"    [X] Batch {i//BATCH}: {st} {tx}")
        if (i + BATCH) % 1000 < BATCH:
            print(f"    {min(i+BATCH, len(nutr_records))}/{len(nutr_records)}...")
        time.sleep(0.3)

    print(f"\n  [+] {inserted} nutrition records inserted")
    print(f"  Done. SR Legacy foods now in DB.")
    print(f"  Next: import FNDDS ingredients (will match via NDB number = sr_code).")


if __name__ == "__main__":
    main()
