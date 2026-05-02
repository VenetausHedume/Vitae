import os, requests
from dotenv import load_dotenv
load_dotenv()
h = {"apikey": os.getenv("SUPABASE_SERVICE_KEY"),
     "Authorization": "Bearer " + os.getenv("SUPABASE_SERVICE_KEY")}
url = os.getenv("SUPABASE_URL")

# Check nutrition for our test food_ids
for fid, name in [(2993, "Chicken mince"), (731, "Pork ground"), (737, "Peanuts raw")]:
    r = requests.get(url + f"/rest/v1/food_nutrition?food_id=eq.{fid}&select=calories_kcal,protein_g", headers=h)
    data = r.json()
    print(f"  food_id={fid} ({name}): {data if isinstance(data, list) else 'ERROR: ' + str(data)[:80]}")

# Find foods WITH nutrition for testing
print("\nFoods with nutrition (chicken):")
r = requests.get(url + "/rest/v1/foods?name_en=ilike.*chicken*raw*&select=id,name_en&limit=10", headers=h)
for f in r.json()[:5]:
    rn = requests.get(url + f"/rest/v1/food_nutrition?food_id=eq.{f['id']}&select=calories_kcal,protein_g&limit=1", headers=h)
    nd = rn.json()
    has = "YES" if isinstance(nd, list) and nd else "no"
    print(f"  id={f['id']} [{has}]: {f['name_en'][:50]}")
