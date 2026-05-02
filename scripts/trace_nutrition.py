import os, requests
from dotenv import load_dotenv
load_dotenv()
h = {"apikey": os.getenv("SUPABASE_SERVICE_KEY"),
     "Authorization": "Bearer " + os.getenv("SUPABASE_SERVICE_KEY")}
url = os.getenv("SUPABASE_URL")

# Check nutrition for each Tofu Dengaku ingredient
for fid in [21451, 489, 2297]:
    r = requests.get(url + f"/rest/v1/food_nutrition?food_id=eq.{fid}&select=calories_kcal,protein_g,carbs_g,fat_g", headers=h)
    data = r.json() if isinstance(r.json(), list) else []
    print(f"food_id={fid}: {data[0] if data else 'NO NUTRITION RECORD'}")
