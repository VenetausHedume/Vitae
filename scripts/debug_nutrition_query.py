import os, requests
from dotenv import load_dotenv
load_dotenv()
h = {"apikey": os.getenv("SUPABASE_SERVICE_KEY"),
     "Authorization": "Bearer " + os.getenv("SUPABASE_SERVICE_KEY")}
url = os.getenv("SUPABASE_URL")

# Exact same query the code uses
r = requests.get(url + "/rest/v1/food_nutrition?food_id=eq.2993&select=calories_kcal,protein_g,fat_g,carbs_g,fibre_g", headers=h)
print(f"Type: {type(r.json())}")
print(f"Response: {r.json()}")

# Try without fibre_g
r2 = requests.get(url + "/rest/v1/food_nutrition?food_id=eq.2993&select=calories_kcal,protein_g,fat_g,carbs_g", headers=h)
print(f"\nWithout fibre_g: {r2.json()}")
