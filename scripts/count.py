"""VITAE — Database Summary Count"""
import requests, os
from dotenv import load_dotenv
load_dotenv()
url = os.getenv("SUPABASE_URL")
key = os.getenv("SUPABASE_SERVICE_KEY")
H = {"apikey": key, "Authorization": f"Bearer {key}",
     "Prefer": "count=exact", "Range-Unit": "items", "Range": "0-0"}


def count(table):
    try:
        r = requests.get(f"{url}/rest/v1/{table}?select=id", headers=H, timeout=20)
        cr = r.headers.get("Content-Range", "")
        if "/" in cr:
            return int(cr.split("/")[1])
        return 0
    except Exception:
        return -1


tables = [
    ("Foods & Nutrition", [
        ("Total foods", "foods"),
        ("Nutrition records", "food_nutrition"),
        ("Allergen tags", "food_allergens"),
        ("Availability tags", "food_availability"),
        ("Base prices", "food_prices_base"),
        ("Country prices", "food_prices_country"),
        ("Substitution records", "food_substitutions"),
    ]),
    ("Exercise Library", [
        ("Exercises", "exercises"),
        ("Exercise progressions", "exercise_progressions"),
    ]),
    ("Reference Data", [
        ("Countries", "countries"),
        ("Allergens", "allergens"),
        ("Culinary roles", "culinary_roles"),
        ("Dietary restrictions", "dietary_restrictions"),
        ("Data sources", "data_sources"),
        ("BMI standards", "bmi_standards"),
        ("Ethnicity BMI mappings", "ethnicity_bmi_map"),
        ("Exercise categories", "exercise_categories"),
    ]),
    ("Recipes & Equipment (v2)", [
        ("Recipes", "recipes"),
        ("Recipe nutrition records", "recipe_nutrition"),
        ("Recipe ingredients", "recipe_ingredients"),
        ("Cooking equipment types", "cooking_equipment"),
        ("Recipe equipment links", "recipe_equipment"),
    ]),
    ("Medical & Safety (v2)", [
        ("Medical conditions", "medical_conditions"),
        ("Exercise contraindications", "exercise_contraindications"),
    ]),
    ("Users & Plans", [
        ("User profiles", "user_profiles"),
        ("Meal plans", "meal_plans"),
        ("Daily schedules", "daily_schedules"),
        ("Progress records", "user_progress"),
    ]),
]

print("=" * 55)
print("  VITAE — Full Database Summary")
print("=" * 55)
for section, items in tables:
    print(f"  {section}")
    for label, table in items:
        c = count(table)
        print(f"  {label:35s} {c}")
print("=" * 55)
