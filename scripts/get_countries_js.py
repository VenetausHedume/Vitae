import os, sys, requests
from dotenv import load_dotenv
load_dotenv()
h = {"apikey": os.getenv("SUPABASE_SERVICE_KEY"),
     "Authorization": "Bearer " + os.getenv("SUPABASE_SERVICE_KEY")}
url = os.getenv("SUPABASE_URL")

# Get all active countries for the dropdown
r = requests.get(url + "/rest/v1/countries?is_active=eq.true&select=id,iso2,name,continent,ppp_factor,currency_code&order=name", headers=h)
countries = r.json() if isinstance(r.json(), list) else []
print(f"Active countries: {len(countries)}")

# Build JS array
lines = []
for c in countries:
    ppp = c.get('ppp_factor') or 1.0
    curr = c.get('currency_code') or 'USD'
    cont = c.get('continent') or ''
    lines.append(f'{{id:{c["id"]},iso2:"{c["iso2"]}",name:"{c["name"]}",ppp:{ppp},curr:"{curr}",cont:"{cont}"}}')

js_array = "const COUNTRIES=[\n" + ",\n".join(lines) + "\n];"
print(js_array[:500])
print(f"...\nTotal: {len(lines)} countries")

# Save to file for use in the update script
with open("scripts/countries_js.txt", "w", encoding="utf-8") as f:
    f.write(js_array)
print("Saved to scripts/countries_js.txt")
