import os, requests
from dotenv import load_dotenv
load_dotenv()
h = {"apikey": os.getenv("SUPABASE_SERVICE_KEY"),
     "Authorization": "Bearer " + os.getenv("SUPABASE_SERVICE_KEY")}
url = os.getenv("SUPABASE_URL")

# Find Tofu Dengaku and check its meal_type + equipment
r = requests.get(url + "/rest/v1/recipes?name=eq.Tofu Dengaku (Miso-Glazed Tofu)&select=id,name,meal_type,is_vegan", headers=h)
print("Tofu Dengaku:", r.json())

if r.json():
    rid = r.json()[0]["id"]
    # Check its equipment
    r2 = requests.get(url + f"/rest/v1/recipe_equipment?recipe_id=eq.{rid}&select=equipment_id", headers=h)
    print(f"Equipment links: {r2.json()}")

# Check East Asian vegan recipes with meal_type dinner
r = requests.get(url + "/rest/v1/recipes?cuisine_type=in.(japanese,korean,chinese,cantonese,sichuan)&is_vegan=eq.true&meal_type=cs.{dinner}&select=name,cuisine_type,meal_type", headers=h)
print(f"\nEast Asian vegan DINNER recipes: {len(r.json())}")
for row in r.json():
    print(f"  [{row['cuisine_type']}] {row['name']} - meals: {row['meal_type']}")
