import os, requests
from dotenv import load_dotenv
load_dotenv()
h = {"apikey": os.getenv("SUPABASE_SERVICE_KEY"),
     "Authorization": "Bearer " + os.getenv("SUPABASE_SERVICE_KEY")}
url = os.getenv("SUPABASE_URL")

# Get sample of foods with ALL columns
r = requests.get(url + "/rest/v1/foods?select=*&limit=3", headers=h)
data = r.json() if isinstance(r.json(), list) else [r.json()]
print("Sample food row:")
for row in data:
    for k, v in row.items():
        vs = str(v)[:60]
        print(f"  {k}: {vs}")
    print()

# Check foods count
r = requests.head(url + "/rest/v1/foods?select=id", headers={**h, "Prefer": "count=exact"})
print(f"Total foods: {r.headers.get('content-range', '?')}")
