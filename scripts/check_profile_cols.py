import os, requests
from dotenv import load_dotenv
load_dotenv()
h = {"apikey": os.getenv("SUPABASE_SERVICE_KEY"),
     "Authorization": "Bearer " + os.getenv("SUPABASE_SERVICE_KEY")}
url = os.getenv("SUPABASE_URL")

r = requests.get(url + "/rest/v1/user_profiles?select=*&limit=1", headers=h)
if isinstance(r.json(), list):
    if r.json():
        print("Columns:", list(r.json()[0].keys()))
    else:
        print("Table exists but empty. Trying to get columns...")
        # Insert a dummy to see error
        r2 = requests.post(url + "/rest/v1/user_profiles", headers={**h, "Content-Type":"application/json", "Prefer":"return=representation"},
            json={"id":"00000000-0000-0000-0000-000000000000","name":"test"})
        print(f"Response: {r2.status_code} {r2.json()}")
else:
    print(f"Error: {r.json()}")
