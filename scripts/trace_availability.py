import os, requests
from dotenv import load_dotenv
load_dotenv()
h = {"apikey": os.getenv("SUPABASE_SERVICE_KEY"),
     "Authorization": "Bearer " + os.getenv("SUPABASE_SERVICE_KEY")}
url = os.getenv("SUPABASE_URL")

r = requests.get(url + "/rest/v1/recipes?name=eq.Tofu Dengaku (Miso-Glazed Tofu)&select=id", headers=h)
rid = r.json()[0]["id"]
print(f"Tofu Dengaku id = {rid}")

r = requests.get(url + f"/rest/v1/recipe_ingredients?recipe_id=eq.{rid}&select=food_id,quantity_g", headers=h)
ings = r.json()
print(f"Raw ingredients response: {ings}")
print(f"Ingredient count: {len(ings)}")

for ing in ings:
    fid = ing["food_id"]
    qty = ing.get("quantity_g", "?")
    rf = requests.get(url + f"/rest/v1/foods?id=eq.{fid}&select=name", headers=h)
    food_data = rf.json()
    fname = food_data[0]["name"] if (isinstance(food_data, list) and food_data) else str(food_data)
    ra = requests.get(url + f"/rest/v1/food_availability?food_id=eq.{fid}&country_id=eq.7&select=is_available", headers=h)
    avail_data = ra.json()
    if isinstance(avail_data, list) and avail_data:
        avail = "YES" if avail_data[0]["is_available"] else "NO"
    else:
        avail = "NO RECORD"
    print(f"  food_id={fid} qty={qty}g: {fname[:40]:<40} | Japan availability: {avail}")
