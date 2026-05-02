import os, requests
from dotenv import load_dotenv
load_dotenv()
h = {"apikey": os.getenv("SUPABASE_SERVICE_KEY"),
     "Authorization": "Bearer " + os.getenv("SUPABASE_SERVICE_KEY")}
url = os.getenv("SUPABASE_URL")

# Get ALL food_ids that have nutrition records
print("Fetching all foods with nutrition data...")
all_with_nutrition = set()
offset = 0
while True:
    r = requests.get(url + f"/rest/v1/food_nutrition?select=food_id&limit=1000&offset={offset}", headers=h)
    batch = r.json()
    if not batch: break
    for row in batch:
        all_with_nutrition.add(row["food_id"])
    if len(batch) < 1000: break
    offset += 1000
print(f"Total foods with nutrition: {len(all_with_nutrition)}")

# For each ingredient name, find best-matching food that HAS nutrition
INGREDIENTS = ["chicken", "pork", "beef", "lamb", "mutton", "fish", "prawn",
    "egg", "tofu", "rice", "wheat flour", "rice flour", "rice noodles",
    "black bean", "chickpea", "lentil", "onion", "garlic", "ginger",
    "tomato", "potato", "carrot", "cabbage", "spinach", "pepper", "lettuce",
    "cucumber", "eggplant", "mushroom", "coconut", "peanut", "sesame",
    "sugar", "oil", "butter", "cheese", "milk", "yogurt", "lemon",
    "banana", "mango", "pineapple", "pumpkin", "broccoli", "sweet corn",
    "bean sprouts", "zucchini", "cream", "chocolate", "honey",
    "cinnamon", "coffee", "almond", "salt", "pea", "sweet potato",
    "turnip", "orange", "pear"]

print("\nFinding nutrition-backed food_ids:\n")
found = {}
for ing in INGREDIENTS:
    r = requests.get(url + f"/rest/v1/foods?name_en=ilike.*{ing}*&select=id,name_en&limit=50", headers=h)
    data = r.json() if isinstance(r.json(), list) else []
    # Pick first that has nutrition
    for f in data:
        if f["id"] in all_with_nutrition:
            found[ing] = (f["id"], f["name_en"])
            break
    if ing in found:
        fid, nm = found[ing]
        print(f"  [{ing:<15}] -> id={fid}: {nm[:55]}")
    else:
        print(f"  [{ing:<15}] -> NOT FOUND (found {len(data)} names but none had nutrition)")

print(f"\n{len(found)}/{len(INGREDIENTS)} ingredients mapped")

# Save to file
with open("scripts/ingredient_map.py", "w", encoding="utf-8") as fp:
    fp.write("# Auto-generated ingredient -> food_id mapping\n")
    fp.write("INGREDIENT_FOOD_IDS = {\n")
    for ing, (fid, nm) in found.items():
        fp.write(f'    "{ing}": {fid},  # {nm[:50]}\n')
    fp.write("}\n")
print("Saved to scripts/ingredient_map.py")
