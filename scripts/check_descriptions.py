import os, requests
from dotenv import load_dotenv
load_dotenv()
h = {"apikey": os.getenv("SUPABASE_SERVICE_KEY"),
     "Authorization": "Bearer " + os.getenv("SUPABASE_SERVICE_KEY")}
url = os.getenv("SUPABASE_URL")

r = requests.get(url + "/rest/v1/exercises?is_active=eq.true&select=id,name,description&order=id", headers=h)
has_desc = sum(1 for e in r.json() if e.get("description"))
print(f"Exercises with description: {has_desc}/59")
print("\nSample descriptions:")
for e in r.json()[:5]:
    desc = (e.get("description") or "NONE")[:80]
    print(f"  {e['name']}: {desc}")
