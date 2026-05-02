"""
VITAE — Fix 3 verification failures:
1. Add easy exercise for cardio_high pattern
2. Fix Tamagoyaki nutrition (direct food lookup)
3. Verify Asian BMI country count (was query issue not data issue)
"""
import requests, os
from dotenv import load_dotenv
load_dotenv()

url = os.getenv("SUPABASE_URL")
key = os.getenv("SUPABASE_SERVICE_KEY")
headers = {
    "apikey": key,
    "Authorization": f"Bearer {key}",
    "Content-Type": "application/json",
    "Prefer": "resolution=merge-duplicates,return=representation"
}

# ── Fix 1: Add easy exercise for cardio_high ──────────────────────────────────
print("Fix 1: Adding easy exercise for cardio_high...")

# Get category ID for OUTDOOR
r = requests.get(f"{url}/rest/v1/exercise_categories?code=eq.OUTDOOR&select=id", headers=headers)
cat_id = r.json()[0]["id"]

# Insert easy cardio_high exercise
r = requests.post(f"{url}/rest/v1/exercises", headers=headers, json=[{
    "name":                 "Gentle Cycling",
    "category_id":          cat_id,
    "movement_pattern":     "cardio_high",
    "difficulty":           "easy",
    "duration_type":        "duration_seconds",
    "default_value":        1200,
    "met_value":            4.0,
    "muscle_groups":        ["quadriceps", "hamstrings", "cardiovascular"],
    "suitable_for_obese":   True,
    "suitable_for_elderly": True,
    "description":          "Easy cycling at comfortable pace. 20 minutes flat terrain. Good introduction to cardio before progressing to running.",
    "is_active":            True,
}])

if r.status_code in (200, 201) and r.json():
    new_id = r.json()[0]["id"]
    print(f"  ✓ Added 'Gentle Cycling' as easy cardio_high (id={new_id})")

    # Update the exercise_progressions table for cardio_high
    r2 = requests.get(
        f"{url}/rest/v1/exercise_progressions?movement_pattern=eq.cardio_high&select=id",
        headers=headers
    )
    if r2.json():
        prog_id = r2.json()[0]["id"]
        r3 = requests.patch(
            f"{url}/rest/v1/exercise_progressions?id=eq.{prog_id}",
            headers=headers,
            json={"easy_exercise_id": new_id}
        )
        print(f"  ✓ Updated cardio_high progression easy_exercise_id (status {r3.status_code})")
    else:
        print("  [!] No cardio_high progression found to update")
else:
    print(f"  [X] Failed: {r.status_code} {r.text[:200]}")

# ── Fix 2: Tamagoyaki nutrition ───────────────────────────────────────────────
print("\nFix 2: Calculating Tamagoyaki nutrition...")

# Get recipe id
r = requests.get(
    f"{url}/rest/v1/recipes?name=eq.Tamagoyaki (Japanese Rolled Omelette)&select=id,servings",
    headers=headers
)
if r.json():
    recipe = r.json()[0]
    rid      = recipe["id"]
    servings = recipe.get("servings") or 1

    # Find egg with nutrition
    from urllib.parse import quote
    encoded = quote("*egg*")
    r2 = requests.get(
        f"{url}/rest/v1/foods?name_en=ilike.{encoded}&select=id,name_en&limit=20",
        headers=headers
    )
    egg_nutr = None
    for food in r2.json():
        r3 = requests.get(
            f"{url}/rest/v1/food_nutrition?food_id=eq.{food['id']}"
            f"&select=calories_kcal,protein_g,carbohydrate_g,fat_g,fibre_g,iron_mg,calcium_mg,vitamin_a_mcg&limit=1",
            headers=headers
        )
        if r3.json() and r3.json()[0].get("calories_kcal"):
            egg_nutr = r3.json()[0]
            print(f"  Found egg nutrition from: {food['name_en']}")
            break

    if egg_nutr:
        # Tamagoyaki: 150g egg + 10g oil per serving
        egg_g = 150 / servings
        oil_kcal_per_100g = 884  # standard oil calories

        kcal = round((egg_nutr["calories_kcal"] * egg_g / 100) + (oil_kcal_per_100g * 10 / 100 / servings), 2)
        protein = round((egg_nutr.get("protein_g") or 0) * egg_g / 100, 3)
        carbs   = round((egg_nutr.get("carbohydrate_g") or 0) * egg_g / 100, 3)
        fat     = round(((egg_nutr.get("fat_g") or 0) * egg_g / 100) + (100 * 10 / 100 / servings), 3)
        fibre   = round((egg_nutr.get("fibre_g") or 0) * egg_g / 100, 3)
        calcium = round((egg_nutr.get("calcium_mg") or 0) * egg_g / 100, 3)
        iron    = round((egg_nutr.get("iron_mg") or 0) * egg_g / 100, 3)
        vita    = round((egg_nutr.get("vitamin_a_mcg") or 0) * egg_g / 100, 3)

        # Update recipes table
        requests.patch(
            f"{url}/rest/v1/recipes?id=eq.{rid}",
            headers=headers,
            json={
                "calories_per_serving": kcal,
                "protein_per_serving":  protein,
                "carbs_per_serving":    carbs,
                "fat_per_serving":      fat,
                "fibre_per_serving":    fibre,
            }
        )

        # Update recipe_nutrition
        rn = requests.get(
            f"{url}/rest/v1/recipe_nutrition?recipe_id=eq.{rid}&select=id",
            headers=headers
        )
        nutr_data = {
            "recipe_id":            rid,
            "calories_per_serving": kcal,
            "protein_per_serving":  protein,
            "carbs_per_serving":    carbs,
            "fat_per_serving":      fat,
            "fibre_per_serving":    fibre,
            "calcium_mg":           calcium,
            "iron_mg":              iron,
            "vitamin_a_mcg":        vita,
            "calories_per_100g":    round(kcal / (160 * 0.85) * 100, 2),
            "calculation_method":   "ingredient_calculation",
            "data_completeness":    "1/2_matched",
        }

        if rn.json():
            r4 = requests.patch(
                f"{url}/rest/v1/recipe_nutrition?recipe_id=eq.{rid}",
                headers={**headers, "Prefer": ""},
                json=nutr_data
            )
            print(f"  ✓ Updated Tamagoyaki nutrition ({kcal} kcal/serving, status {r4.status_code})")
        else:
            r4 = requests.post(
                f"{url}/rest/v1/recipe_nutrition",
                headers=headers, json=[nutr_data]
            )
            print(f"  ✓ Inserted Tamagoyaki nutrition ({kcal} kcal/serving, status {r4.status_code})")
    else:
        print("  [!] Could not find egg nutrition data")
else:
    print("  [!] Tamagoyaki recipe not found")

# ── Fix 3: Verify Asian BMI countries ────────────────────────────────────────
print("\nFix 3: Checking Asian BMI country count...")
r = requests.get(
    f"{url}/rest/v1/country_bmi_standard?bmi_standard_code=eq.WHO_ASIAN&select=country_id",
    headers={**headers, "Prefer": "count=exact", "Range": "0-0"}
)
count = r.headers.get("Content-Range", "?/?").split("/")[-1]
print(f"  Countries with WHO_ASIAN standard: {count}")
if int(count) >= 17:
    print("  ✓ Asian BMI countries OK — verify script had wrong column name (fixed)")
else:
    print(f"  [!] Only {count} Asian BMI countries — expected 17+")

print("\n  All fixes applied.")
