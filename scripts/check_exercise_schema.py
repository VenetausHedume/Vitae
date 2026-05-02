import os, requests
from dotenv import load_dotenv
load_dotenv()
h = {"apikey": os.getenv("SUPABASE_SERVICE_KEY"),
     "Authorization": "Bearer " + os.getenv("SUPABASE_SERVICE_KEY")}
url = os.getenv("SUPABASE_URL")

# Check exercises table schema
r = requests.get(url + "/rest/v1/exercises?select=*&limit=2", headers=h)
print("EXERCISES sample:")
for row in r.json():
    for k, v in row.items():
        print(f"  {k}: {str(v)[:50]}")
    print()

# Check contraindications
r = requests.get(url + "/rest/v1/contraindications?select=*&limit=2", headers=h)
print("CONTRAINDICATIONS sample:")
for row in r.json():
    for k, v in row.items():
        print(f"  {k}: {str(v)[:50]}")
    print()

# Counts
for t in ["exercises", "medical_conditions", "contraindications"]:
    r = requests.head(url + f"/rest/v1/{t}?select=id", headers={**h, "Prefer": "count=exact"})
    print(f"  {t}: {r.headers.get('content-range', '?')}")
