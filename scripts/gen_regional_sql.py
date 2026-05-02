"""
VITAE — Generate SQL for Regional Recipe Ingredients
=====================================================
Reads the REGIONAL_RECIPES list from seed_regional_recipes.py,
matches ingredient names to our foods table (preferring foods that
have nutrition data), and generates a SQL file.
"""
import os, sys, requests, time, importlib.util
from urllib.parse import quote
from dotenv import load_dotenv
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

load_dotenv()
URL = os.getenv("SUPABASE_URL")
KEY = os.getenv("SUPABASE_SERVICE_KEY")

session = requests.Session()
retries = Retry(total=5, backoff_factor=2, status_forcelist=[502, 503, 504])
session.mount("https://", HTTPAdapter(max_retries=retries))
HDRS_GET = {"apikey": KEY, "Authorization": f"Bearer {KEY}"}


def api_get(path):
    for attempt in range(5):
        try:
            return session.get(f"{URL}/rest/v1/{path}", headers=HDRS_GET, timeout=30)
        except Exception:
            time.sleep(3)
    return None


def load_seed_module():
    """Load REGIONAL_RECIPES from the seed script."""
    spec = importlib.util.spec_from_file_location(
        "seed_regional_recipes",
        "scripts/seed_regional_recipes.py"
    )
    module = importlib.util.module_from_spec(spec)
    # We need to suppress the script's main() execution
    # by reading the file and only extracting REGIONAL_RECIPES
    with open("scripts/seed_regional_recipes.py", encoding="utf-8") as f:
        source = f.read()
    
    # Find REGIONAL_RECIPES = [ ... ]
    namespace = {}
    # Extract just the list definition
    start = source.find("REGIONAL_RECIPES = [")
    if start == -1:
        print("[!] Could not find REGIONAL_RECIPES in seed file")
        return None
    
    # Find matching closing bracket
    bracket_count = 0
    in_string = False
    string_char = None
    end = start + len("REGIONAL_RECIPES = ")
    for i in range(end, len(source)):
        c = source[i]
        if in_string:
            if c == string_char and source[i-1] != '\\':
                in_string = False
        elif c in ('"', "'"):
            in_string = True
            string_char = c
        elif c == "[":
            bracket_count += 1
        elif c == "]":
            bracket_count -= 1
            if bracket_count == 0:
                end = i + 1
                break
    
    list_code = source[start:end]
    try:
        exec(list_code, namespace)
        return namespace.get("REGIONAL_RECIPES", [])
    except Exception as e:
        print(f"[!] Failed to parse: {e}")
        return None


def find_best_food(search_term, food_cache):
    """
    Find the best food match for an ingredient name.
    Strategy: prefer raw whole foods with nutrition data.
    """
    # Cache lookup first
    if search_term in food_cache:
        return food_cache[search_term]
    
    encoded = quote(f"*{search_term}*")
    
    # Search foods that have nutrition (inner join via food_nutrition)
    r = api_get(f"foods?name_en=ilike.{encoded}&select=id,name_en,is_raw,source_id&limit=20")
    if not r or r.status_code != 200:
        food_cache[search_term] = None
        return None
    
    results = r.json()
    if not results:
        food_cache[search_term] = None
        return None
    
    # Filter to only foods that have nutrition records
    # Check each result against food_nutrition
    best = None
    best_score = -1
    
    for food in results:
        # Score: prefer raw, prefer matching name length, prefer IFCT/USDA sources
        score = 0
        name = food["name_en"].lower()
        term = search_term.lower()
        
        # Direct word match scoring
        if name == term:
            score += 100
        elif name.startswith(term):
            score += 50
        elif f", {term}" in name or f"{term}," in name:
            score += 30
        elif term in name.split():
            score += 20
        elif term in name:
            score += 10
        
        # Prefer raw
        if food.get("is_raw"):
            score += 15
        
        # Prefer shorter names (less specific = more general match)
        score -= len(name) // 10
        
        # Prefer USDA Foundation (1), IFCT (2), AFCD (3), SR Legacy (13)
        if food["source_id"] in (1, 2, 3, 13):
            score += 10
        
        # Penalize obviously wrong matches
        bad_terms = ["restaurant", "fast food", "frozen meal", "infant", "baby"]
        if any(b in name for b in bad_terms):
            score -= 50
        
        if score > best_score:
            best_score = score
            best = food
    
    if best:
        # Verify it has nutrition
        r2 = api_get(f"food_nutrition?food_id=eq.{best['id']}&select=id&limit=1")
        if r2 and r2.json():
            food_cache[search_term] = best["id"]
            return best["id"]
        else:
            # Try the next best result with nutrition
            for food in sorted(results, key=lambda f: -len(f["name_en"])):
                r3 = api_get(f"food_nutrition?food_id=eq.{food['id']}&select=id&limit=1")
                if r3 and r3.json():
                    food_cache[search_term] = food["id"]
                    return food["id"]
    
    food_cache[search_term] = None
    return None


def main():
    print("=" * 60)
    print("  VITAE — Generate Regional Recipe Ingredients SQL")
    print("=" * 60)

    # Load seed data
    print("  Loading seed data...")
    recipes_data = load_seed_module()
    if not recipes_data:
        print("  [!] Failed to load seed data")
        return
    print(f"  Loaded {len(recipes_data)} regional recipes")

    # Get regional recipes from DB (source_id = 10)
    print("  Fetching regional recipes from DB...")
    db_recipes = {}  # name lowercase -> id
    offset = 0
    while True:
        r = api_get(f"recipes?source_id=eq.10&select=id,name&limit=500&offset={offset}")
        if not r or r.status_code != 200:
            break
        batch = r.json()
        if not batch:
            break
        for rec in batch:
            db_recipes[rec["name"].lower().strip()] = rec["id"]
        offset += 500
        time.sleep(0.5)
    print(f"  DB regional recipes: {len(db_recipes)}")

    # Match ingredients
    food_cache = {}
    values = []
    matched_recipes = 0
    skipped_recipes = 0
    total_ingredients = 0
    matched_ingredients = 0

    for recipe in recipes_data:
        name = recipe["name"].lower().strip()
        recipe_id = db_recipes.get(name)
        if not recipe_id:
            skipped_recipes += 1
            print(f"  [!] Recipe not in DB: {recipe['name']}")
            continue
        
        matched_recipes += 1
        servings = recipe.get("servings", 1)
        
        for ingredient_name, grams_per_serving in recipe["ingredients"]:
            total_ingredients += 1
            food_id = find_best_food(ingredient_name, food_cache)
            
            if food_id:
                # Total recipe weight = grams_per_serving * servings
                total_grams = round(grams_per_serving * servings, 2)
                values.append(f"({recipe_id}, {food_id}, {total_grams}, false)")
                matched_ingredients += 1
            else:
                print(f"  [!] No food: '{ingredient_name}' in {recipe['name']}")

    print(f"\n  Matched recipes: {matched_recipes} / {len(recipes_data)}")
    print(f"  Matched ingredients: {matched_ingredients} / {total_ingredients}")

    # Generate SQL
    sql_path = "database/regional_ingredients.sql"
    with open(sql_path, "w") as f:
        f.write("-- VITAE: Regional Recipe Ingredients\n")
        f.write("-- Auto-generated from seed_regional_recipes.py\n\n")
        f.write("DELETE FROM recipe_ingredients WHERE recipe_id IN (\n")
        f.write("  SELECT id FROM recipes WHERE source_id = 10\n")
        f.write(");\n\n")
        
        if values:
            f.write("INSERT INTO recipe_ingredients (recipe_id, food_id, quantity_g, is_optional) VALUES\n")
            f.write(",\n".join(values))
            f.write("\nON CONFLICT DO NOTHING;\n")

    print(f"\n  SQL file: {sql_path}")
    print(f"  {len(values)} records ready")
    print(f"\n  Next: paste {sql_path} into Supabase SQL Editor and Run.")


if __name__ == "__main__":
    main()
