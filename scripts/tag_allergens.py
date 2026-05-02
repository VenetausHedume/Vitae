"""
VITAE — Day 4: Allergen Tagging Script
=======================================
Tags every food in the database with which of the 14 official
allergens it contains or may contain.

Sources:
- EU Regulation No. 1169/2011 (14 allergens)
- FDA FALCPA + FASTER Act (9 allergens)
- FSSAI Food Safety and Standards (Labelling) Regulations 2020

Safety rule: when in doubt, TAG IT. False positives are safe.
False negatives send people to hospital.

Usage: python scripts/tag_allergens.py
"""

import os, sys, requests
from dotenv import load_dotenv

load_dotenv()

SUPABASE_URL = os.getenv("SUPABASE_URL")
SERVICE_KEY  = os.getenv("SUPABASE_SERVICE_KEY")

if not SERVICE_KEY:
    print("\n  ERROR: SUPABASE_SERVICE_KEY not found in .env\n")
    sys.exit(1)

HEADERS = {
    "apikey": SERVICE_KEY,
    "Authorization": f"Bearer {SERVICE_KEY}",
    "Content-Type": "application/json",
    "Prefer": "resolution=merge-duplicates"
}

# ── Allergen keyword rules ────────────────────────────────────────────────────
# For each allergen code, a list of keywords that if found in the food name
# means the food CONTAINS that allergen.
# Safety principle: these lists are intentionally broad.

CONTAINS_RULES = {
    "GLUTEN": [
        "wheat", "flour", "bread", "pasta", "noodle", "macaroni", "semolina",
        "suji", "sooji", "maida", "atta", "rye", "barley", "oat", "oats",
        "spelt", "bulgur", "couscous", "seitan", "biscuit", "cookie", "cake",
        "cracker", "malt", "beer", "chapati", "roti", "paratha", "puri",
        "naan", "dosa", "idli", "upma", "poha", "vermicelli", "sevai",
        "daliya", "dalia", "broken wheat", "wheat germ", "wheat bran",
    ],
    "MILK": [
        "milk", "dairy", "cream", "butter", "ghee", "cheese", "paneer",
        "curd", "yoghurt", "yogurt", "whey", "casein", "lactose", "lassi",
        "buttermilk", "kheer", "rabdi", "rabri", "kulfi", "ice cream",
        "condensed milk", "evaporated milk", "milk powder", "chaas",
        "dahi", "mozzarella", "ricotta",
    ],
    "EGGS": [
        "egg", "eggs", "albumin", "mayonnaise", "meringue", "omelette",
        "frittata", "quiche", "egg white", "egg yolk", "whole egg",
    ],
    "FISH": [
        "fish", "salmon", "tuna", "cod", "haddock", "sardine", "mackerel",
        "anchovy", "tilapia", "rohu", "catla", "hilsa", "pomfret", "surmai",
        "bangda", "rawas", "sole", "halibut", "bass", "trout", "herring",
        "pollock", "flounder", "snapper", "grouper", "bhetki", "rui",
        "katla", "mrigal", "silver carp", "grass carp", "pangasius",
        "vannamei", "fish sauce", "worcestershire",
    ],
    "CRUSTACEAN": [
        "prawn", "shrimp", "crab", "lobster", "crayfish", "langoustine",
        "scampi", "barnacle", "krill", "crawfish", "vannamei",
    ],
    "PEANUT": [
        "peanut", "groundnut", "monkey nut", "satay", "groundnut oil",
        "peanut butter", "groundnut chutney", "mungfali",
    ],
    "SOYBEAN": [
        "soy", "soya", "tofu", "tempeh", "miso", "edamame", "soy sauce",
        "tamari", "natto", "soybean", "soy milk", "soy protein",
        "textured vegetable protein", "tvp",
    ],
    "TREENUT": [
        "almond", "cashew", "walnut", "pistachio", "hazelnut", "pecan",
        "brazil nut", "macadamia", "pine nut", "chestnut", "coconut",
        "badam", "kaju", "akhrot", "pista", "hazel", "praline", "marzipan",
        "nougat", "nut", "mixed nuts",
    ],
    "SESAME": [
        "sesame", "til", "gingelly", "tahini", "sesame oil", "sesame seed",
        "til oil", "nuvvula",
    ],
    "CELERY": [
        "celery", "celeriac", "celery seed", "celery salt",
    ],
    "MUSTARD": [
        "mustard", "mustard seed", "mustard oil", "mustard powder",
        "mustard paste", "rai", "sarson", "sarso", "dijon",
    ],
    "SULPHITE": [
        "dried fruit", "wine", "vinegar", "pickled", "preserved",
        "sulphite", "sulfite", "sulphur dioxide",
    ],
    "LUPIN": [
        "lupin", "lupine", "lupin flour", "lupin seed",
    ],
    "MOLLUSC": [
        "oyster", "clam", "mussel", "squid", "octopus", "snail", "abalone",
        "scallop", "cockle", "whelk", "cuttlefish",
    ],
}

# Foods that MAY CONTAIN an allergen due to common cross-contamination
# or shared processing — less certain than CONTAINS
MAY_CONTAIN_RULES = {
    "GLUTEN": [
        "oat", "lentil", "chickpea", "rice flour", "corn flour",
    ],
    "PEANUT": [
        "mixed nuts", "nut butter", "trail mix",
    ],
    "TREENUT": [
        "mixed nuts", "trail mix", "chocolate", "granola",
    ],
    "MILK": [
        "margarine", "non-dairy creamer",
    ],
    "SESAME": [
        "hummus", "falafel", "middle eastern",
    ],
}

def get_allergen_ids():
    r = requests.get(
        f"{SUPABASE_URL}/rest/v1/allergens?select=id,code",
        headers=HEADERS, timeout=10
    )
    if r.status_code != 200:
        print(f"  [X] Could not fetch allergens: {r.status_code}")
        return {}
    return {row["code"]: row["id"] for row in r.json()}

def get_all_foods():
    """Fetch all foods with pagination."""
    all_foods = []
    offset = 0
    limit = 500

    while True:
        r = requests.get(
            f"{SUPABASE_URL}/rest/v1/foods?select=id,name_en,food_group&is_active=eq.true&limit={limit}&offset={offset}",
            headers=HEADERS, timeout=30
        )
        if r.status_code != 200:
            print(f"  [X] Could not fetch foods: {r.status_code}")
            break

        batch = r.json()
        if not batch:
            break

        all_foods.extend(batch)
        offset += limit

        if len(batch) < limit:
            break

    return all_foods

def check_allergen(name, food_group, allergen_code, rules):
    """Check if a food name/group matches any allergen keywords."""
    name_lower = (name or "").lower()
    group_lower = (food_group or "").lower()
    combined = f"{name_lower} {group_lower}"

    keywords = rules.get(allergen_code, [])
    for keyword in keywords:
        if keyword in combined:
            return True
    return False

def tag_allergens():
    allergen_ids = get_allergen_ids()
    if not allergen_ids:
        return

    print(f"  Fetching all foods...")
    foods = get_all_foods()
    print(f"  Found {len(foods)} foods to tag")

    tags = []
    tagged_count = 0

    for food in foods:
        food_id   = food["id"]
        name      = food["name_en"]
        group     = food.get("food_group", "")

        for allergen_code, allergen_id in allergen_ids.items():
            contains     = check_allergen(name, group, allergen_code, CONTAINS_RULES)
            may_contain  = check_allergen(name, group, allergen_code, MAY_CONTAIN_RULES)

            # Only insert a tag if at least one flag is true
            if contains or may_contain:
                tags.append({
                    "food_id":     food_id,
                    "allergen_id": allergen_id,
                    "contains":    contains,
                    "may_contain": may_contain and not contains,
                    "verified":    False,
                    "source":      "auto_keyword_match_v1"
                })
                tagged_count += 1

    print(f"  Generated {len(tags)} allergen tags for {tagged_count} food-allergen pairs")
    print(f"  Inserting...")

    BATCH = 100
    inserted = 0

    for i in range(0, len(tags), BATCH):
        batch = tags[i:i+BATCH]
        r = requests.post(
            f"{SUPABASE_URL}/rest/v1/food_allergens",
            headers=HEADERS,
            json=batch,
            timeout=30
        )
        if r.status_code in (200, 201):
            inserted += len(batch)
            print(f"  Tags: {min(i+BATCH, len(tags))}/{len(tags)}...", end="\r")
        else:
            print(f"\n  [X] Batch failed: {r.status_code} — {r.text[:150]}")

    print(f"\n  [+] {inserted} allergen tags inserted")

    # Summary stats
    print("\n  Summary by allergen:")
    for code in CONTAINS_RULES:
        aid = allergen_ids.get(code)
        if aid:
            r = requests.get(
                f"{SUPABASE_URL}/rest/v1/food_allergens?allergen_id=eq.{aid}&contains=eq.true&select=id",
                headers={**HEADERS, "Prefer": "count=exact", "Range": "0-0"},
                timeout=10
            )
            count = r.headers.get("Content-Range", "0/0").split("/")[-1]
            print(f"    {code:<15} {count} foods contain it")


# ── Run ───────────────────────────────────────────────────────────────────────
print("\n" + "=" * 50)
print("  VITAE — Day 4: Allergen Tagging")
print("=" * 50 + "\n")

tag_allergens()

print("\n  Allergen tagging complete.")
print("  Note: auto-tagged via keyword matching.")
print("  Manual review recommended for safety-critical items.\n")
