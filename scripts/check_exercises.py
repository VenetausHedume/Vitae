import os, requests
from dotenv import load_dotenv
load_dotenv()
h = {"apikey": os.getenv("SUPABASE_SERVICE_KEY"),
     "Authorization": "Bearer " + os.getenv("SUPABASE_SERVICE_KEY")}
url = os.getenv("SUPABASE_URL")

print("=== All exercises by difficulty ===")
for diff in ["easy", "medium", "hard"]:
    r = requests.get(url + f"/rest/v1/exercises?difficulty=eq.{diff}&is_active=eq.true&select=name,muscle_groups,met_value&limit=100", headers=h)
    print(f"\n{diff.upper()} ({len(r.json())} exercises):")
    for ex in r.json()[:10]:
        print(f"  - {ex['name']:<35} MET={ex['met_value']} muscles={ex['muscle_groups']}")

print("\n=== Exercises suitable for obese users ===")
r = requests.get(url + "/rest/v1/exercises?suitable_for_obese=eq.true&is_active=eq.true&select=name,difficulty&limit=100", headers=h)
print(f"Count: {len(r.json())}")
for ex in r.json()[:10]:
    print(f"  - {ex['name']} ({ex['difficulty']})")

print("\n=== Movement pattern distribution ===")
r = requests.get(url + "/rest/v1/exercises?is_active=eq.true&select=movement_pattern", headers=h)
from collections import Counter
patterns = Counter(ex["movement_pattern"] for ex in r.json())
for pat, cnt in patterns.most_common():
    print(f"  {pat}: {cnt}")
