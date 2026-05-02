"""
VITAE — Generate Allergen Tags SQL for new foods
=================================================
Tags the new UK_FCT (11), US_FCT (12), and SR_LEGACY (13) foods
with allergen keywords matching EU/FDA/FSSAI rules.

Generates SQL file to run in Supabase SQL Editor (avoids API rate limits).
"""
import os, requests, time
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


# Allergen keywords — same as tag_allergens.py
CONTAINS_RULES = {
    "GLUTEN": [
        "wheat", "flour", "bread", "pasta", "noodle", "macaroni", "semolina",
        "rye", "barley", "oat", "oats", "spelt", "bulgur", "couscous",
        "seitan", "biscuit", "cookie", "cake", "cracker", "malt", "beer",
        "chapati", "roti", "paratha", "naan", "vermicelli", "wheat germ",
        "wheat bran", "wheat flour",
    ],
    "MILK": [
        "milk", "dairy", "cream", "butter", "ghee", "cheese", "paneer",
        "curd", "yoghurt", "yogurt", "whey", "casein", "lactose",
        "buttermilk", "ice cream", "condensed milk", "evaporated milk",
        "milk powder", "mozzarella", "ricotta", "cheddar", "feta",
        "provolone", "cottage cheese",
    ],
    "EGGS": [
        "egg", "eggs", "albumin", "mayonnaise", "meringue", "omelette",
        "frittata", "quiche", "egg white", "egg yolk",
    ],
    "FISH": [
        "fish", "salmon", "tuna", "cod", "haddock", "sardine", "mackerel",
        "anchovy", "tilapia", "sole", "halibut", "bass", "trout", "herring",
        "pollock", "flounder", "snapper", "grouper", "fish sauce",
        "worcestershire",
    ],
    "CRUSTACEAN": [
        "prawn", "shrimp", "crab", "lobster", "crayfish", "langoustine",
        "scampi", "barnacle", "krill", "crawfish",
    ],
    "PEANUT": [
        "peanut", "groundnut", "monkey nut", "satay", "groundnut oil",
        "peanut butter",
    ],
    "SOYBEAN": [
        "soy", "soya", "tofu", "tempeh", "miso", "edamame", "soybean",
        "soy sauce", "soy milk", "soy protein", "soy lecithin",
    ],
    "TREENUT": [
        "almond", "hazelnut", "walnut", "cashew", "pistachio", "pecan",
        "macadamia", "brazil nut", "pine nut", "chestnut",
    ],
    "SESAME": [
        "sesame", "tahini", "til", "gingelly",
    ],
    "CELERY": [
        "celery", "celeriac",
    ],
    "MUSTARD": [
        "mustard", "rai", "sarson",
    ],
    "SULPHITE": [
        "sulphite", "sulfite", "wine", "dried fruit", "sultana", "raisin",
    ],
    "LUPIN": [
        "lupin", "lupini",
    ],
    "MOLLUSC": [
        "oyster", "mussel", "clam", "scallop", "squid", "octopus", "snail",
        "abalone", "cuttlefish",
    ],
}


def api_get(path):
    for attempt in range(5):
        try:
            return session.get(f"{URL}/rest/v1/{path}", headers=HDRS_GET, timeout=30)
        except Exception:
            time.sleep(3)
    return None


def main():
    print("=" * 60)
    print("  VITAE — Generate Allergen Tags SQL for new foods")
    print("=" * 60)

    # Get allergen ID map
    print("  Loading allergen IDs...")
    r = api_get("allergens?select=id,code")
    allergen_map = {a["code"]: a["id"] for a in r.json()}
    print(f"  Allergens: {len(allergen_map)}")

    # Get foods from new sources only (11=UK_FCT, 12=US_FCT, 13=SR_LEGACY)
    print("  Fetching new foods (UK_FCT + US_FCT + SR_LEGACY)...")
    new_foods = []
    for src in [11, 12, 13]:
        offset = 0
        while True:
            r = api_get(f"foods?source_id=eq.{src}&select=id,name_en&limit=1000&offset={offset}")
            if not r or r.status_code != 200:
                break
            batch = r.json()
            if not batch:
                break
            new_foods.extend(batch)
            offset += 1000
            time.sleep(0.5)
    print(f"  New foods to tag: {len(new_foods)}")

    # Tag each food
    print("  Generating allergen tags...")
    tags = []  # (food_id, allergen_id)
    counts = {code: 0 for code in CONTAINS_RULES.keys()}

    for food in new_foods:
        name = food["name_en"].lower()
        for allergen_code, keywords in CONTAINS_RULES.items():
            for kw in keywords:
                if kw in name:
                    allergen_id = allergen_map.get(allergen_code)
                    if allergen_id:
                        tags.append((food["id"], allergen_id))
                        counts[allergen_code] += 1
                    break  # one keyword match is enough

    # Deduplicate
    unique_tags = list(set(tags))
    print(f"  Unique tags generated: {len(unique_tags)}")

    print(f"\n  By allergen:")
    for code, n in counts.items():
        print(f"    {code:15s} {n} foods")

    # Generate SQL
    sql_path = "database/new_allergen_tags.sql"
    with open(sql_path, "w") as f:
        f.write("-- VITAE: Allergen tags for new foods (UK_FCT, US_FCT, SR_LEGACY)\n\n")

        chunk = 500
        for i in range(0, len(unique_tags), chunk):
            batch = unique_tags[i:i+chunk]
            f.write("INSERT INTO food_allergens (food_id, allergen_id, contains, may_contain) VALUES\n")
            values = [f"({fid}, {aid}, true, false)" for fid, aid in batch]
            f.write(",\n".join(values))
            f.write("\nON CONFLICT (food_id, allergen_id) DO NOTHING;\n\n")

    print(f"\n  SQL file: {sql_path}")
    print(f"  Total records: {len(unique_tags)}")
    print(f"  Next: paste {sql_path} into Supabase SQL Editor and Run")


if __name__ == "__main__":
    main()
