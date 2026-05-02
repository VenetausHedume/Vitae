"""Recount cuisines using correct column name."""
import csv
from collections import Counter

with open("data-sources/culinarydb/01_Recipe_Details.csv", encoding="utf-8") as f:
    reader = csv.DictReader(f)
    cuisines = Counter()
    for row in reader:
        cuisines[row.get("Cuisine", "?")] += 1

print(f"Unique cuisines: {len(cuisines)}")
print(f"\nBy count:")
for cuisine, count in cuisines.most_common():
    print(f"  {cuisine:30s} {count}")
