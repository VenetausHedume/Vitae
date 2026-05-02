"""
VITAE — Supabase Connection Test (simple version)
Uses only the 'requests' library — no build tools needed.

Run:
  python -m pip install requests
  python test_connection.py
"""

import requests
import json

URL = "https://igmcjyutddhvnwjtbcwn.supabase.co/rest/v1"
KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6ImlnbWNqeXV0ZGRodm53anRiY3duIiwicm9sZSI6ImFub24iLCJpYXQiOjE3NzQ2NTgwOTcsImV4cCI6MjA5MDIzNDA5N30.S-j-QU6qLtAMGm0OmH98YskCbSL8wTMhx8EM1L-V0_c"

HEADERS = {
    "apikey": KEY,
    "Authorization": f"Bearer {KEY}",
    "Content-Type": "application/json"
}

passed = 0
failed = 0

def check(label, condition, detail=""):
    global passed, failed
    icon = "+" if condition else "X"
    detail_str = f" -- {detail}" if detail else ""
    print(f"  [{icon}] {label}{detail_str}")
    if condition:
        passed += 1
    else:
        failed += 1

def query(table, params="select=id&limit=1"):
    try:
        r = requests.get(f"{URL}/{table}?{params}", headers=HEADERS, timeout=10)
        return r.status_code, r.json()
    except Exception as e:
        return 0, str(e)

print("")
print("=" * 45)
print("  VITAE - Supabase Connection Test")
print("=" * 45)
print("")

# 1. Basic connection
print("[1] Connection")
status, data = query("culinary_roles")
check("Supabase reachable", status == 200, f"HTTP {status}")
if status != 200:
    print(f"\n  Cannot connect. Got: {data}")
    print("  Check your URL and anon key.\n")
    exit(1)

# 2. RLS -- private tables return 0 rows for anon user
print("\n[2] RLS -- private tables blocked from public")
private = ["user_profiles", "meal_plans", "user_progress",
           "user_allergens", "daily_schedules"]
for t in private:
    status, data = query(t)
    rows = len(data) if isinstance(data, list) else 1
    check(f"RLS on {t}", rows == 0, f"{rows} rows visible (should be 0)")

# 3. Public tables readable
print("\n[3] Public tables readable")
public = ["culinary_roles", "allergens", "foods",
          "exercises", "countries", "bmi_standards"]
for t in public:
    status, data = query(t)
    check(f"{t} readable", status == 200, f"HTTP {status}")

# 4. Seed data row counts
print("\n[4] Seed data counts")
checks = {
    "data_sources":         7,
    "culinary_roles":       12,
    "allergens":            14,
    "dietary_restrictions": 6,
    "bmi_standards":        10,
    "ethnicity_bmi_map":    8,
    "exercise_categories":  4,
}
for table, expected in checks.items():
    status, data = query(table, "select=id")
    actual = len(data) if isinstance(data, list) else 0
    check(
        f"{table} ({expected} rows expected)",
        actual == expected,
        f"found {actual}"
    )

# 5. All 34 tables exist
print("\n[5] All 34 tables exist")
tables = [
    "data_sources","culinary_roles","allergens","dietary_restrictions",
    "foods","food_nutrition","food_allergens","food_dietary",
    "countries","food_availability","food_prices_base","food_prices_country",
    "food_substitutions","bmi_standards","ethnicity_bmi_map","country_bmi_standard",
    "exercise_categories","exercises","exercise_progressions",
    "user_profiles","user_allergens","user_dietary_restrictions",
    "user_food_overrides","user_custom_foods","user_notification_prefs",
    "community_price_reports","food_submissions",
    "meal_plans","meal_plan_items","daily_schedules","schedule_items",
    "user_progress","user_exercise_prefs","audit_log"
]
missing = []
for t in tables:
    status, data = query(t, "select=id&limit=0")
    if status not in (200, 406):
        missing.append(t)

check(
    "All 34 tables present",
    len(missing) == 0,
    f"missing: {missing}" if missing else "all found"
)

# Summary
total = passed + failed
print("")
print("=" * 45)
if failed == 0:
    print(f"  {passed}/{total} checks passed -- All good!")
    print("  Day 2 complete. Ready for Day 3.")
else:
    print(f"  {passed}/{total} passed -- {failed} failed. See above.")
print("=" * 45)
print("")
