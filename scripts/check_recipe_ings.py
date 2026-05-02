import os, requests
from dotenv import load_dotenv
load_dotenv()
h = {"apikey": os.getenv("SUPABASE_SERVICE_KEY"),
     "Authorization": "Bearer " + os.getenv("SUPABASE_SERVICE_KEY")}
url = os.getenv("SUPABASE_URL")

# Count regional recipes
r = requests.get(url + "/rest/v1/recipes?source_id=eq.10&select=id", headers=h)
all_ids = [rec["id"] for rec in r.json()]
print(f"Total regional recipes: {len(all_ids)}")

# Sample first 15 and show their ingredient count
print("\nIngredient counts for first 15 regional recipes:")
zero_count = 0
for rid in all_ids[:15]:
    r1 = requests.get(url + f"/rest/v1/recipes?id=eq.{rid}&select=name", headers=h)
    name = r1.json()[0]["name"][:45] if r1.json() else "?"
    r2 = requests.get(url + f"/rest/v1/recipe_ingredients?recipe_id=eq.{rid}&select=food_id", headers=h)
    count = len(r2.json())
    if count == 0:
        zero_count += 1
    print(f"  id={rid:>5} [{count:>2} ings]: {name}")

# Now count how many of ALL 499 regional recipes have zero ingredients
print("\nScanning all regional recipes for ingredient count...")
zero_total = 0
non_zero_total = 0
for rid in all_ids:
    r2 = requests.get(url + f"/rest/v1/recipe_ingredients?recipe_id=eq.{rid}&select=food_id&limit=1", headers=h)
    if r2.json():
        non_zero_total += 1
    else:
        zero_total += 1

print(f"Regional recipes WITH ingredients: {non_zero_total}")
print(f"Regional recipes WITHOUT ingredients: {zero_total}")
