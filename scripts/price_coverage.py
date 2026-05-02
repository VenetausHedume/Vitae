import os, requests
from dotenv import load_dotenv
load_dotenv()
h = {"apikey": os.getenv("SUPABASE_SERVICE_KEY"),
     "Authorization": "Bearer " + os.getenv("SUPABASE_SERVICE_KEY")}
url = os.getenv("SUPABASE_URL")

# 1. How many unique food_ids are in food_prices_country?
print("Checking price data coverage...\n")
r = requests.get(url + "/rest/v1/food_prices_country?select=food_id&limit=1000", headers=h)
price_food_ids = set()
if isinstance(r.json(), list):
    for row in r.json():
        price_food_ids.add(row["food_id"])
print(f"Unique food_ids WITH prices (sample): {len(price_food_ids)}")
print(f"Sample food_ids with prices: {sorted(list(price_food_ids))[:20]}")

# 2. How many countries have price data?
r = requests.get(url + "/rest/v1/food_prices_country?select=country_id&limit=1000", headers=h)
countries = set()
if isinstance(r.json(), list):
    for row in r.json():
        countries.add(row["country_id"])
print(f"\nCountries with price data: {len(countries)}")

# 3. Our 59 ingredient food_ids - how many have prices?
from sys import path
path.insert(0, "scripts")
from ingredient_map import INGREDIENT_FOOD_IDS
our_ids = set(INGREDIENT_FOOD_IDS.values())
print(f"\nOur ingredient food_ids: {len(our_ids)}")
overlap = our_ids & price_food_ids
print(f"Have prices: {len(overlap)}")
print(f"Missing prices: {len(our_ids - price_food_ids)}")
print(f"Missing food_ids: {sorted(our_ids - price_food_ids)[:20]}")

# 4. Check what price range looks like for foods that DO have prices
r = requests.get(url + "/rest/v1/food_prices_country?country_id=eq.1&select=food_id,estimated_price_local,display_price_local&order=food_id&limit=10", headers=h)
print(f"\nIndia prices sample (first 10 food_ids):")
if isinstance(r.json(), list):
    for row in r.json():
        print(f"  food_id={row['food_id']}: estimated={row['estimated_price_local']} display={row['display_price_local']}")
