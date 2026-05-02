import os, requests
from dotenv import load_dotenv
load_dotenv()
h = {"apikey": os.getenv("SUPABASE_SERVICE_KEY"),
     "Authorization": "Bearer " + os.getenv("SUPABASE_SERVICE_KEY")}
url = os.getenv("SUPABASE_URL")

# Check culinary roles
r = requests.get(url + "/rest/v1/culinary_roles?select=*&limit=20", headers=h)
print("CULINARY ROLES:")
if isinstance(r.json(), list):
    for row in r.json():
        print(f"  id={row['id']}: {row.get('name', row)}")
else:
    print("  Table may not exist or different name")
    print(f"  Response: {r.json()}")

# Check sample foods with culinary_role_id
r = requests.get(url + "/rest/v1/foods?select=id,name_en,culinary_role_id&limit=10", headers=h)
print("\nSample foods with culinary_role_id:")
for row in r.json()[:10]:
    print(f"  id={row['id']} role={row['culinary_role_id']}: {row['name_en'][:50]}")
