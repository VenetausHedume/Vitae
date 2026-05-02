import os, sys, requests
from dotenv import load_dotenv
sys.path.insert(0, '.')
from engine.recommendation import score_nutrition_quality, Recipe, UserContext, CityTier
load_dotenv()
h = {"apikey": os.getenv("SUPABASE_SERVICE_KEY"),
     "Authorization": "Bearer " + os.getenv("SUPABASE_SERVICE_KEY")}
url = os.getenv("SUPABASE_URL")

u = UserContext(user_id="t", country_id=7, country_iso2="JP", city_tier=CityTier.METRO,
    daily_calorie_target=2000, daily_budget_local=None, daily_budget_usd=None,
    currency_code="JPY", ppp_factor=107.0,
    dietary_restrictions=["VEG","VEGAN"], eats_beef=False, eats_pork=False,
    eats_chicken=False, eats_mutton=False, eats_seafood=False, eats_eggs=False,
    allergens=[], medical_conditions=[], equipment=["GAS_STOVE"])

# Load recipes
for name in ["Tofu Dengaku (Miso-Glazed Tofu)", "Yasai Itame (Vegetable Stir Fry)", "Soy nuts", "Edamame, cooked"]:
    r = requests.get(url + f"/rest/v1/recipes?name=eq.{name}&select=*", headers=h)
    if r.json():
        rd = r.json()[0]
        rec = Recipe(id=rd["id"], name=rd["name"], cuisine_type=rd.get("cuisine_type",""),
            meal_types=rd.get("meal_type") or [], difficulty=rd.get("difficulty",""),
            prep_time_mins=rd.get("prep_time_mins",0), cook_time_mins=rd.get("cook_time_mins",0),
            servings=rd.get("servings",1),
            calories_per_serving=rd.get("calories_per_serving"),
            protein_per_serving=rd.get("protein_per_serving"),
            carbs_per_serving=rd.get("carbs_per_serving"),
            fat_per_serving=rd.get("fat_per_serving"),
            fibre_per_serving=rd.get("fibre_per_serving"),
            is_vegetarian=rd.get("is_vegetarian",False), is_vegan=rd.get("is_vegan",False),
            is_gluten_free=rd.get("is_gluten_free",False))
        rec.ingredients = []
        score = score_nutrition_quality(rec, u)
        print(f"{name[:50]:<52} calories={rd.get('calories_per_serving')} protein={rd.get('protein_per_serving')} -> nutrition={score}")
