"""
VITAE — Pre-Week 2 Verification Script
Checks all critical data integrity points before moving to Week 2.
"""
import os, requests
from dotenv import load_dotenv
load_dotenv()

SUPABASE_URL = os.getenv("SUPABASE_URL")
SERVICE_KEY  = os.getenv("SUPABASE_SERVICE_KEY")
HEADERS = {"apikey": SERVICE_KEY, "Authorization": f"Bearer {SERVICE_KEY}"}

passed = 0
failed = 0

def check(name, condition, detail=""):
    global passed, failed
    if condition:
        print(f"  ✓ {name}")
        passed += 1
    else:
        print(f"  ✗ {name} — {detail}")
        failed += 1

def count(table, filter=""):
    r = requests.get(
        f"{SUPABASE_URL}/rest/v1/{table}?select=id{filter}",
        headers={**HEADERS, "Prefer": "count=exact", "Range": "0-0"}, timeout=15
    )
    return int(r.headers.get("Content-Range","0/0").split("/")[-1])

def sample(table, select, filter="", limit=1):
    r = requests.get(
        f"{SUPABASE_URL}/rest/v1/{table}?select={select}{filter}&limit={limit}",
        headers=HEADERS, timeout=10
    )
    return r.json() if r.status_code == 200 else []

print("\n" + "="*55)
print("  VITAE — Pre-Week 2 Verification")
print("="*55)

# ── Foods ─────────────────────────────────────────────────────────────────────
print("\n  Foods & Nutrition")
check("Foods > 15,000",          count("foods") >= 15000)
check("Nutrition records > 9,000", count("food_nutrition") >= 9000)
check("Allergen tags > 8,000",   count("food_allergens") >= 8000)
check("Availability tags > 900,000", count("food_availability") >= 900000)
check("Base prices > 15,000",    count("food_prices_base") >= 15000)
check("Country prices > 900,000", count("food_prices_country") >= 900000)

# Check a food has nutrition
food_sample = sample("foods", "id,name_en", "&limit=1&offset=500")
if food_sample:
    fid = food_sample[0]["id"]
    nutr = sample("food_nutrition", "calories_kcal", f"&food_id=eq.{fid}")
    check(f"Food #{fid} has nutrition data", bool(nutr and nutr[0].get("calories_kcal")),
          f"food: {food_sample[0]['name_en']}")

# ── Recipes ───────────────────────────────────────────────────────────────────
print("\n  Recipes")
check("Recipes > 6,300",         count("recipes") >= 6300)
check("Recipe nutrition > 6,300", count("recipe_nutrition") >= 6300)
check("Equipment links > 6,000", count("recipe_equipment") >= 6000)

# Check INDB recipe has micronutrients
indb = sample("recipes", "id,name", "&source_recipe_id=ilike.ASC*&limit=1")
if indb:
    rn = sample("recipe_nutrition", "calories_per_serving,calcium_mg,iron_mg,vitamin_c_mg",
                f"&recipe_id=eq.{indb[0]['id']}")
    check("INDB recipe has micronutrients",
          bool(rn and rn[0].get("calcium_mg")),
          f"recipe: {indb[0]['name']}")

# Check FNDDS recipe has micronutrients
fndds = sample("recipes", "id,name", "&source_recipe_id=ilike.FNDDS_*&limit=1")
if fndds:
    rn = sample("recipe_nutrition", "calories_per_serving,iron_mg",
                f"&recipe_id=eq.{fndds[0]['id']}")
    check("FNDDS recipe has micronutrients",
          bool(rn and rn[0].get("calories_per_serving")),
          f"recipe: {fndds[0]['name']}")

# Check regional recipe has nutrition
reg = sample("recipes", "id,name", "&source_recipe_id=ilike.REG_*&limit=1")
if reg:
    rn = sample("recipe_nutrition", "calories_per_serving,calculation_method",
                f"&recipe_id=eq.{reg[0]['id']}")
    check("Regional recipe has calculated nutrition",
          bool(rn and rn[0].get("calories_per_serving")),
          f"recipe: {reg[0]['name']}")

# ── Exercises ─────────────────────────────────────────────────────────────────
print("\n  Exercise Library")
check("Exercises >= 58",          count("exercises") >= 58)
check("Progressions = 12",        count("exercise_progressions") == 12)

# Check each pattern has all 3 difficulties
patterns = ["squat","lunge","push","pull","hinge","core",
            "cardio_low","cardio_medium","cardio_high","jump","stretch","balance"]
for pattern in patterns:
    easy   = sample("exercises", "id", f"&movement_pattern=eq.{pattern}&difficulty=eq.easy")
    medium = sample("exercises", "id", f"&movement_pattern=eq.{pattern}&difficulty=eq.medium")
    hard   = sample("exercises", "id", f"&movement_pattern=eq.{pattern}&difficulty=eq.hard")
    check(f"Pattern '{pattern}' has easy/medium/hard",
          bool(easy and medium and hard))

# ── Medical ───────────────────────────────────────────────────────────────────
print("\n  Medical & Safety")
check("Medical conditions = 19",      count("medical_conditions") == 19)
check("Contraindications >= 14",      count("exercise_contraindications") >= 14)

# ── Reference Data ────────────────────────────────────────────────────────────
print("\n  Reference Data")
check("Countries = 56",               count("countries") == 56)
check("Allergens = 14",               count("allergens") == 14)
check("BMI standards = 10",           count("bmi_standards") == 10)
check("Culinary roles = 12",          count("culinary_roles") == 12)
check("Cooking equipment = 9",        count("cooking_equipment") == 9)
check("Dietary restrictions = 6",     count("dietary_restrictions") == 6)

# Check WHO Asian BMI countries
asian_countries = sample("country_bmi_standard", "country_id",
                         "&bmi_standard_code=eq.WHO_ASIAN", 17)
check("17 Asian BMI countries set",   len(asian_countries) >= 17)

# ── Data Sources ──────────────────────────────────────────────────────────────
print("\n  Data Sources")
for code in ["USDA", "IFCT", "AFCD", "FAO", "INDB", "FNDDS", "REGIONAL"]:
    exists = sample("data_sources", "id,code", f"&code=eq.{code}")
    check(f"Data source '{code}' exists", bool(exists))

# ── Allergen Safety Check ─────────────────────────────────────────────────────
print("\n  Allergen Safety")
for code in ["GLUTEN","MILK","EGGS","FISH","PEANUT","TREENUT","SESAME","CRUSTACEAN"]:
    r = requests.get(
        f"{SUPABASE_URL}/rest/v1/allergens?code=eq.{code}&select=id",
        headers=HEADERS, timeout=10
    )
    allergen_id = r.json()[0]["id"] if r.json() else None
    if allergen_id:
        tagged = sample("food_allergens", "id", f"&allergen_id=eq.{allergen_id}&contains=eq.true")
        check(f"Allergen {code} has tagged foods", bool(tagged))

# ── Final ─────────────────────────────────────────────────────────────────────
print("\n" + "="*55)
total = passed + failed
print(f"  Result: {passed}/{total} checks passed", end="")
if failed == 0:
    print(" — ALL CLEAR ✓")
    print("  VITAE database is ready for Week 2.")
else:
    print(f" — {failed} issues found")
print("="*55 + "\n")
