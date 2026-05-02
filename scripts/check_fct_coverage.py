"""Check coverage of UK_fct.xlsx and US_fct.xlsx against unmatched INDB codes."""
import openpyxl, json

# Load the unmatched codes from our previous analysis
with open("scripts/indb_ingredient_map.json") as f:
    mapping = json.load(f)

all_unmatched = set(mapping["auto_matched"].keys()) | set(mapping["no_match"].keys())
print(f"Total unmatched INDB codes: {len(all_unmatched)}")

# Load UK_fct.xlsx
wb = openpyxl.load_workbook("data-sources/indb/UK_fct.xlsx", read_only=True)
ws = wb.active
rows = list(ws.iter_rows(values_only=True))
header = rows[0]
data = rows[1:]

print(f"\nUK_fct.xlsx:")
print(f"  Columns: {[str(c or '') for c in header]}")
print(f"  Total rows: {len(data)}")

uk_codes = set()
uk_foods = {}
for r in data:
    code = str(r[2] or "").strip()
    name = str(r[3] or "").strip()
    if code:
        uk_codes.add(code)
        uk_foods[code] = {
            "code": code,
            "name": name,
            "energy_kcal": r[6],
            "carb_g": r[7],
            "protein_g": r[8],
            "fat_g": r[9],
            "fibre_g": r[11],
        }

uk_matched = all_unmatched.intersection(uk_codes)
print(f"  Codes matching our unmatched: {len(uk_matched)} / {len(all_unmatched)}")

# Check US_fct.xlsx if it exists
try:
    wb2 = openpyxl.load_workbook("data-sources/indb/US_fct.xlsx", read_only=True)
    ws2 = wb2.active
    rows2 = list(ws2.iter_rows(values_only=True))
    header2 = rows2[0]
    data2 = rows2[1:]
    
    print(f"\nUS_fct.xlsx:")
    print(f"  Columns: {[str(c or '') for c in header2[:12]]}")
    print(f"  Total rows: {len(data2)}")
    
    us_codes = set()
    for r in data2:
        code = str(r[2] or "").strip() if len(r) > 2 else ""
        if code:
            us_codes.add(code)
    
    us_matched = all_unmatched.intersection(us_codes)
    still_missing = all_unmatched - uk_codes - us_codes
    print(f"  Codes matching our unmatched: {len(us_matched)} / {len(all_unmatched)}")
except FileNotFoundError:
    us_codes = set()
    us_matched = set()
    still_missing = all_unmatched - uk_codes
    print("\nUS_fct.xlsx: not downloaded yet")

print(f"\nCoverage summary:")
print(f"  Covered by UK_fct: {len(uk_matched)}")
print(f"  Covered by US_fct: {len(us_matched - uk_matched)} (additional)")
print(f"  Still missing:     {len(still_missing)}")

if still_missing:
    # Load names for missing codes
    wb3 = openpyxl.load_workbook("data-sources/indb/recipes.xlsx", read_only=True)
    ws3 = wb3.active
    rows3 = list(ws3.iter_rows(values_only=True))[1:]
    code_names = {}
    for r in rows3:
        code = str(r[9] or "").strip()
        name = str(r[8] or "").strip()
        if code and code not in code_names:
            code_names[code] = name
    
    print(f"\n  Still missing codes:")
    for code in sorted(still_missing):
        print(f"    {code:12s}  {code_names.get(code, 'UNKNOWN')[:55]}")

# Show sample UK_fct entries with nutrition
print(f"\n  Sample UK_fct entries with nutrition:")
for code in sorted(list(uk_matched))[:10]:
    f = uk_foods[code]
    print(f"    {code:12s} {f['name'][:35]:37s} {f['energy_kcal'] or '?':>6} kcal  {f['protein_g'] or '?':>6} prot")
