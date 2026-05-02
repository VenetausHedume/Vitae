import os, requests
from dotenv import load_dotenv
load_dotenv()
h = {"apikey": os.getenv("SUPABASE_SERVICE_KEY"),
     "Authorization": "Bearer " + os.getenv("SUPABASE_SERVICE_KEY")}
url = os.getenv("SUPABASE_URL")

# Specifically find "honey" as the food itself (not a flavoring)
r = requests.get(url + "/rest/v1/foods?name_en=ilike.honey*&select=id,name_en&limit=20", headers=h)
data = r.json() if isinstance(r.json(), list) else []
print("Foods STARTING with 'honey':")
nutri_ids = set()
offset = 0
while True:
    r2 = requests.get(url + f"/rest/v1/food_nutrition?select=food_id&limit=1000&offset={offset}", headers=h)
    batch = r2.json()
    if not batch: break
    for row in batch: nutri_ids.add(row["food_id"])
    if len(batch) < 1000: break
    offset += 1000
for f in data:
    has_n = "YES" if f["id"] in nutri_ids else "no "
    print(f"  [nutrition:{has_n}] id={f['id']:>5}: {f['name_en']}")
