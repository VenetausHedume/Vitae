"""Check what the unmatched INDB food codes actually represent."""
import openpyxl

wb = openpyxl.load_workbook("data-sources/indb/recipes.xlsx", read_only=True)
ws = wb.active
rows = list(ws.iter_rows(values_only=True))[1:]

# Build code → name mapping from column 9 (food_code) and column 8 (food_name_org)
seen = {}
for r in rows:
    code = str(r[9] or "").strip()
    name = str(r[8] or "").strip()
    if code and code not in seen:
        seen[code] = name

# Check which are matched vs unmatched
import requests, os
from dotenv import load_dotenv
load_dotenv()
url = os.getenv("SUPABASE_URL")
key = os.getenv("SUPABASE_SERVICE_KEY")
headers = {"apikey": key, "Authorization": f"Bearer {key}"}

r = requests.get(f"{url}/rest/v1/foods?source_id=eq.2&select=id,source_food_id,name_en&limit=1000", headers=headers)
db_codes = {f["source_food_id"] for f in r.json()}

print("=" * 65)
print("  UNMATCHED INDB food codes (not in our foods table)")
print("=" * 65)

unmatched = []
matched = []
for code in sorted(seen.keys()):
    if code in db_codes:
        matched.append(code)
    else:
        unmatched.append(code)

print(f"\n  Matched: {len(matched)} / {len(seen)}")
print(f"  Unmatched: {len(unmatched)} / {len(seen)}")

print(f"\n  All {len(unmatched)} unmatched codes:\n")
for code in unmatched:
    print(f"    {code:15s}  {seen[code][:55]}")

# Count how many ingredient rows use unmatched codes
unmatched_set = set(unmatched)
total_rows = len(rows)
unmatched_rows = sum(1 for r in rows if str(r[9] or "").strip() in unmatched_set)
print(f"\n  Ingredient rows using unmatched codes: {unmatched_rows} / {total_rows}")
print(f"  Ingredient rows using matched codes:   {total_rows - unmatched_rows} / {total_rows}")
