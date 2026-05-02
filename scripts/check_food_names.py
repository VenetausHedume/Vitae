import os, requests
from dotenv import load_dotenv
load_dotenv()
h = {"apikey": os.getenv("SUPABASE_SERVICE_KEY"),
     "Authorization": "Bearer " + os.getenv("SUPABASE_SERVICE_KEY")}
url = os.getenv("SUPABASE_URL")

# Find common ingredients using correct column name
for term in ["chicken", "tofu", "rice", "soy sauce", "pork", "beef", "egg", "onion", "garlic", "coconut", "peanut", "spinach"]:
    r = requests.get(url + f"/rest/v1/foods?name_en=ilike.*{term}*&is_raw=eq.true&select=id,name_en&limit=5", headers=h)
    data = r.json() if isinstance(r.json(), list) else []
    print(f"\n[{term}] found {len(data)} raw matches:")
    for f in data:
        print(f"  id={f['id']}: {f['name_en']}")
