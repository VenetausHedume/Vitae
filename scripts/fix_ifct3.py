"""Fix IFCT nutrition loop — final clean version."""

with open('scripts/import_ifct.py', 'r') as f:
    lines = f.readlines()

# Find the range to replace
start = None
end = None
for i, line in enumerate(lines):
    if i > 200 and '    nutr_batch = []\n' == line:
        start = i
    if start and '        nutr_batch.append(nutr_row)\n' == line:
        end = i
        break

print(f"Replacing lines {start+1} to {end+1}")

new_lines = [
    '    NUTR_FIELDS = [\n',
    "        'calories_kcal', 'protein_g', 'carbohydrate_g', 'fat_g',\n",
    "        'fibre_g', 'iron_mg', 'calcium_mg', 'vitamin_c_mg',\n",
    "        'vitamin_a_mcg', 'vitamin_b12_mcg', 'folate_mcg'\n",
    '    ]\n',
    '    nutr_batch = []\n',
    '\n',
    '    for food in ifct_data:\n',
    '        db_id = food_id_map.get(food["code"])\n',
    '        if not db_id:\n',
    '            continue\n',
    '        nutr_row = {"food_id": db_id, "per_grams": 100, "source_id": source_id}\n',
    '        for field in NUTR_FIELDS:\n',
    '            val = food.get(field)\n',
    '            try:\n',
    '                nutr_row[field] = round(float(val), 4) if val is not None else None\n',
    '            except (ValueError, TypeError):\n',
    '                nutr_row[field] = None\n',
    '        nutr_batch.append(nutr_row)\n',
]

new_content = lines[:start] + new_lines + lines[end+1:]

with open('scripts/import_ifct.py', 'w') as f:
    f.writelines(new_content)

print("Fixed. Run: python scripts/import_ifct.py")
