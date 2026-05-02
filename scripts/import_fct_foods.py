"""
VITAE — Import UK FCT + US FCT Foods for INDB ingredient coverage
=================================================================
Fixed version: assigns culinary_role_id to every food.

Role IDs: 1=GRAIN, 2=LEGUME, 3=LEAFY, 4=VEGETABLE, 5=FRUIT,
6=PROTEIN_A, 7=DAIRY, 8=FAT_OIL, 9=NUT_SEED, 10=HERB_SPICE,
11=LIQUID, 12=SWEETENER
"""
import os, sys, json, requests, openpyxl
from dotenv import load_dotenv
from urllib.parse import quote

load_dotenv()
URL  = os.getenv("SUPABASE_URL")
KEY  = os.getenv("SUPABASE_SERVICE_KEY")
HDRS = {
    "apikey": KEY,
    "Authorization": f"Bearer {KEY}",
    "Content-Type": "application/json",
    "Prefer": "resolution=merge-duplicates,return=representation",
}
HDRS_GET = {"apikey": KEY, "Authorization": f"Bearer {KEY}"}
BATCH = 50


def safe_float(val):
    if val is None:
        return None
    s = str(val).strip()
    if s in ("", "Tr", "N", "N/A", "-", "tr", "trace"):
        return None
    try:
        return round(float(s), 4)
    except (ValueError, TypeError):
        return None


def classify_role(name):
    """Assign culinary_role_id based on food name. Returns integer 1-12."""
    n = name.lower()

    # HERB_SPICE (10) — check first, many spice names are short
    if any(w in n for w in [
        "salt", "spice", "cinnamon", "curry", "garam", "masala",
        "chilli pow", "chili pow", "garlic pow", "onion pow", "ginger, ground",
        "basil", "thyme", "oregano", "rosemary", "paprika", "saffron",
        "vinegar", "mustard pow", "mustard,", "fennel seed", "bay leaf",
        "anise", "vanilla", "caper", "mint sauce", "lemon grass", "lemon peel",
        "orange peel", "cajun", "msg", "monosodium", "nigella", "ajwain",
        "amchur", "amhur", "shallot", "spring onion", "ginger juice",
        "jalapeno", "agar", "yeast extract", "mixed herb", "mixed curry",
        "himalayan", "star anise", "balsamic", "rice vinegar", "sesame seed",
        "melon seed", "seasoning",
    ]):
        return 10

    # SWEETENER (12)
    if any(w in n for w in [
        "sugar", "honey", "syrup", "chocolate", "candy", "candies",
        "ice cream", "jam,", "jam ", "jelly", "marmalade", "tutti frutti",
        "gum drop", "strawberry jam",
    ]):
        return 12

    # DAIRY (7)
    if any(w in n for w in [
        "cheese", "milk", "cream,", "cream ", "yogurt", "yoghurt",
        "whey", "buttermilk", "condensed", "evaporated", "sour cream",
        "ricotta", "mozzarella", "cheddar", "feta", "provolone",
        "cottage", "mayonnaise",
    ]):
        return 7

    # FAT_OIL (8)
    if any(w in n for w in [
        "oil,", "oil ", "butter,", "butter ", "ghee", "margarine",
        "coconut oil", "olive oil", "sunflower oil", "sesame oil",
        "mustard oil", "coconut milk",
    ]):
        return 8

    # PROTEIN_A (6) — animal protein
    if any(w in n for w in [
        "chicken", "lamb", "mutton", "bacon", "ham,", "ham ",
        "pork", "salami", "sausage", "beef", "meat", "egg,",
        "gelatine", "gelatin", "stock cube",
    ]):
        return 6

    # GRAIN (1)
    if any(w in n for w in [
        "flour", "rice", "bread", "pasta", "oat", "wheat", "cereal",
        "couscous", "buckwheat", "sago", "porridge", "biscuit",
        "wafer", "bun", "pizza base", "cream of tartar", "corn flour",
        "almond flour",
    ]):
        return 1

    # LEGUME (2)
    if any(w in n for w in [
        "bean", "chickpea", "lentil", "pea,", "peas,", "tofu",
        "soy", "peanut", "groundnut", "mung",
    ]):
        return 2

    # NUT_SEED (9)
    if any(w in n for w in [
        "nut", "almond", "hazelnut", "coconut water", "seed",
        "chia", "lotus seed", "mixed nuts",
    ]):
        return 9

    # FRUIT (5)
    if any(w in n for w in [
        "apple", "banana", "berry", "blueberr", "cherry", "grape",
        "kiwi", "lemon", "mango", "melon", "orange", "pear",
        "pineapple", "raspberry", "cranberry", "gooseberry",
        "sultana", "currant", "fruit", "amla", "redcurrant",
    ]):
        return 5

    # LEAFY (3)
    if any(w in n for w in [
        "kale", "watercress", "spinach", "lettuce",
    ]):
        return 3

    # VEGETABLE (4)
    if any(w in n for w in [
        "broccoli", "onion", "tomato", "corn", "sweetcorn",
        "olive", "pickle", "gherkin", "beetroot", "turnip",
        "pepper,", "creamed corn", "lotus stem", "broad bean",
    ]):
        return 4

    # LIQUID (11)
    if any(w in n for w in [
        "juice", "tea,", "tea ", "coffee", "cola", "cocoa",
        "water", "drink", "energy drink", "squash", "spirits",
        "almond milk",
    ]):
        return 11

    # Sauces and condiments -> HERB_SPICE (10)
    if any(w in n for w in [
        "sauce", "ketchup", "dressing", "worcestershire",
        "soy sauce", "puree", "dip",
    ]):
        return 10

    # Baking aids -> GRAIN (1)
    if any(w in n for w in [
        "baking", "bicarbonate", "custard",
    ]):
        return 1

    # Default
    return 4


def get_or_create_source(code, full_name, authority, url_str, country=""):
    r = requests.get(
        f"{URL}/rest/v1/data_sources?code=eq.{code}&select=id",
        headers=HDRS_GET
    )
    existing = r.json()
    if existing:
        return existing[0]["id"]

    r = requests.post(
        f"{URL}/rest/v1/data_sources",
        headers=HDRS,
        json={
            "code": code,
            "full_name": full_name,
            "authority": authority,
            "country": country,
            "url": url_str,
            "license": "Open Access",
            "notes": "Imported for INDB recipe ingredient coverage",
        }
    )
    if r.status_code in (200, 201):
        data = r.json()
        if isinstance(data, list) and data:
            return data[0]["id"]
    print(f"  [!] Failed to create source {code}: {r.status_code} {r.text[:120]}")
    return None


def load_fct_file(filepath):
    wb = openpyxl.load_workbook(filepath, read_only=True, data_only=True)
    ws = wb.active
    rows = list(ws.iter_rows(values_only=True))
    header = [str(h or "").strip().lower() for h in rows[0]]
    data = rows[1:]

    foods = []
    for row in data:
        d = {header[i]: row[i] for i in range(min(len(header), len(row)))}
        code = str(d.get("food_code", "") or "").strip()
        name = str(d.get("food_name", "") or "").strip()
        if not code or not name:
            continue
        foods.append({
            "code": code,
            "name": name,
            "energy_kcal": safe_float(d.get("energy_kcal")),
            "carb_g": safe_float(d.get("carb_g")),
            "protein_g": safe_float(d.get("protein_g")),
            "fat_g": safe_float(d.get("fat_g")),
            "fibre_g": safe_float(d.get("fibre_g")),
            "calcium_mg": safe_float(d.get("calcium_mg")),
            "iron_mg": safe_float(d.get("iron_mg")),
            "vitamin_c_mg": safe_float(d.get("vitc_mg")),
            "vitamin_a_mcg": safe_float(d.get("vita_ug")),
            "folate_mcg": safe_float(d.get("folate_ug")),
        })
    return foods


def get_food_id_map(source_id):
    id_map = {}
    offset = 0
    while True:
        r = requests.get(
            f"{URL}/rest/v1/foods?source_id=eq.{source_id}&select=id,source_food_id"
            f"&limit=1000&offset={offset}",
            headers=HDRS_GET
        )
        batch = r.json()
        if not batch:
            break
        for f in batch:
            id_map[f["source_food_id"]] = f["id"]
        offset += 1000
    return id_map


def import_foods(foods, source_id, label):
    print(f"  Inserting {len(foods)} {label} foods...")

    existing = get_food_id_map(source_id)
    new_foods = [f for f in foods if f["code"] not in existing]
    print(f"    Already in DB: {len(foods) - len(new_foods)}, New: {len(new_foods)}")

    if not new_foods:
        return existing

    food_records = []
    for f in new_foods:
        food_records.append({
            "source_id": source_id,
            "source_food_id": f["code"],
            "name_en": f["name"],
            "culinary_role_id": classify_role(f["name"]),
            "is_raw": "raw" in f["name"].lower(),
            "is_active": True,
        })

    inserted = 0
    for i in range(0, len(food_records), BATCH):
        batch = food_records[i:i+BATCH]
        r = requests.post(f"{URL}/rest/v1/foods", headers=HDRS, json=batch)
        if r.status_code in (200, 201):
            inserted += len(r.json())
        else:
            print(f"    [X] Batch failed: {r.status_code} {r.text[:120]}")
    print(f"    [+] {inserted} foods inserted")

    id_map = get_food_id_map(source_id)

    NUTR_FIELDS = [
        "calories_kcal", "protein_g", "carbohydrate_g", "fat_g", "fibre_g",
        "iron_mg", "calcium_mg", "vitamin_c_mg", "vitamin_a_mcg", "folate_mcg",
    ]
    nutr_records = []
    for f in new_foods:
        food_id = id_map.get(f["code"])
        if not food_id:
            continue
        rec = {"food_id": food_id, "per_grams": 100, "source_id": source_id}
        for field in NUTR_FIELDS:
            rec[field] = None
        rec["calories_kcal"] = f["energy_kcal"]
        rec["protein_g"] = f["protein_g"]
        rec["carbohydrate_g"] = f["carb_g"]
        rec["fat_g"] = f["fat_g"]
        rec["fibre_g"] = f["fibre_g"]
        rec["calcium_mg"] = f["calcium_mg"]
        rec["iron_mg"] = f["iron_mg"]
        rec["vitamin_c_mg"] = f["vitamin_c_mg"]
        rec["vitamin_a_mcg"] = f["vitamin_a_mcg"]
        rec["folate_mcg"] = f["folate_mcg"]
        nutr_records.append(rec)

    nutr_ins = 0
    for i in range(0, len(nutr_records), BATCH):
        batch = nutr_records[i:i+BATCH]
        r = requests.post(f"{URL}/rest/v1/food_nutrition", headers=HDRS, json=batch)
        if r.status_code in (200, 201):
            nutr_ins += len(r.json())
        else:
            print(f"    [X] Nutrition batch failed: {r.status_code} {r.text[:120]}")
    print(f"    [+] {nutr_ins} nutrition records inserted")
    return id_map


def main():
    print("=" * 60)
    print("  VITAE — Import UK FCT + US FCT Foods (Fixed)")
    print("=" * 60)

    uk_id = get_or_create_source(
        "UK_FCT", "UK Food Composition Tables",
        "Public Health England / Food Standards Agency",
        "https://www.gov.uk/government/publications/composition-of-foods-integrated-dataset-cofid",
        "UK"
    )
    us_id = get_or_create_source(
        "US_FCT", "USDA SR Legacy (via INDB)",
        "USDA Agricultural Research Service",
        "https://fdc.nal.usda.gov/",
        "US"
    )

    print(f"\n  UK_FCT source ID: {uk_id}")
    print(f"  US_FCT source ID: {us_id}")

    if not uk_id or not us_id:
        print("  [!] Failed to get sources. Aborting.")
        return

    # Import UK foods
    print(f"\n--- UK_fct.xlsx ---")
    uk_foods = load_fct_file("data-sources/indb/UK_fct.xlsx")
    print(f"  Loaded {len(uk_foods)} foods")
    uk_map = import_foods(uk_foods, uk_id, "UK FCT")

    # Import US foods (only new ones)
    print(f"\n--- US_fct.xlsx ---")
    us_foods = load_fct_file("data-sources/indb/US_fct.xlsx")
    uk_codes = set(uk_map.keys())
    us_new = [f for f in us_foods if f["code"] not in uk_codes]
    print(f"  Loaded {len(us_foods)} foods, {len(us_new)} not in UK set")
    us_map = import_foods(us_new, us_id, "US FCT")

    # Build complete mapping
    print(f"\n--- Building complete ingredient mapping ---")
    ifct_map = get_food_id_map(2)

    complete = {}
    complete.update(ifct_map)
    complete.update(uk_map)
    complete.update(us_map)

    # Manual mappings for remaining
    manual = {"D091": "lotus", "D501": "onion", "F500": "beetroot", "O064": "mutton"}
    for code, term in manual.items():
        if code in complete:
            continue
        encoded = quote(f"*{term}*")
        r = requests.get(
            f"{URL}/rest/v1/foods?name_en=ilike.{encoded}&select=id,name_en&limit=3",
            headers=HDRS_GET
        )
        results = r.json()
        if results:
            complete[code] = results[0]["id"]
            print(f"  Manual: {code} -> {results[0]['name_en'][:45]} (id={results[0]['id']})")
        else:
            print(f"  [!] No match: {code} ({term})")

    # Verify coverage
    wb = openpyxl.load_workbook("data-sources/indb/recipes.xlsx", read_only=True)
    ws = wb.active
    rows = list(ws.iter_rows(values_only=True))[1:]
    total = len(rows)
    covered = sum(1 for r in rows if str(r[9] or "").strip() in complete)
    uncovered = set(str(r[9] or "").strip() for r in rows if str(r[9] or "").strip() not in complete) - {""}

    print(f"\n  Complete mapping: {len(complete)} codes")
    print(f"  Ingredient row coverage: {covered}/{total} ({covered*100//total}%)")
    if uncovered:
        print(f"  Still uncovered: {len(uncovered)} codes")
    else:
        print(f"  ALL ingredient rows covered!")

    with open("scripts/indb_complete_map.json", "w") as f:
        json.dump(complete, f, indent=2)
    print(f"  Mapping saved to scripts/indb_complete_map.json")


if __name__ == "__main__":
    main()
