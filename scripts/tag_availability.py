"""
VITAE — Day 4: Food Availability Tagging
=========================================
Tags every food with which countries it's commonly available in.

Strategy:
- USDA foods → available in Americas + Europe + Australia + major Asian cities
- IFCT foods → available in South Asia (always), Southeast Asia (common),
               rest of world (rare/metro only)
- Common staples (rice, lentils, wheat) → available everywhere
- Regional specialties → tagged to their home region only

Usage: python scripts/tag_availability.py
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

# ── Universal staples — available everywhere ──────────────────────────────────
# These foods are found in virtually every country in the world
UNIVERSAL_KEYWORDS = [
    "rice", "wheat", "maize", "corn", "salt", "sugar", "water",
    "onion", "garlic", "potato", "tomato", "lemon", "banana",
    "egg", "milk", "chicken", "beef", "pork", "fish",
    "carrot", "cabbage", "spinach", "orange", "apple",
    "oil", "butter", "flour", "bread", "tea", "coffee",
]

# ── South Asian specialty keywords ────────────────────────────────────────────
SOUTH_ASIAN_KEYWORDS = [
    "dal", "dhal", "lentil", "moong", "masoor", "chana", "urad",
    "toor", "arhar", "rajma", "roti", "chapati", "paratha", "idli",
    "dosa", "sambar", "rasam", "curry", "biryani", "pulao",
    "ghee", "paneer", "curd", "lassi", "buttermilk", "chaas",
    "turmeric", "cumin", "coriander", "mustard seed", "fenugreek",
    "asafoetida", "hing", "tamarind", "kokum", "amchur",
    "thotakura", "amaranth", "moringa", "drumstick", "jackfruit",
    "bitter gourd", "bottle gourd", "ridge gourd", "snake gourd",
    "colocasia", "yam", "elephant foot", "raw banana", "plantain",
    "coconut", "groundnut", "sesame", "jaggery", "mishri",
    "poha", "daliya", "suji", "maida", "besan", "gram flour",
    "ragi", "jowar", "bajra", "millet", "sorghum", "finger millet",
    "rohu", "catla", "hilsa", "pomfret", "surmai", "bangda",
    "prawn", "crab", "mussel",
    "mango", "guava", "papaya", "chikoo", "sapota", "jamun",
    "amla", "gooseberry", "kokum", "starfruit", "bael",
]

# ── East/Southeast Asian specialty keywords ───────────────────────────────────
EAST_ASIAN_KEYWORDS = [
    "tofu", "tempeh", "miso", "soy sauce", "tamari", "natto",
    "bok choy", "pak choi", "bamboo", "lotus", "water chestnut",
    "lychee", "longan", "durian", "rambutan", "mangosteen",
    "shiitake", "oyster mushroom", "enoki", "wood ear",
    "noodle", "ramen", "udon", "soba", "rice noodle",
    "wasabi", "ginger", "lemongrass", "galangal", "kaffir lime",
    "fish sauce", "oyster sauce", "hoisin",
]

# ── African specialty keywords ────────────────────────────────────────────────
AFRICAN_KEYWORDS = [
    "cassava", "yuca", "manioc", "ugali", "posho", "fufu",
    "plantain", "cocoyam", "taro", "sorghum", "millet",
    "groundnut", "palm oil", "shea", "moringa",
    "tilapia", "catfish", "nile perch",
    "fonio", "teff", "injera",
]

# ── Latin American specialty keywords ─────────────────────────────────────────
LATIN_AMERICAN_KEYWORDS = [
    "quinoa", "amaranth", "chia", "lucuma", "cacao", "cocoa",
    "avocado", "guava", "passion fruit", "acai", "cupuacu",
    "cassava", "yuca", "plantain", "chayote",
    "black bean", "pinto bean", "kidney bean",
]

def get_all_countries():
    r = requests.get(
        f"{SUPABASE_URL}/rest/v1/countries?select=id,iso2,continent&is_active=eq.true&limit=200",
        headers=HEADERS, timeout=15
    )
    return r.json() if r.status_code == 200 else []

def get_all_foods():
    """Only fetch foods that don't already have availability tags."""
    # Get IDs of foods already tagged
    r = requests.get(
        f"{SUPABASE_URL}/rest/v1/food_availability?select=food_id",
        headers={**HEADERS, "Prefer": "count=exact", "Range": "0-0"},
        timeout=15
    )
    print(f"  Existing availability tags: {r.headers.get('Content-Range','?').split('/')[-1]}")

    tagged_ids = set()
    offset = 0
    while True:
        r2 = requests.get(
            f"{SUPABASE_URL}/rest/v1/food_availability?select=food_id&limit=1000&offset={offset}",
            headers=HEADERS, timeout=30
        )
        if r2.status_code != 200 or not r2.json():
            break
        batch = r2.json()
        for row in batch:
            tagged_ids.add(row["food_id"])
        offset += 1000
        if len(batch) < 1000:
            break

    print(f"  Foods already tagged: {len(tagged_ids)}")

    # Now get only untagged foods
    all_foods = []
    offset = 0
    limit = 500
    while True:
        r3 = requests.get(
            f"{SUPABASE_URL}/rest/v1/foods?select=id,name_en,food_group,source_id&is_active=eq.true&limit={limit}&offset={offset}",
            headers=HEADERS, timeout=30
        )
        if r3.status_code != 200 or not r3.json():
            break
        batch = r3.json()
        # Only include foods not yet tagged
        new_foods = [f for f in batch if f["id"] not in tagged_ids]
        all_foods.extend(new_foods)
        offset += limit
        if len(batch) < limit:
            break

    print(f"  New foods to tag: {len(all_foods)}")
    return all_foods

def get_source_ids():
    r = requests.get(
        f"{SUPABASE_URL}/rest/v1/data_sources?select=id,code",
        headers=HEADERS, timeout=10
    )
    return {row["code"]: row["id"] for row in r.json()} if r.status_code == 200 else {}

def classify_food(name, food_group, source_code):
    """
    Returns a dict of country_iso2 -> (availability, metro, midsize, small, rural)
    """
    name_lower = (name or "").lower()
    group_lower = (food_group or "").lower()
    combined = f"{name_lower} {group_lower}"

    # Check if it's a universal staple
    is_universal = any(kw in combined for kw in UNIVERSAL_KEYWORDS)
    is_south_asian = any(kw in combined for kw in SOUTH_ASIAN_KEYWORDS)
    is_east_asian = any(kw in combined for kw in EAST_ASIAN_KEYWORDS)
    is_african = any(kw in combined for kw in AFRICAN_KEYWORDS)
    is_latin = any(kw in combined for kw in LATIN_AMERICAN_KEYWORDS)

    return {
        "is_universal":   is_universal,
        "is_south_asian": is_south_asian,
        "is_east_asian":  is_east_asian,
        "is_african":     is_african,
        "is_latin":       is_latin,
        "source_code":    source_code,
    }

def determine_availability(classification, country_iso2, continent):
    """
    Given food classification and country, return availability levels.
    Returns (availability, metro, midsize, small, rural) or None to skip.
    """
    is_universal   = classification["is_universal"]
    is_south_asian = classification["is_south_asian"]
    is_east_asian  = classification["is_east_asian"]
    is_african     = classification["is_african"]
    is_latin       = classification["is_latin"]
    source         = classification["source_code"]

    # Universal staples — available everywhere at all city tiers
    if is_universal:
        return ("COMMON", "COMMON", "COMMON", "COMMON", "COMMON")

    # IFCT foods (Indian source)
    if source == "IFCT":
        if country_iso2 in ("IN", "PK", "BD", "LK", "NP"):
            # South Asian countries — most IFCT foods available everywhere
            if is_south_asian:
                return ("COMMON", "COMMON", "COMMON", "COMMON", "COMMON")
            else:
                return ("COMMON", "COMMON", "COMMON", "RARE", "UNAVAILABLE")
        elif continent == "Asia":
            # Rest of Asia — South Asian foods available in metro areas
            return ("COMMON", "COMMON", "RARE", "UNAVAILABLE", "UNAVAILABLE")
        elif continent in ("Europe", "Americas", "Oceania"):
            # Western countries — only in Indian/South Asian grocery stores
            return ("RARE", "COMMON", "RARE", "UNAVAILABLE", "UNAVAILABLE")
        else:
            # Africa — very limited
            return ("RARE", "COMMON", "UNAVAILABLE", "UNAVAILABLE", "UNAVAILABLE")

    # USDA foods
    if source == "USDA":
        if continent in ("Americas",):
            return ("COMMON", "COMMON", "COMMON", "COMMON", "RARE")
        elif continent in ("Europe", "Oceania"):
            return ("COMMON", "COMMON", "COMMON", "RARE", "UNAVAILABLE")
        elif continent == "Asia":
            if is_east_asian:
                return ("COMMON", "COMMON", "RARE", "UNAVAILABLE", "UNAVAILABLE")
            else:
                return ("COMMON", "COMMON", "RARE", "UNAVAILABLE", "UNAVAILABLE")
        else:
            # Africa
            return ("RARE", "COMMON", "UNAVAILABLE", "UNAVAILABLE", "UNAVAILABLE")

    # Default
    return ("RARE", "COMMON", "RARE", "UNAVAILABLE", "UNAVAILABLE")

def tag_availability():
    countries  = get_all_countries()
    foods      = get_all_foods()
    source_ids = get_source_ids()

    # Reverse map: source_id -> code
    id_to_source = {v: k for k, v in source_ids.items()}

    print(f"  {len(foods)} foods × {len(countries)} countries")
    print(f"  Generating availability tags...")

    tags = []
    for food in foods:
        food_id     = food["id"]
        name        = food["name_en"]
        group       = food.get("food_group", "")
        source_code = id_to_source.get(food.get("source_id"), "USDA")

        classification = classify_food(name, group, source_code)

        for country in countries:
            country_id = country["id"]
            iso2       = country["iso2"]
            continent  = country["continent"]

            result = determine_availability(classification, iso2, continent)
            if not result:
                continue

            availability, metro, midsize, small, rural = result

            # Skip UNAVAILABLE at country level — no point storing it
            if availability == "UNAVAILABLE":
                continue

            tags.append({
                "food_id":           food_id,
                "country_id":        country_id,
                "availability":      availability,
                "city_tier_metro":   metro,
                "city_tier_midsize": midsize,
                "city_tier_small":   small,
                "city_tier_rural":   rural,
                "source":            "auto_v1",
            })

    print(f"  Generated {len(tags)} availability tags")
    print(f"  Inserting in batches...")

    BATCH = 200
    inserted = 0

    for i in range(0, len(tags), BATCH):
        batch = tags[i:i+BATCH]
        r = requests.post(
            f"{SUPABASE_URL}/rest/v1/food_availability",
            headers=HEADERS,
            json=batch,
            timeout=60
        )
        if r.status_code in (200, 201):
            inserted += len(batch)
            print(f"  {min(i+BATCH, len(tags))}/{len(tags)}...", end="\r")
        else:
            print(f"\n  [X] Batch failed: {r.status_code} — {r.text[:150]}")

    print(f"\n  [+] {inserted} availability tags inserted")


# ── Run ───────────────────────────────────────────────────────────────────────
print("\n" + "=" * 50)
print("  VITAE — Day 4: Food Availability Tagging")
print("=" * 50 + "\n")

tag_availability()

print("\n  Availability tagging complete.\n")
