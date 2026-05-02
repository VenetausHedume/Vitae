"""
VITAE - Recipe Nutrition Database Builder v2
Full micronutrient extraction for all 6,327 recipes.
- INDB: extract all micronutrients from INDB.xlsx
- FNDDS: extract micronutrients from food_nutrient.csv
- Regional: calculate from food_nutrition table
"""
import os, csv, requests
from pathlib import Path
from urllib.parse import quote
from dotenv import load_dotenv
load_dotenv()

SUPABASE_URL = os.getenv("SUPABASE_URL")
SERVICE_KEY  = os.getenv("SUPABASE_SERVICE_KEY")
HEADERS = {
    "apikey": SERVICE_KEY,
    "Authorization": f"Bearer {SERVICE_KEY}",
    "Content-Type": "application/json",
    "Prefer": "resolution=merge-duplicates"
}

BASE = Path(__file__).parent.parent

# ── INDB column mappings ──────────────────────────────────────────────────────
# INDB uses per-serving columns prefixed with unit_serving_
INDB_COLS = {
    "calories_per_serving": "unit_serving_energy_kcal",
    "protein_per_serving":  "unit_serving_protein_g",
    "carbs_per_serving":    "unit_serving_carb_g",
    "fat_per_serving":      "unit_serving_fat_g",
    "fibre_per_serving":    "unit_serving_fibre_g",
    "calcium_mg":           "unit_serving_calcium_mg",
    "iron_mg":              "unit_serving_iron_mg",
    "vitamin_c_mg":         "unit_serving_vitc_mg",
    "vitamin_a_mcg":        "unit_serving_vita_ug",
    "folate_mcg":           "unit_serving_folate_ug",
    "sodium_mg":            "unit_serving_sodium_mg",
    "potassium_mg":         "unit_serving_potassium_mg",
    "zinc_mg":              "unit_serving_zinc_mg",
}

# ── FNDDS nutrient ID mappings (legacy USDA numbering) ───────────────────────
FNDDS_NUTRIENT_IDS = {
    "calories_per_serving": "208",
    "protein_per_serving":  "203",
    "fat_per_serving":      "204",
    "carbs_per_serving":    "205",
    "fibre_per_serving":    "291",
    "calcium_mg":           "301",
    "iron_mg":              "303",
    "vitamin_c_mg":         "401",
    "vitamin_a_mcg":        "320",
    "folate_mcg":           "435",
    "sodium_mg":            "307",
    "potassium_mg":         "306",
    "zinc_mg":              "309",
}

# ── Regional recipe ingredients ───────────────────────────────────────────────
REGIONAL_INGREDIENTS = {
    "Steamed White Rice (Bai Mi Fan)":              [("rice", 150)],
    "Egg Fried Rice (Dan Chao Fan)":                [("rice", 200), ("egg", 100), ("onion", 50), ("oil", 15)],
    "Congee / Rice Porridge (Zhou)":                [("rice", 80)],
    "Mapo Tofu (Ma Po Dou Fu)":                     [("tofu", 300), ("pork", 50), ("oil", 20), ("garlic", 15), ("onion", 30)],
    "Steamed Fish with Ginger and Scallion":        [("fish", 400), ("onion", 30), ("oil", 15)],
    "Stir-Fried Vegetables (Chao Shu Cai)":        [("cabbage", 200), ("carrot", 80), ("oil", 15), ("onion", 50)],
    "Dumplings (Jiaozi)":                           [("wheat", 150), ("pork", 150), ("cabbage", 100), ("onion", 40)],
    "Hot and Sour Soup (Suan La Tang)":             [("tofu", 100), ("egg", 60), ("mushroom", 50), ("carrot", 40), ("onion", 30)],
    "Bibimbap (Mixed Rice Bowl)":                   [("rice", 180), ("spinach", 60), ("carrot", 50), ("mushroom", 50), ("egg", 60), ("oil", 10)],
    "Kimchi Jjigae (Kimchi Stew)":                  [("cabbage", 200), ("pork", 100), ("tofu", 150), ("onion", 50), ("oil", 10)],
    "Doenjang Jjigae (Soybean Paste Stew)":         [("tofu", 200), ("onion", 50), ("garlic", 10)],
    "Japchae (Glass Noodles with Vegetables)":      [("potato", 150), ("spinach", 80), ("carrot", 60), ("mushroom", 60), ("egg", 60), ("oil", 15)],
    "Samgyeopsal (Grilled Pork Belly)":             [("pork", 300), ("garlic", 20), ("onion", 50)],
    "Miso Soup (Misoshiru)":                        [("tofu", 100), ("mushroom", 30), ("onion", 30)],
    "Steamed Rice with Miso Soup (Ichiju Sansai)":  [("rice", 160), ("tofu", 80), ("mushroom", 20), ("onion", 20)],
    "Oyakodon (Chicken and Egg Rice Bowl)":         [("rice", 180), ("chicken", 150), ("egg", 100), ("onion", 60), ("oil", 10)],
    "Tamagoyaki (Japanese Rolled Omelette)":        [("egg", 150), ("oil", 10)],
    "Yakitori (Grilled Chicken Skewers)":           [("chicken", 250), ("onion", 80), ("oil", 10)],
    "Tofu Dengaku (Miso-Glazed Tofu)":              [("tofu", 300), ("oil", 10), ("onion", 20)],
    "Nasi Goreng (Indonesian Fried Rice)":          [("rice", 300), ("egg", 100), ("chicken", 100), ("onion", 60), ("garlic", 15), ("oil", 20)],
    "Pad Thai (Thai Stir-Fried Noodles)":           [("rice", 200), ("egg", 100), ("prawn", 100), ("onion", 60), ("oil", 20), ("peanut", 30)],
    "Tom Yum Soup":                                 [("prawn", 200), ("mushroom", 80), ("tomato", 100), ("onion", 50)],
    "Pho Bo (Vietnamese Beef Noodle Soup)":         [("beef", 200), ("rice", 200), ("onion", 80)],
    "Rendang (Indonesian Beef Curry)":              [("beef", 500), ("onion", 100), ("garlic", 20), ("oil", 30)],
    "Gado-Gado (Indonesian Peanut Salad)":          [("potato", 150), ("cabbage", 100), ("carrot", 80), ("peanut", 80), ("egg", 100)],
    "Adobo (Filipino Chicken Stew)":                [("chicken", 600), ("onion", 80), ("garlic", 20), ("oil", 20)],
    "Laksa (Malaysian Coconut Noodle Soup)":        [("rice", 200), ("prawn", 150), ("onion", 60), ("oil", 15)],
    "Jollof Rice (Nigeria/Ghana)":                  [("rice", 400), ("tomato", 300), ("onion", 150), ("oil", 60), ("carrot", 100)],
    "Egusi Soup":                                   [("spinach", 150), ("oil", 60), ("onion", 80), ("fish", 150)],
    "Fufu with Groundnut Soup":                     [("cassava", 400), ("peanut", 200), ("chicken", 300), ("tomato", 150), ("onion", 80)],
    "Moi Moi (Steamed Bean Pudding)":               [("bean", 400), ("onion", 80), ("tomato", 100), ("oil", 40)],
    "Thieboudienne (Senegalese Fish and Rice)":     [("rice", 400), ("fish", 400), ("tomato", 200), ("onion", 100), ("carrot", 150), ("oil", 60)],
    "Akara (Black-Eyed Pea Fritters)":              [("bean", 300), ("onion", 60), ("oil", 100)],
    "Ugali with Sukuma Wiki":                       [("maize", 300), ("spinach", 200), ("tomato", 100), ("onion", 80), ("oil", 20)],
    "Injera with Misir Wat (Ethiopian Red Lentil Stew)": [("lentil", 300), ("tomato", 150), ("onion", 100), ("oil", 40)],
    "Pilau Rice (East African Spiced Rice)":        [("rice", 400), ("beef", 300), ("onion", 150), ("tomato", 100), ("oil", 40)],
    "Githeri (Kenyan Beans and Maize)":             [("maize", 200), ("bean", 200), ("tomato", 100), ("onion", 80), ("oil", 20)],
    "Mandazi (East African Doughnuts)":             [("wheat", 300), ("egg", 60), ("milk", 100), ("oil", 80), ("sugar", 30)],
    "Arroz con Frijoles (Rice and Beans)":          [("rice", 300), ("bean", 200), ("tomato", 100), ("onion", 80), ("oil", 30)],
    "Gallo Pinto (Costa Rican Rice and Beans)":     [("rice", 200), ("bean", 150), ("onion", 60), ("oil", 20)],
    "Arepas (Colombian/Venezuelan Corn Cakes)":     [("maize", 300), ("oil", 20)],
    "Caldo de Pollo (Mexican Chicken Soup)":        [("chicken", 500), ("carrot", 150), ("potato", 200), ("onion", 100), ("tomato", 150)],
    "Feijoada (Brazilian Black Bean Stew)":         [("bean", 400), ("pork", 300), ("onion", 100), ("garlic", 20), ("oil", 40)],
    "Llapingachos (Ecuadorian Potato Cakes)":       [("potato", 500), ("onion", 60), ("egg", 60), ("oil", 30)],
    "Sopa de Lentejas (Lentil Soup)":               [("lentil", 300), ("tomato", 150), ("carrot", 100), ("onion", 80), ("oil", 20)],
    "Ful Medames (Egyptian Fava Bean Stew)":        [("bean", 400), ("tomato", 150), ("onion", 80), ("oil", 30)],
    "Koshari (Egyptian Rice, Lentils and Pasta)":   [("rice", 200), ("lentil", 150), ("pasta", 150), ("tomato", 200), ("onion", 100), ("oil", 40)],
    "Shakshuka (Eggs in Tomato Sauce)":             [("egg", 200), ("tomato", 300), ("onion", 80), ("oil", 20)],
    "Hummus with Pita":                             [("chickpea", 300), ("sesame", 40), ("garlic", 10), ("wheat", 200)],
    "Lentil Soup (Shorbat Adas)":                   [("lentil", 300), ("onion", 100), ("carrot", 100), ("tomato", 150), ("oil", 25)],
    "Mansaf (Jordanian Lamb with Rice)":            [("mutton", 600), ("rice", 400), ("onion", 100), ("oil", 40), ("yogurt", 200)],
}

COOKING_FACTORS = {
    "soup": 0.90, "stew": 0.85, "porridge": 3.0,
    "rice": 2.2, "grilled": 0.75, "fried": 0.85, "default": 0.90
}

def get_cooking_factor(name):
    n = name.lower()
    if any(k in n for k in ["soup","pho","miso","caldo","shorbat"]): return COOKING_FACTORS["soup"]
    if any(k in n for k in ["stew","jjigae","curry","rendang","egusi","wat","feijoada","ful "]): return COOKING_FACTORS["stew"]
    if any(k in n for k in ["congee","porridge"]): return COOKING_FACTORS["porridge"]
    if any(k in n for k in ["grilled","yakitori","samgyeopsal"]): return COOKING_FACTORS["grilled"]
    if any(k in n for k in ["fried","akara","mandazi","arepas","llapingachos"]): return COOKING_FACTORS["fried"]
    if any(k in n for k in ["rice","ugali","pilau","koshari","arroz","gallo","jollof","nasi","bibimbap"]): return COOKING_FACTORS["rice"]
    return COOKING_FACTORS["default"]

def safe_float(v):
    try:
        f = float(str(v).strip())
        return round(f, 4) if f else None
    except: return None

def get_all_recipes():
    all_r = []
    offset = 0
    while True:
        r = requests.get(
            f"{SUPABASE_URL}/rest/v1/recipes?select=id,name,source_recipe_id,servings&limit=500&offset={offset}",
            headers=HEADERS, timeout=30
        )
        if r.status_code != 200 or not r.json(): break
        batch = r.json()
        all_r.extend(batch)
        offset += 500
        if len(batch) < 500: break
    return all_r

def load_indb_data():
    """Load all INDB recipes with full micronutrients."""
    indb_file = BASE / "data-sources" / "indb" / "INDB.xlsx"
    if not indb_file.exists():
        print("  [!] INDB.xlsx not found")
        return {}
    try:
        import openpyxl
    except ImportError:
        os.system("pip install openpyxl --break-system-packages")
        import openpyxl

    wb = openpyxl.load_workbook(indb_file, read_only=True, data_only=True)
    ws = wb.active
    rows = list(ws.iter_rows(values_only=True))
    wb.close()

    headers = [str(c or "").strip() for c in rows[0]]
    col = {h: i for i, h in enumerate(headers)}

    data = {}
    for row in rows[1:]:
        code = str(row[col.get("food_code", 0)] or "").strip()
        if not code: continue
        record = {}
        for field, indb_col in INDB_COLS.items():
            idx = col.get(indb_col)
            record[field] = safe_float(row[idx]) if idx is not None else None
        data[code] = record

    print(f"  Loaded {len(data)} INDB recipes with micronutrients")
    return data

def load_fndds_data():
    """Load FNDDS nutrient data with micronutrients."""
    fndds_dir = BASE / "data-sources" / "fndds"
    nutrient_file = fndds_dir / "food_nutrient.csv"
    if not nutrient_file.exists():
        print("  [!] FNDDS food_nutrient.csv not found")
        return {}

    target_ids = set(FNDDS_NUTRIENT_IDS.values())
    id_to_field = {v: k for k, v in FNDDS_NUTRIENT_IDS.items()}
    data = {}

    print("  Loading FNDDS nutrients (takes a moment)...")
    with open(nutrient_file, encoding="utf-8") as f:
        for row in csv.DictReader(f):
            nid = row.get("nutrient_id", "")
            if nid not in target_ids: continue
            fdc = row.get("fdc_id", "")
            if fdc not in data: data[fdc] = {}
            field = id_to_field[nid]
            try:
                val = float(row.get("amount", 0) or 0)
                data[fdc][field] = round(val, 4) if val else None
            except: pass

    print(f"  Loaded nutrients for {len(data)} FNDDS foods")
    return data

def search_food_full_nutrition(ingredient):
    """Search food_nutrition for ingredient, return all available nutrients."""
    encoded = quote(f"*{ingredient}*")
    r = requests.get(
        f"{SUPABASE_URL}/rest/v1/foods?name_en=ilike.{encoded}&select=id&limit=10",
        headers=HEADERS, timeout=10
    )
    if r.status_code != 200 or not r.json(): return None
    for food in r.json():
        r2 = requests.get(
            f"{SUPABASE_URL}/rest/v1/food_nutrition?food_id=eq.{food['id']}"
            f"&select=calories_kcal,protein_g,carbohydrate_g,fat_g,fibre_g,"
            f"iron_mg,calcium_mg,vitamin_c_mg,vitamin_a_mcg,folate_mcg&limit=1",
            headers=HEADERS, timeout=10
        )
        if r2.status_code == 200 and r2.json():
            n = r2.json()[0]
            if n.get("calories_kcal"): return n
    return None

def build_recipe_nutrition():
    print("  Clearing previous records...")
    requests.delete(f"{SUPABASE_URL}/rest/v1/recipe_nutrition?id=gt.0", headers=HEADERS, timeout=30)

    print("  Fetching all recipes...")
    recipes = get_all_recipes()
    print(f"  Found {len(recipes)} recipes")

    # Load source data
    indb_data  = load_indb_data()
    fndds_data = load_fndds_data()

    nutrition_records = []
    indb_count = fndds_count = regional_count = failed_count = 0

    for recipe in recipes:
        rid      = recipe["id"]
        name     = recipe["name"]
        src_id   = recipe.get("source_recipe_id", "")
        servings = recipe.get("servings") or 1
        record   = {"recipe_id": rid, "calculation_method": "pre_calculated", "data_completeness": "full",
                    "calories_per_100g": None, "protein_per_100g": None,
                    "carbs_per_100g": None, "fat_per_100g": None, "fibre_per_100g": None}

        # ── INDB recipe ───────────────────────────────────────────────────────
        if src_id and src_id.startswith(("ASC", "BFP", "OSR")):
            nutr = indb_data.get(src_id)
            if nutr:
                record.update({
                    "calories_per_serving": nutr.get("calories_per_serving"),
                    "protein_per_serving":  nutr.get("protein_per_serving"),
                    "carbs_per_serving":    nutr.get("carbs_per_serving"),
                    "fat_per_serving":      nutr.get("fat_per_serving"),
                    "fibre_per_serving":    nutr.get("fibre_per_serving"),
                    "calcium_mg":           nutr.get("calcium_mg"),
                    "iron_mg":              nutr.get("iron_mg"),
                    "vitamin_c_mg":         nutr.get("vitamin_c_mg"),
                    "vitamin_a_mcg":        nutr.get("vitamin_a_mcg"),
                    "folate_mcg":           nutr.get("folate_mcg"),
                    "sodium_mg":            nutr.get("sodium_mg"),
                    "potassium_mg":         nutr.get("potassium_mg"),
                    "zinc_mg":              nutr.get("zinc_mg"),
                })
                indb_count += 1
            else:
                failed_count += 1
                continue

        # ── FNDDS recipe ──────────────────────────────────────────────────────
        elif src_id and src_id.startswith("FNDDS_"):
            fdc_id = src_id.replace("FNDDS_", "")
            nutr   = fndds_data.get(fdc_id, {})
            if nutr.get("calories_per_serving"):
                record.update({
                    "calories_per_serving": nutr.get("calories_per_serving"),
                    "protein_per_serving":  nutr.get("protein_per_serving"),
                    "carbs_per_serving":    nutr.get("carbs_per_serving"),
                    "fat_per_serving":      nutr.get("fat_per_serving"),
                    "fibre_per_serving":    nutr.get("fibre_per_serving"),
                    "calcium_mg":           nutr.get("calcium_mg"),
                    "iron_mg":              nutr.get("iron_mg"),
                    "vitamin_c_mg":         nutr.get("vitamin_c_mg"),
                    "vitamin_a_mcg":        nutr.get("vitamin_a_mcg"),
                    "folate_mcg":           nutr.get("folate_mcg"),
                    "sodium_mg":            nutr.get("sodium_mg"),
                    "potassium_mg":         nutr.get("potassium_mg"),
                    "zinc_mg":              nutr.get("zinc_mg"),
                })
                fndds_count += 1
            else:
                failed_count += 1
                continue

        # ── Regional recipe ───────────────────────────────────────────────────
        else:
            ingr_list = REGIONAL_INGREDIENTS.get(name)
            if not ingr_list:
                failed_count += 1
                continue

            totals = {k: 0.0 for k in [
                "calories_kcal","protein_g","carbohydrate_g","fat_g","fibre_g",
                "iron_mg","calcium_mg","vitamin_c_mg","vitamin_a_mcg","folate_mcg"
            ]}
            total_weight = 0.0
            matched = 0

            for ingr_name, grams in ingr_list:
                total_weight += grams
                if ingr_name.lower() == "water": continue
                nutr = search_food_full_nutrition(ingr_name)
                if nutr:
                    matched += 1
                    f = grams / 100.0
                    totals["calories_kcal"]  += (nutr.get("calories_kcal") or 0) * f
                    totals["protein_g"]      += (nutr.get("protein_g") or 0) * f
                    totals["carbohydrate_g"] += (nutr.get("carbohydrate_g") or 0) * f
                    totals["fat_g"]          += (nutr.get("fat_g") or 0) * f
                    totals["fibre_g"]        += (nutr.get("fibre_g") or 0) * f
                    totals["iron_mg"]        += (nutr.get("iron_mg") or 0) * f
                    totals["calcium_mg"]     += (nutr.get("calcium_mg") or 0) * f
                    totals["vitamin_c_mg"]   += (nutr.get("vitamin_c_mg") or 0) * f
                    totals["vitamin_a_mcg"]  += (nutr.get("vitamin_a_mcg") or 0) * f
                    totals["folate_mcg"]     += (nutr.get("folate_mcg") or 0) * f

            if matched == 0:
                failed_count += 1
                continue

            cf = get_cooking_factor(name)
            cw = (total_weight * cf) / servings

            per_s = {k: round(v / servings, 3) for k, v in totals.items()}
            per_100 = {k: round(v / cw * 100, 3) for k, v in per_s.items()} if cw > 0 else {}

            record.update({
                "calories_per_serving": per_s["calories_kcal"],
                "protein_per_serving":  per_s["protein_g"],
                "carbs_per_serving":    per_s["carbohydrate_g"],
                "fat_per_serving":      per_s["fat_g"],
                "fibre_per_serving":    per_s["fibre_g"],
                "calcium_mg":           per_s["calcium_mg"],
                "iron_mg":              per_s["iron_mg"],
                "vitamin_c_mg":         per_s["vitamin_c_mg"],
                "vitamin_a_mcg":        per_s["vitamin_a_mcg"],
                "folate_mcg":           per_s["folate_mcg"],
                "calories_per_100g":    per_100.get("calories_kcal"),
                "protein_per_100g":     per_100.get("protein_g"),
                "carbs_per_100g":       per_100.get("carbohydrate_g"),
                "fat_per_100g":         per_100.get("fat_g"),
                "fibre_per_100g":       per_100.get("fibre_g"),
                "calculation_method":   "ingredient_calculation",
                "data_completeness":    f"{matched}/{len(ingr_list)}_matched",
            })
            regional_count += 1

        nutrition_records.append(record)

    print(f"\n  INDB: {indb_count} | FNDDS: {fndds_count} | Regional: {regional_count} | Failed: {failed_count}")

    # Normalize all records to have identical keys
    ALL_KEYS = [
        "recipe_id","calories_per_serving","protein_per_serving","carbs_per_serving",
        "fat_per_serving","fibre_per_serving","calcium_mg","iron_mg","vitamin_c_mg",
        "vitamin_a_mcg","folate_mcg","sodium_mg","potassium_mg","zinc_mg",
        "calories_per_100g","protein_per_100g","carbs_per_100g","fat_per_100g",
        "fibre_per_100g","calculation_method","data_completeness"
    ]
    for rec in nutrition_records:
        for k in ALL_KEYS:
            if k not in rec:
                rec[k] = None

    print(f"  Inserting {len(nutrition_records)} records...")

    BATCH = 100
    inserted = 0
    for i in range(0, len(nutrition_records), BATCH):
        batch = nutrition_records[i:i+BATCH]
        r = requests.post(
            f"{SUPABASE_URL}/rest/v1/recipe_nutrition",
            headers=HEADERS, json=batch, timeout=60
        )
        if r.status_code in (200, 201):
            inserted += len(batch)
            print(f"  {inserted}/{len(nutrition_records)}...", end="\r")
        else:
            print(f"\n  [X] {r.status_code}: {r.text[:200]}")

    print(f"\n  [+] {inserted} nutrition records inserted")

print("\n" + "="*50)
print("  VITAE — Recipe Nutrition Builder v2 (Full Micronutrients)")
print("="*50 + "\n")
build_recipe_nutrition()
print("\n  Done.\n")
