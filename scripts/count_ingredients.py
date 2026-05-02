import os, requests
from dotenv import load_dotenv
load_dotenv()
h = {"apikey": os.getenv("SUPABASE_SERVICE_KEY"),
     "Authorization": "Bearer " + os.getenv("SUPABASE_SERVICE_KEY")}
url = os.getenv("SUPABASE_URL")

# Count ALL unique food_ids used across ALL recipe_ingredients
all_food_ids = set()
offset = 0
while True:
    r = requests.get(url + f"/rest/v1/recipe_ingredients?select=food_id&limit=1000&offset={offset}", headers=h)
    batch = r.json()
    if not isinstance(batch, list) or not batch: break
    for row in batch: all_food_ids.add(row["food_id"])
    if len(batch) < 1000: break
    offset += 1000

print(f"Total unique ingredients (food_ids) needed across ALL recipes: {len(all_food_ids)}")

# Total recipe_ingredients rows
print(f"Total recipe_ingredient rows scanned: {offset + len(batch) if batch else offset}")

# Total recipes
r = requests.head(url + "/rest/v1/recipes?select=id", headers={**h, "Prefer": "count=exact"})
print(f"Total recipes: {r.headers.get('content-range', '?')}")
