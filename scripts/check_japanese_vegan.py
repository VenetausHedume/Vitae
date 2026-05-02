import os, requests
from dotenv import load_dotenv
load_dotenv()
h = {"apikey": os.getenv("SUPABASE_SERVICE_KEY"),
     "Authorization": "Bearer " + os.getenv("SUPABASE_SERVICE_KEY")}
url = os.getenv("SUPABASE_URL")

# Japanese vegan recipes
r = requests.get(url + "/rest/v1/recipes?cuisine_type=eq.japanese&is_vegan=eq.true&select=name", headers=h)
print(f"Japanese vegan (cuisine_type='japanese'): {len(r.json())}")
for row in r.json()[:20]:
    print("  -", row["name"])

# All vegan recipes in East Asian cuisine groups
print()
r = requests.get(url + "/rest/v1/recipes?cuisine_type=in.(japanese,korean,chinese,cantonese,sichuan)&is_vegan=eq.true&select=name,cuisine_type", headers=h)
print(f"East Asian vegan (all cuisines): {len(r.json())}")
for row in r.json()[:25]:
    print(f"  [{row['cuisine_type']:<10}] {row['name']}")

# Check what Japanese recipes we have total
r = requests.get(url + "/rest/v1/recipes?cuisine_type=eq.japanese&select=name,is_vegan,is_vegetarian", headers=h)
print()
print(f"All Japanese recipes: {len(r.json())}")
veg = sum(1 for x in r.json() if x["is_vegetarian"])
vgn = sum(1 for x in r.json() if x["is_vegan"])
print(f"  Vegetarian: {veg}")
print(f"  Vegan: {vgn}")
