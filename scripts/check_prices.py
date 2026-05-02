import os, requests
from dotenv import load_dotenv
load_dotenv()
h = {"apikey": os.getenv("SUPABASE_SERVICE_KEY"),
     "Authorization": "Bearer " + os.getenv("SUPABASE_SERVICE_KEY")}
url = os.getenv("SUPABASE_URL")

r = requests.get(url + "/rest/v1/food_prices_country?select=*&limit=5", headers=h)
print("PRICE TABLE SAMPLE:")
if isinstance(r.json(), list) and r.json():
    for k, v in r.json()[0].items():
        print(f"  {k}: {v}")

print("\nIndia top prices (rice, chicken, lentil):")
for fid, name in [(728, "Rice"), (2993, "Chicken"), (21396, "Lentils")]:
    r = requests.get(url + f"/rest/v1/food_prices_country?country_id=eq.1&food_id=eq.{fid}&select=price_per_kg_local", headers=h)
    data = r.json()
    price = data[0]["price_per_kg_local"] if isinstance(data, list) and data else "NO DATA"
    print(f"  {name} (id={fid}): {price} INR/kg")

print("\nSame foods across countries:")
for cid, cname, curr in [(1,"India","INR"), (23,"USA","USD"), (7,"Japan","JPY"), (32,"Germany","EUR")]:
    r = requests.get(url + f"/rest/v1/food_prices_country?country_id=eq.{cid}&food_id=eq.728&select=price_per_kg_local", headers=h)
    data = r.json()
    price = data[0]["price_per_kg_local"] if isinstance(data, list) and data else "NO DATA"
    print(f"  Rice in {cname}: {price} {curr}/kg")

print("\nPrice range check (India, first 20):")
r = requests.get(url + "/rest/v1/food_prices_country?country_id=eq.1&select=food_id,price_per_kg_local&order=price_per_kg_local.desc&limit=20", headers=h)
if isinstance(r.json(), list):
    for row in r.json()[:10]:
        print(f"  food_id={row['food_id']}: {row['price_per_kg_local']} INR/kg")
