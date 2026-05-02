"""
Fix IFCT nutrition batch — run once then delete.
"""
import re

with open('scripts/import_ifct.py', 'r') as f:
    content = f.read()

# Find the nutrition loop and replace it entirely
old_pattern = r'        nutr_batch = \[\]\n\n        for food in ifct_data:.*?nutr_batch\.append\(nutr_row\)'
new_code = '''        NUTR_FIELDS = [
            'calories_kcal','protein_g','carbohydrate_g','fat_g',
            'fibre_g','iron_mg','calcium_mg','vitamin_c_mg',
            'vitamin_a_mcg','vitamin_b12_mcg','folate_mcg'
        ]
        nutr_batch = []

        for food in ifct_data:
            db_id = food_id_map.get(food["code"])
            if not db_id:
                continue
            nutr_row = {'food_id': db_id, 'per_grams': 100, 'source_id': source_id}
            for field in NUTR_FIELDS:
                val = food.get(field)
                try:
                    nutr_row[field] = round(float(val), 4) if val is not None else None
                except (ValueError, TypeError):
                    nutr_row[field] = None
            nutr_batch.append(nutr_row)'''

result = re.sub(old_pattern, new_code, content, flags=re.DOTALL)

if result != content:
    with open('scripts/import_ifct.py', 'w') as f:
        f.write(result)
    print('Fixed successfully')
else:
    print('Pattern not matched — trying manual approach')
    # Find the line numbers around nutr_batch
    lines = content.split('\n')
    for i, line in enumerate(lines):
        if 'nutr_batch = []' in line and i > 200:
            print(f'Found nutr_batch at line {i+1}: {repr(line)}')
        if 'nutr_batch.append' in line and i > 200:
            print(f'Found append at line {i+1}: {repr(line)}')
