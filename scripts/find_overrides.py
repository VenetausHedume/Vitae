import os, requests
from dotenv import load_dotenv
load_dotenv()
h = {"apikey": os.getenv("SUPABASE_SERVICE_KEY"),
     "Authorization": "Bearer " + os.getenv("SUPABASE_SERVICE_KEY")}
url = os.getenv("SUPABASE_URL")

# Get foods with nutrition
nutri_ids = set()
offset = 0
while True:
    r = requests.get(url + f"/rest/v1/food_nutrition?select=food_id&limit=1000&offset={offset}", headers=h)
    batch = r.json()
    if not batch: break
    for row in batch: nutri_ids.add(row["food_id"])
    if len(batch) < 1000: break
    offset += 1000

# Search for specific better matches for problematic ingredients
searches = {
    "egg":          ("egg, whole, raw", ["whole"]),
    "butter":       ("butter, unsalted", ["unsalted"]),
    "milk":         ("milk, whole", ["whole"]),
    "chocolate":    ("cocoa powder", ["cocoa"]),
    "honey":        ("honey", []),
    "sweet potato": ("sweet potato, raw", ["raw"]),
    "pea":          ("peas, green", ["peas"]),
}

for key, (search, must_have) in searches.items():
    r = requests.get(url + f"/rest/v1/foods?name_en=ilike.*{search}*&select=id,name_en&limit=30", headers=h)
    data = r.json() if isinstance(r.json(), list) else []
    print(f"\n[{key}] searching '{search}':")
    count = 0
    for f in data:
        if f["id"] in nutri_ids:
            nm_lower = f["name_en"].lower()
            if all(w in nm_lower for w in must_have):
                # Exclude obvious wrongs
                if key == "egg" and "plant" in nm_lower: continue
                if key == "butter" and ("fly" in nm_lower or "peanut" in nm_lower or "almond" in nm_lower): continue
                if key == "milk" and ("thistle" in nm_lower or "nut" in nm_lower or "soy" in nm_lower or "coconut" in nm_lower): continue
                if key == "honey" and ("bee" in nm_lower or "apple" in nm_lower or "dew" in nm_lower or "crisp" in nm_lower): continue
                if key == "sweet potato" and "leaf" in nm_lower: continue
                if key == "sweet potato" and "leaves" in nm_lower: continue
                if key == "pea" and ("nut" in nm_lower or "ch" in nm_lower or "r" in nm_lower[:3]): continue
                print(f"  id={f['id']:>5}: {f['name_en'][:60]}")
                count += 1
                if count >= 3: break
