"""Inspect FNDDS input_food.csv to understand recipe -> ingredient structure."""
import csv

with open("data-sources/fndds/input_food.csv", encoding="utf-8") as f:
    rows = list(csv.DictReader(f))

print(f"Total rows: {len(rows)}")

# Unique recipes (fdc_id) and ingredients (sr_code)
recipe_ids = set(r["fdc_id"] for r in rows if r["fdc_id"])
sr_codes = set(r["sr_code"] for r in rows if r.get("sr_code"))
fdc_input_codes = set(r["fdc_of_input_food"] for r in rows if r.get("fdc_of_input_food"))

print(f"Unique recipe fdc_ids: {len(recipe_ids)}")
print(f"Unique sr_codes (ingredients): {len(sr_codes)}")
print(f"Unique fdc_of_input_food: {len(fdc_input_codes)}")

# How many have sr_code vs fdc_of_input_food
with_sr = sum(1 for r in rows if r.get("sr_code"))
with_fdc = sum(1 for r in rows if r.get("fdc_of_input_food"))
print(f"\nRows with sr_code: {with_sr}")
print(f"Rows with fdc_of_input_food: {with_fdc}")

# Sample a few rows
print(f"\nFirst 3 rows:")
for r in rows[:3]:
    print(f"  fdc_id={r['fdc_id']}, sr_code={r.get('sr_code')}, "
          f"fdc_input={r.get('fdc_of_input_food')}, "
          f"desc={r.get('sr_description', '')[:40]}, "
          f"gram_weight={r.get('gram_weight')}")

# Check sample sr_codes
print(f"\nSample sr_codes: {sorted(list(sr_codes))[:10]}")
