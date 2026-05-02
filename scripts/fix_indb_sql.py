"""Fix the DELETE statement in indb_ingredients.sql"""
with open("database/indb_ingredients.sql", "r") as f:
    content = f.read()

old = """DELETE FROM recipe_ingredients WHERE recipe_id IN (
  SELECT id FROM recipes WHERE source_food_id IS NOT NULL
);"""

new = """DELETE FROM recipe_ingredients WHERE recipe_id IN (
  SELECT id FROM recipes WHERE source_id = 8
);"""

if old in content:
    content = content.replace(old, new)
    with open("database/indb_ingredients.sql", "w") as f:
        f.write(content)
    print("Fixed: DELETE statement now uses source_id = 8 (INDB)")
else:
    print("Pattern not found — may already be fixed")
