import requests, os
from dotenv import load_dotenv
load_dotenv()
h = {"apikey": os.getenv("SUPABASE_SERVICE_KEY"),
     "Authorization": f"Bearer {os.getenv('SUPABASE_SERVICE_KEY')}"}
r = requests.get(
    f"{os.getenv('SUPABASE_URL')}/rest/v1/countries?iso2=in.(IN,US)&select=id,iso2,name",
    headers=h
)
for c in r.json():
    print(c)
