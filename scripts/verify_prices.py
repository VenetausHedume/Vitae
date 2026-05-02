import os, requests
from dotenv import load_dotenv
load_dotenv()
h = {"apikey": os.getenv("SUPABASE_SERVICE_KEY"),
     "Authorization": "Bearer " + os.getenv("SUPABASE_SERVICE_KEY")}
url = os.getenv("SUPABASE_URL")

# Count total price rows
r = requests.head(url + "/rest/v1/food_prices_country?select=id", headers={**h, "Prefer": "count=exact"})
print(f"Total price rows in DB: {r.headers.get('content-range', '?')}")

# Check our key ingredients have prices in India
print("\nIndia prices for key ingredients:")
for fid, name in [(728, "Rice"), (2993, "Chicken"), (21396, "Lentils"), (21451, "Tofu"), (596, "Onion"), (737, "Peanuts"), (600, "Garlic")]:
    r = requests.get(url + f"/rest/v1/food_prices_country?food_id=eq.{fid}&country_id=eq.1&select=estimated_price_local,currency_code", headers=h)
    data = r.json()
    if isinstance(data, list) and data:
        print(f"  {name:<12} = {data[0]['estimated_price_local']} {data[0]['currency_code']}/kg")
    else:
        print(f"  {name:<12} = NO DATA")

# Check across countries
print("\nRice price across countries:")
for cid, cname in [(1,"India"), (23,"USA"), (7,"Japan"), (32,"Germany"), (35,"Nigeria")]:
    r = requests.get(url + f"/rest/v1/food_prices_country?food_id=eq.728&country_id=eq.{cid}&select=estimated_price_local,currency_code", headers=h)
    data = r.json()
    if isinstance(data, list) and data:
        print(f"  {cname:<12} = {data[0]['estimated_price_local']} {data[0]['currency_code']}/kg")
    else:
        print(f"  {cname:<12} = NO DATA")

# Count unique food_ids with prices
r = requests.get(url + "/rest/v1/food_prices_country?select=food_id&limit=1000", headers=h)
fids = set()
if isinstance(r.json(), list):
    for row in r.json(): fids.add(row["food_id"])
    # Get more
    offset = 1000
    while True:
        r = requests.get(url + f"/rest/v1/food_prices_country?select=food_id&limit=1000&offset={offset}", headers=h)
        batch = r.json()
        if not isinstance(batch, list) or not batch: break
        for row in batch: fids.add(row["food_id"])
        if len(batch) < 1000: break
        offset += 1000
print(f"\nUnique food_ids with prices: {len(fids)}")
print(f"Target was: 1993")
print(f"Coverage: {'PASS' if len(fids) >= 1993 else 'FAIL - need to re-paste missing chunks'}")
