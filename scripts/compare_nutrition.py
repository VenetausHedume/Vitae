import os, sys, requests
from dotenv import load_dotenv
sys.path.insert(0, '.')
from engine.recommendation import score_nutrition_quality, Recipe, UserContext, CityTier, fetch_ingredients_for_recipes
load_dotenv()
h = {"apikey": os.getenv("SUPABASE_SERVICE_KEY"),
     "Authorization": "Bearer " + os.getenv("SUPABASE_SERVICE_KEY")}
url = os.getenv("SUPABASE_URL")

# Get Tofu Dengaku
r = requests.get(url + "/rest/v1/recipes?name=eq.Tofu Dengaku (Miso-Glazed Tofu)&select=*", headers=h)
rec_data = r.json()[0]
print(f"Tofu Dengaku id={rec_data['id']}")
print(f"  calories_per_serving: {rec_data.get('calories_per_serving')}")
print(f"  protein_per_serving: {rec_data.get('protein_per_serving')}")
print(f"  carbs_per_serving: {rec_data.get('carbs_per_serving')}")
print(f"  fat_per_serving: {rec_data.get('fat_per_serving')}")

# And a FNDDS recipe for comparison
r = requests.get(url + "/rest/v1/recipes?name=eq.Soy nuts&select=*", headers=h)
if r.json():
    sn = r.json()[0]
    print(f"\nSoy nuts id={sn['id']}")
    print(f"  calories_per_serving: {sn.get('calories_per_serving')}")
    print(f"  protein_per_serving: {sn.get('protein_per_serving')}")
