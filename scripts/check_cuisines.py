"""Check cuisine data availability in database."""
import requests, os
from collections import Counter
from dotenv import load_dotenv

load_dotenv()
URL = os.getenv("SUPABASE_URL")
KEY = os.getenv("SUPABASE_SERVICE_KEY")
H = {"apikey": KEY, "Authorization": f"Bearer {KEY}"}

# 1. Check countries table — does it have primary_cuisines?
print("=" * 60)
print("  COUNTRIES TABLE")
print("=" * 60)
r = requests.get(f"{URL}/rest/v1/countries?limit=1&select=*", headers=H)
if r.json():
    print("Columns:", list(r.json()[0].keys()))
    print("Sample row:")
    for k, v in r.json()[0].items():
        print(f"  {k}: {v}")

# 2. Check all distinct cuisine_types in recipes
print("\n" + "=" * 60)
print("  RECIPE CUISINE TYPES")
print("=" * 60)
cuisines = Counter()
offset = 0
while True:
    r = requests.get(
        f"{URL}/rest/v1/recipes?select=cuisine_type&limit=1000&offset={offset}",
        headers=H
    )
    batch = r.json()
    if not batch:
        break
    for rec in batch:
        ct = rec.get("cuisine_type") or "null"
        cuisines[ct] += 1
    if len(batch) < 1000:
        break
    offset += 1000

print(f"Total distinct cuisines: {len(cuisines)}")
print("\nBy count:")
for cuisine, count in cuisines.most_common():
    print(f"  {cuisine:30s} {count}")
