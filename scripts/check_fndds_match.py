"""Check how FNDDS ingredient sr_codes match our existing foods database."""
import csv, requests, os, time
from dotenv import load_dotenv
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

load_dotenv()
URL = os.getenv("SUPABASE_URL")
KEY = os.getenv("SUPABASE_SERVICE_KEY")
session = requests.Session()
retries = Retry(total=5, backoff_factor=2, status_forcelist=[502, 503, 504])
session.mount("https://", HTTPAdapter(max_retries=retries))
HDRS_GET = {"apikey": KEY, "Authorization": f"Bearer {KEY}"}


def api_get(path):
    for attempt in range(3):
        try:
            r = session.get(f"{URL}/rest/v1/{path}", headers=HDRS_GET, timeout=30)
            return r
        except Exception:
            time.sleep(3)
    return None


# Load FNDDS sr_codes
print("Loading FNDDS ingredient codes...")
with open("data-sources/fndds/input_food.csv", encoding="utf-8") as f:
    rows = list(csv.DictReader(f))

sr_codes = set(r["sr_code"] for r in rows if r.get("sr_code"))
sr_to_desc = {}
for r in rows:
    code = r.get("sr_code")
    if code and code not in sr_to_desc:
        sr_to_desc[code] = r.get("sr_description", "")

print(f"Unique FNDDS sr_codes: {len(sr_codes)}")

# Check FNDDS recipe matching first (should all match)
print("\nChecking recipe matching...")
recipe_fdc_ids = set(r["fdc_id"] for r in rows if r["fdc_id"])

# Get all FNDDS recipes from our DB (source_id for FNDDS = ?)
# First find FNDDS source_id
r = api_get("data_sources?code=eq.FNDDS&select=id")
if r and r.json():
    fndds_source_id = r.json()[0]["id"]
    print(f"FNDDS source_id in DB: {fndds_source_id}")
else:
    print("FNDDS source not found in DB")
    fndds_source_id = None

# Get all FNDDS recipes' source_recipe_ids
fndds_recipe_ids = set()
offset = 0
while fndds_source_id:
    r = api_get(f"recipes?source_id=eq.{fndds_source_id}&select=source_recipe_id&limit=1000&offset={offset}")
    if not r or r.status_code != 200:
        break
    batch = r.json()
    if not batch:
        break
    for rec in batch:
        fndds_recipe_ids.add(rec["source_recipe_id"])
    offset += 1000
    time.sleep(0.5)

print(f"FNDDS recipes in DB: {len(fndds_recipe_ids)}")
matched_recipes = recipe_fdc_ids & fndds_recipe_ids
print(f"Matched: {len(matched_recipes)} / {len(recipe_fdc_ids)}")

# Now check ingredient matching against USDA foods
# USDA has source_id from data_sources where code='USDA'
r = api_get("data_sources?code=eq.USDA&select=id")
usda_source_id = r.json()[0]["id"] if r and r.json() else None
print(f"\nUSDA source_id in DB: {usda_source_id}")

# Get all USDA source_food_ids
usda_codes = set()
offset = 0
while usda_source_id:
    r = api_get(f"foods?source_id=eq.{usda_source_id}&select=source_food_id&limit=1000&offset={offset}")
    if not r or r.status_code != 200:
        break
    batch = r.json()
    if not batch:
        break
    for f in batch:
        usda_codes.add(f["source_food_id"])
    offset += 1000
    time.sleep(0.5)

print(f"USDA foods in DB: {len(usda_codes)}")

# Try matching sr_codes directly
direct_matches = sr_codes & usda_codes
print(f"Direct sr_code matches with USDA source_food_id: {len(direct_matches)} / {len(sr_codes)}")

# Show samples
print(f"\nSample USDA codes in DB: {sorted(list(usda_codes))[:10]}")
print(f"Sample FNDDS sr_codes: {sorted(list(sr_codes))[:10]}")

# Show sample ingredient names
print(f"\nSample FNDDS ingredients (sr_code -> description):")
for code in sorted(list(sr_codes))[:15]:
    print(f"  {code:8s} -> {sr_to_desc[code][:60]}")
