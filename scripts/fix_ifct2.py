"""
Fix IFCT nutrition batch using exact line numbers.
Run once then delete.
"""

with open('scripts/import_ifct.py', 'r') as f:
    lines = f.readlines()

# Lines 309-331 (0-indexed: 308-330) contain the nutrition loop
# Print them first so we can see what we're replacing
print("Current lines 305-335:")
for i, line in enumerate(lines[304:334], start=305):
    print(f"{i}: {repr(line)}")

print("\nReplacing nutrition loop...")

# Find exact start and end
start = None
end = None
for i, line in enumerate(lines):
    if i > 200 and '    nutr_batch = []' in line and 'NUTR' not in line:
        start = i
    if start and '        nutr_batch.append(nutr_row)' in line:
        end = i
        break

if start is None or end is None:
    print(f"Could not find range. start={start}, end={end}")
else:
    print(f"Replacing lines {start+1} to {end+1}")

    new_lines = [
        '        NUTR_FIELDS = [\n',
        "            'calories_kcal','protein_g','carbohydrate_g','fat_g',\n",
        "            'fibre_g','iron_mg','calcium_mg','vitamin_c_mg',\n",
        "            'vitamin_a_mcg','vitamin_b12_mcg','folate_mcg'\n",
        '        ]\n',
        '    nutr_batch = []\n',
        '\n',
        '    for food in ifct_data:\n',
        '        db_id = food_id_map.get(food["code"])\n',
        '        if not db_id:\n',
        '            continue\n',
        "        nutr_row = {'food_id': db_id, 'per_grams': 100, 'source_id': source_id}\n",
        '        for field in NUTR_FIELDS:\n',
        '            val = food.get(field)\n',
        '            try:\n',
        '                nutr_row[field] = round(float(val), 4) if val is not None else None\n',
        '            except (ValueError, TypeError):\n',
        '                nutr_row[field] = None\n',
        '        nutr_batch.append(nutr_row)\n',
    ]

    # Keep everything before start, insert new, keep everything after end
    new_content = lines[:start] + new_lines + lines[end+1:]

    with open('scripts/import_ifct.py', 'w') as f:
        f.writelines(new_content)

    print("Done. Run: python scripts/import_ifct.py")
