import os, requests
from dotenv import load_dotenv
load_dotenv()
h = {"apikey": os.getenv("SUPABASE_SERVICE_KEY"),
     "Authorization": "Bearer " + os.getenv("SUPABASE_SERVICE_KEY")}
url = os.getenv("SUPABASE_URL")

# Get all unique food_ids referenced by REGIONAL recipes
print("Fetching regional recipe ingredients...")
ids = set()
offset = 0
while True:
    r = requests.get(url + f"/rest/v1/recipes?source_id=eq.10&select=id&limit=500&offset={offset}", headers=h)
    batch = r.json()
    if not batch: break
    for rec in batch:
        r2 = requests.get(url + f"/rest/v1/recipe_ingredients?recipe_id=eq.{rec['id']}&select=food_id", headers=h)
        for ing in r2.json():
            ids.add(ing["food_id"])
    if len(batch) < 500: break
    offset += 500

print(f"Total unique food_ids used by regional recipes: {len(ids)}")

# Check how many have nutrition data
with_nutrition = 0
without = []
for fid in ids:
    r = requests.get(url + f"/rest/v1/food_nutrition?food_id=eq.{fid}&select=food_id&limit=1", headers=h)
    if r.json():
        with_nutrition += 1
    else:
        without.append(fid)

print(f"With nutrition: {with_nutrition} ({100*with_nutrition/len(ids):.1f}%)")
print(f"Without nutrition: {len(without)} ({100*len(without)/len(ids):.1f}%)")
print(f"\nFirst 20 food_ids missing nutrition: {without[:20]}")
