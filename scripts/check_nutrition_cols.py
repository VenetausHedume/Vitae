import os, requests
from dotenv import load_dotenv
load_dotenv()
h = {"apikey": os.getenv("SUPABASE_SERVICE_KEY"),
     "Authorization": "Bearer " + os.getenv("SUPABASE_SERVICE_KEY")}
url = os.getenv("SUPABASE_URL")

r = requests.get(url + "/rest/v1/food_nutrition?food_id=eq.2993&select=*", headers=h)
data = r.json()
if isinstance(data, list) and data:
    print("food_nutrition columns:")
    for k, v in data[0].items():
        print(f"  {k}: {v}")
else:
    print(f"Response: {data}")
