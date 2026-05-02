import os, sys, requests
from dotenv import load_dotenv
sys.path.insert(0, '.')
load_dotenv()
h = {"apikey": os.getenv("SUPABASE_SERVICE_KEY"),
     "Authorization": "Bearer " + os.getenv("SUPABASE_SERVICE_KEY")}
url = os.getenv("SUPABASE_URL")

# Step 1: Get all 1993 food_ids used in recipes
print("Step 1: Getting all recipe food_ids...")
all_food_ids = set()
offset = 0
while True:
    r = requests.get(url + f"/rest/v1/recipe_ingredients?select=food_id&limit=1000&offset={offset}", headers=h)
    batch = r.json()
    if not isinstance(batch, list) or not batch: break
    for row in batch: all_food_ids.add(row["food_id"])
    if len(batch) < 1000: break
    offset += 1000
print(f"  {len(all_food_ids)} unique food_ids")

# Step 2: Get names for all these food_ids (batch query)
print("Step 2: Getting food names...")
food_names = {}
food_list = sorted(all_food_ids)
for i in range(0, len(food_list), 100):
    batch_ids = food_list[i:i+100]
    ids_str = ",".join(str(fid) for fid in batch_ids)
    r = requests.get(url + f"/rest/v1/foods?id=in.({ids_str})&select=id,name_en", headers=h)
    if isinstance(r.json(), list):
        for f in r.json():
            food_names[f["id"]] = f["name_en"]
print(f"  Got names for {len(food_names)} foods")

# Step 3: Categorize each food and assign baseline price
from engine.price_engine import FAO_REFERENCE_PRICES_USD

# Category -> default price per kg
CATEGORY_PRICES = {
    "grain":          0.60,
    "legume":         0.90,
    "animal_protein": 4.50,
    "seafood":        6.00,
    "egg":            2.50,
    "dairy":          2.00,
    "vegetable":      0.80,
    "fruit":          1.00,
    "nut_seed":       5.00,
    "fat_oil":        1.50,
    "sweetener":      0.70,
    "spice_herb":     4.00,
    "other":          1.50,
}

from engine.substitution import infer_category

food_prices_usd = {}
category_counts = {}
for fid, name in food_names.items():
    # Try exact match from FAO prices first
    matched = False
    name_lower = name.lower()
    for fao_name, fao_price in FAO_REFERENCE_PRICES_USD.items():
        if fao_name in name_lower:
            food_prices_usd[fid] = fao_price
            matched = True
            break
    
    if not matched:
        # Fall back to category-based pricing
        cat = infer_category(name, None, 1)
        food_prices_usd[fid] = CATEGORY_PRICES.get(cat, 1.50)
        category_counts[cat] = category_counts.get(cat, 0) + 1

print(f"\nStep 3: Categorized {len(food_prices_usd)} foods")
print(f"  FAO exact matches: {len(food_prices_usd) - sum(category_counts.values())}")
print(f"  Category-based: {sum(category_counts.values())}")
print(f"  Categories used: {dict(sorted(category_counts.items(), key=lambda x: -x[1]))}")

# Step 4: Get all countries
print("\nStep 4: Getting countries...")
r = requests.get(url + "/rest/v1/countries?is_active=eq.true&select=id,iso2,name,continent,ppp_factor,currency_code", headers=h)
countries = r.json() if isinstance(r.json(), list) else []
print(f"  {len(countries)} active countries")

# Step 5: Generate SQL
print("\nStep 5: Generating SQL...")
from engine.price_engine import REGION_MULTIPLIER

rows = []
for country in countries:
    cid = country["id"]
    ppp = float(country.get("ppp_factor") or 1.0)
    continent = country.get("continent", "")
    currency = country.get("currency_code", "USD")
    region_mult = REGION_MULTIPLIER.get(continent, 1.0)
    
    for fid, base_usd in food_prices_usd.items():
        local_price = round(base_usd * ppp * region_mult, 2)
        local_min = round(local_price * 0.80, 2)
        local_max = round(local_price * 1.20, 2)
        rows.append((fid, cid, local_price, local_min, local_max, currency))

print(f"  Total rows to insert: {len(rows)}")

# Write SQL in manageable chunks
with open("scripts/seed_all_prices.sql", "w", encoding="utf-8") as f:
    f.write("-- VITAE: Seed prices for ALL recipe ingredients x ALL countries\n")
    f.write(f"-- {len(food_prices_usd)} foods x {len(countries)} countries = {len(rows)} rows\n")
    f.write("-- Source: FAO FPMA 2024 baseline x PPP x region\n\n")
    
    # Delete existing prices for these foods
    f.write("-- Clear old prices for recipe ingredients\n")
    for i in range(0, len(food_list), 500):
        chunk = food_list[i:i+500]
        f.write(f"DELETE FROM food_prices_country WHERE food_id IN ({','.join(str(x) for x in chunk)});\n")
    f.write("\n")
    
    # Insert new prices in batches
    batch_size = 500
    for i in range(0, len(rows), batch_size):
        batch = rows[i:i+batch_size]
        f.write("INSERT INTO food_prices_country (food_id, country_id, estimated_price_local, estimated_min, estimated_max, currency_code) VALUES\n")
        vals = [f"({fid},{cid},{p},{pmin},{pmax},'{curr}')" for fid,cid,p,pmin,pmax,curr in batch]
        f.write(",\n".join(vals))
        f.write("\nON CONFLICT DO NOTHING;\n\n")

print(f"  SQL written to: scripts/seed_all_prices.sql")

# Show file size
fsize = os.path.getsize("scripts/seed_all_prices.sql")
print(f"  File size: {fsize / 1024 / 1024:.1f} MB")
