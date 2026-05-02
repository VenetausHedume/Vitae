"""Inspect CulinaryDB structure."""
import csv
from collections import Counter

BASE = "data-sources/culinarydb"

# 1. Recipe Details
print("=" * 65)
print("  01_Recipe_Details.csv")
print("=" * 65)
with open(f"{BASE}/01_Recipe_Details.csv", encoding="utf-8") as f:
    reader = csv.DictReader(f)
    rows = list(reader)
print(f"Columns: {list(rows[0].keys())}")
print(f"Total rows: {len(rows)}")
print(f"\nSample rows:")
for r in rows[:3]:
    print(f"  {r}")

# Count recipes per regional cuisine
cuisines = Counter(r.get("Regional Cuisine", "") for r in rows)
print(f"\nUnique regional cuisines: {len(cuisines)}")
print(f"\nBy count:")
for cuisine, count in cuisines.most_common():
    print(f"  {cuisine:25s} {count}")

# 2. Ingredients
print("\n" + "=" * 65)
print("  02_Ingredients.csv")
print("=" * 65)
with open(f"{BASE}/02_Ingredients.csv", encoding="utf-8") as f:
    reader = csv.DictReader(f)
    rows2 = list(reader)
print(f"Columns: {list(rows2[0].keys())}")
print(f"Total rows: {len(rows2)}")
print(f"\nSample rows:")
for r in rows2[:5]:
    print(f"  {r}")

# 3. Compound Ingredients
print("\n" + "=" * 65)
print("  03_Compound_Ingredients.csv")
print("=" * 65)
with open(f"{BASE}/03_Compound_Ingredients.csv", encoding="utf-8") as f:
    reader = csv.DictReader(f)
    rows3 = list(reader)
print(f"Columns: {list(rows3[0].keys())}")
print(f"Total rows: {len(rows3)}")
print(f"\nSample rows:")
for r in rows3[:3]:
    print(f"  {r}")

# 4. Recipe-Ingredients Aliases (big file - just sample)
print("\n" + "=" * 65)
print("  04_Recipe-Ingredients_Aliases.csv")
print("=" * 65)
with open(f"{BASE}/04_Recipe-Ingredients_Aliases.csv", encoding="utf-8") as f:
    reader = csv.DictReader(f)
    print(f"Columns: {reader.fieldnames}")
    sample = []
    for i, row in enumerate(reader):
        if i < 5:
            sample.append(row)
        if i > 100000:  # don't load all 22MB
            break
    for r in sample:
        print(f"  {r}")
