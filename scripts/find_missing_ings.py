import os, requests
from dotenv import load_dotenv
load_dotenv()
h = {"apikey": os.getenv("SUPABASE_SERVICE_KEY"),
     "Authorization": "Bearer " + os.getenv("SUPABASE_SERVICE_KEY")}
url = os.getenv("SUPABASE_URL")

# Get all nutrition food_ids
nutri_ids = set()
offset = 0
while True:
    r = requests.get(url + f"/rest/v1/food_nutrition?select=food_id&limit=1000&offset={offset}", headers=h)
    batch = r.json()
    if not isinstance(batch, list) or not batch: break
    for row in batch: nutri_ids.add(row["food_id"])
    if len(batch) < 1000: break
    offset += 1000
print(f"Foods with nutrition: {len(nutri_ids)}")

# Search for each missing ingredient
MISSING = {
    "black-eyed peas": ("black-eyed", ["pea"]),
    "cassava":         ("cassava", ["cassava"]),
    "fava bean":       ("fava", ["bean"]),
    "groundnut":       ("groundnut", []),
    "kidney bean":     ("kidney bean", ["kidney"]),
    "maize":           ("maize", []),
    "maize flour":     ("maize flour", ["maize", "flour"]),
    "melon seeds":     ("melon seed", ["melon"]),
    "palm oil":        ("palm oil", ["palm", "oil"]),
    "pasta":           ("pasta", ["pasta"]),
    "plantain":        ("plantain", ["plantain"]),
    "soy sauce":       ("soy sauce", ["soy"]),
    "sweet potato starch noodles": ("sweet potato", ["starch"]),
    "teff flour":      ("teff", []),
    "water":           ("water", ["water"]),
}

found = {}
for ing, (search, must_have) in MISSING.items():
    r = requests.get(url + f"/rest/v1/foods?name_en=ilike.*{search}*&select=id,name_en&limit=30", headers=h)
    data = r.json() if isinstance(r.json(), list) else []
    best = None
    for f in data:
        if f["id"] not in nutri_ids: continue
        name_l = f["name_en"].lower()
        if must_have and not all(w in name_l for w in must_have): continue
        best = f
        break
    if best:
        found[ing] = (best["id"], best["name_en"])
        print(f"  [{ing:<30}] -> id={best['id']:>5}: {best['name_en'][:55]}")
    else:
        # Try without must_have filter
        for f in data:
            if f["id"] in nutri_ids:
                found[ing] = (f["id"], f["name_en"])
                print(f"  [{ing:<30}] -> id={f['id']:>5}: {f['name_en'][:55]} (relaxed)")
                break
        if ing not in found:
            print(f"  [{ing:<30}] -> NOT FOUND ({len(data)} results, none with nutrition)")
