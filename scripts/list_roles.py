import requests, os
from dotenv import load_dotenv
load_dotenv()
url = os.getenv("SUPABASE_URL")
key = os.getenv("SUPABASE_SERVICE_KEY")
headers = {"apikey": key, "Authorization": f"Bearer {key}"}
r = requests.get(f"{url}/rest/v1/culinary_roles?select=id,code,name&order=id", headers=headers)
for role in r.json():
    print(f"  {role['id']:3d}  {role['code']:15s}  {role['name']}")
