import sys, requests, os
sys.path.insert(0, '.')
from dotenv import load_dotenv
load_dotenv()
h = {"apikey": os.getenv("SUPABASE_SERVICE_KEY"),
     "Authorization": "Bearer " + os.getenv("SUPABASE_SERVICE_KEY")}
url = os.getenv("SUPABASE_URL")

# Get all our 6 Japanese vegan recipes
r = requests.get(url + "/rest/v1/recipes?cuisine_type=eq.japanese&is_vegan=eq.true&select=id,name,meal_type,is_vegan,is_vegetarian", headers=h)
print("Japanese vegan recipes in DB:")
for rec in r.json():
    print(f"  id={rec['id']} is_vegan={rec['is_vegan']} is_veg={rec['is_vegetarian']} meals={rec['meal_type']}: {rec['name']}")

# Now check if their ingredients contain any non-vegan food
print("\nChecking for animal products in Tofu Dengaku ingredients:")
r = requests.get(url + "/rest/v1/recipes?name=eq.Tofu Dengaku (Miso-Glazed Tofu)&select=id", headers=h)
rid = r.json()[0]["id"]
r = requests.get(url + f"/rest/v1/recipe_ingredients?recipe_id=eq.{rid}&select=food_id", headers=h)
for ing in r.json():
    fid = ing["food_id"]
    rf = requests.get(url + f"/rest/v1/foods?id=eq.{fid}&select=name_en,meat_type", headers=h)
    if rf.json():
        f = rf.json()[0]
        print(f"  food_id={fid}: meat_type={f.get('meat_type')} | {f['name_en'][:55]}")
