"""
VITAE - Substitution Engine
=============================
Finds the best substitute when a recipe ingredient is blocked
(by allergen, dietary restriction, or preference).

Scoring: 40% nutritional similarity + 35% category match + 25% cost similarity

Usage:
    from engine.substitution import find_substitutes
    subs = find_substitutes(
        blocked_food_id=324,          # chicken breast
        recipe_id=6295,               # recipe context
        user_context=user,            # for availability + budget
        reason="dietary",             # why it's blocked
        count=5,                      # how many alternatives
    )
"""
import os
import math
import requests
from dataclasses import dataclass
from typing import Optional

from dotenv import load_dotenv

load_dotenv()
SUPABASE_URL = os.getenv("SUPABASE_URL")
SERVICE_KEY = os.getenv("SUPABASE_SERVICE_KEY")
HEADERS = {
    "apikey": SERVICE_KEY,
    "Authorization": f"Bearer {SERVICE_KEY}",
    "Content-Type": "application/json",
}


# ==================================================================
# DATACLASSES
# ==================================================================

@dataclass
class FoodProfile:
    """Nutritional and categorical profile of a food."""
    food_id: int
    name: str
    culinary_role_id: int
    meat_type: Optional[str]    # "beef", "pork", "chicken", etc. or None
    calories_per_100g: float
    protein_per_100g: float
    fat_per_100g: float
    carbs_per_100g: float
    fibre_per_100g: float
    is_available: bool          # in user's country
    price_per_kg: Optional[float]


@dataclass
class Substitute:
    """A scored substitute for a blocked ingredient."""
    food: FoodProfile
    nutrition_score: float      # 0-100, how similar nutritionally
    category_score: float       # 0-100, how similar in culinary role
    cost_score: float           # 0-100, how affordable
    composite_score: float      # weighted combination
    quantity_g: float           # adjusted quantity to match original nutrition
    notes: str                  # why this is a good sub


# ==================================================================
# FOOD CATEGORY INFERENCE
# ==================================================================
# Since culinary_role_id isn't reliably classified, we infer category
# from name patterns and meat_type field.

CATEGORY_PATTERNS = {
    "animal_protein": {
        "meat_types": ["beef", "pork", "chicken", "lamb", "mutton", "turkey", "duck", "goat"],
        "keywords": ["meat", "steak", "chop", "roast", "mince", "ground", "fillet",
                     "breast", "thigh", "drumstick", "wing", "liver", "kidney"],
    },
    "seafood": {
        "meat_types": ["fish", "seafood", "shellfish"],
        "keywords": ["fish", "prawn", "shrimp", "crab", "lobster", "squid", "tuna",
                     "salmon", "cod", "mackerel", "sardine", "clam", "mussel", "oyster"],
    },
    "dairy": {
        "meat_types": [],
        "keywords": ["milk", "cheese", "yogurt", "yoghurt", "butter", "cream", "curd",
                     "paneer", "ghee", "whey"],
    },
    "egg": {
        "meat_types": ["egg"],
        "keywords": ["egg"],
    },
    "legume": {
        "meat_types": [],
        "keywords": ["bean", "lentil", "chickpea", "dal", "dhal", "pea", "soybean",
                     "tofu", "tempeh", "edamame"],
    },
    "grain": {
        "meat_types": [],
        "keywords": ["rice", "wheat", "flour", "bread", "noodle", "pasta", "oat",
                     "barley", "millet", "quinoa", "couscous", "roti", "chapati"],
    },
    "vegetable": {
        "meat_types": [],
        "keywords": ["carrot", "potato", "onion", "tomato", "pepper", "cabbage",
                     "spinach", "broccoli", "cauliflower", "eggplant", "mushroom",
                     "cucumber", "zucchini", "pumpkin", "squash", "corn", "pea",
                     "lettuce", "celery", "turnip", "radish", "beet"],
    },
    "fruit": {
        "meat_types": [],
        "keywords": ["apple", "banana", "mango", "orange", "lemon", "lime",
                     "pineapple", "grape", "berry", "melon", "papaya", "guava",
                     "coconut", "date", "fig", "pear", "plum", "peach"],
    },
    "nut_seed": {
        "meat_types": [],
        "keywords": ["almond", "peanut", "cashew", "walnut", "pistachio", "sesame",
                     "sunflower", "flaxseed", "chia"],
    },
    "fat_oil": {
        "meat_types": [],
        "keywords": ["oil", "ghee", "lard", "shortening", "margarine"],
    },
    "sweetener": {
        "meat_types": [],
        "keywords": ["sugar", "honey", "jaggery", "molasses", "syrup", "stevia"],
    },
    "spice_herb": {
        "meat_types": [],
        "keywords": ["salt", "pepper", "cinnamon", "turmeric", "cumin", "coriander",
                     "ginger", "garlic", "chili", "paprika", "clove", "cardamom",
                     "basil", "oregano", "thyme", "parsley", "mint"],
    },
}


def infer_category(name: str, meat_type: Optional[str], culinary_role_id: int) -> str:
    """Infer food category from name, meat_type, and culinary_role_id."""
    name_lower = name.lower()

    # Check meat_type first (most reliable)
    if meat_type:
        mt = meat_type.lower()
        for cat, info in CATEGORY_PATTERNS.items():
            if mt in info["meat_types"]:
                return cat

    # Check name keywords
    for cat, info in CATEGORY_PATTERNS.items():
        for kw in info["keywords"]:
            if kw in name_lower:
                return cat

    # Fallback to culinary_role_id mapping
    role_map = {
        1: "grain", 2: "legume", 3: "vegetable", 4: "vegetable",
        5: "fruit", 6: "animal_protein", 7: "dairy", 8: "fat_oil",
        9: "nut_seed", 10: "spice_herb", 11: "grain", 12: "sweetener",
    }
    return role_map.get(culinary_role_id, "other")


# ==================================================================
# SUBSTITUTION RULES
# ==================================================================
# What categories can substitute for what

SUBSTITUTION_MAP = {
    # protein sources can swap within or across protein categories
    "animal_protein": ["animal_protein", "legume", "seafood"],
    "seafood":        ["seafood", "animal_protein", "legume"],
    "egg":            ["egg", "legume", "dairy"],
    "dairy":          ["dairy", "legume", "nut_seed"],
    "legume":         ["legume", "nut_seed", "animal_protein"],

    # starches swap with starches
    "grain":          ["grain"],

    # vegetables swap with vegetables
    "vegetable":      ["vegetable", "legume"],
    "fruit":          ["fruit", "vegetable"],

    # fats swap with fats
    "fat_oil":        ["fat_oil", "nut_seed"],
    "nut_seed":       ["nut_seed", "fat_oil", "legume"],

    # flavor agents
    "sweetener":      ["sweetener", "fruit"],
    "spice_herb":     ["spice_herb"],
}


# ==================================================================
# DATA FETCHERS
# ==================================================================

def _fetch_food_profile(food_id: int, country_id: int) -> Optional[FoodProfile]:
    """Fetch complete profile for a single food."""
    # Get food basic info
    r = requests.get(
        f"{SUPABASE_URL}/rest/v1/foods?id=eq.{food_id}&select=id,name_en,culinary_role_id,meat_type",
        headers=HEADERS, timeout=10,
    )
    if not isinstance(r.json(), list) or not r.json():
        return None
    food = r.json()[0]

    # Get nutrition
    rn = requests.get(
        f"{SUPABASE_URL}/rest/v1/food_nutrition?food_id=eq.{food_id}"
        f"&select=calories_kcal,protein_g,fat_g,carbohydrate_g,fibre_g",
        headers=HEADERS, timeout=10,
    )
    nut = rn.json()[0] if (isinstance(rn.json(), list) and rn.json()) else {}

    # Get availability
    ra = requests.get(
        f"{SUPABASE_URL}/rest/v1/food_availability?food_id=eq.{food_id}&country_id=eq.{country_id}"
        f"&select=is_available",
        headers=HEADERS, timeout=10,
    )
    avail = True  # default to available if no record
    if isinstance(ra.json(), list) and ra.json():
        avail = bool(ra.json()[0].get("is_available", True))

    # Get price
    rp = requests.get(
        f"{SUPABASE_URL}/rest/v1/food_prices_country?food_id=eq.{food_id}&country_id=eq.{country_id}"
        f"&select=price_per_kg_local",
        headers=HEADERS, timeout=10,
    )
    price = rp.json()[0].get("price_per_kg_local") if (isinstance(rp.json(), list) and rp.json()) else None

    return FoodProfile(
        food_id=food["id"],
        name=food["name_en"],
        culinary_role_id=food.get("culinary_role_id", 1),
        meat_type=food.get("meat_type"),
        calories_per_100g=float(nut.get("calories_kcal", 0) or 0),
        protein_per_100g=float(nut.get("protein_g", 0) or 0),
        fat_per_100g=float(nut.get("fat_g", 0) or 0),
        carbs_per_100g=float(nut.get("carbohydrate_g", 0) or 0),
        fibre_per_100g=float(nut.get("fibre_g", 0) or 0),
        is_available=avail,
        price_per_kg=float(price) if price else None,
    )


def _fetch_candidate_foods(
    category: str,
    country_id: int,
    blocked_food_id: int,
    user_dietary: list = None,
    limit: int = 100,
) -> list:
    """
    Fetch candidate substitute foods from the same or compatible categories.
    Returns list of FoodProfile objects.
    """
    allowed_cats = SUBSTITUTION_MAP.get(category, [category])

    # Build a keyword search from the allowed categories
    all_keywords = []
    for cat in allowed_cats:
        if cat in CATEGORY_PATTERNS:
            all_keywords.extend(CATEGORY_PATTERNS[cat]["keywords"][:5])

    # Search foods by keywords (use first 5 keywords to keep query manageable)
    candidates = []
    seen_ids = {blocked_food_id}  # exclude the blocked food

    for kw in all_keywords[:8]:
        r = requests.get(
            f"{SUPABASE_URL}/rest/v1/foods?name_en=ilike.*{kw}*&select=id,name_en,culinary_role_id,meat_type&limit=20",
            headers=HEADERS, timeout=10,
        )
        data = r.json() if isinstance(r.json(), list) else []
        for f in data:
            if f["id"] in seen_ids:
                continue
            seen_ids.add(f["id"])

            # Check if has nutrition data
            rn = requests.get(
                f"{SUPABASE_URL}/rest/v1/food_nutrition?food_id=eq.{f['id']}&select=calories_kcal,protein_g,fat_g,carbohydrate_g,fibre_g&limit=1",
                headers=HEADERS, timeout=10,
            )
            rn_data = rn.json()
            if not isinstance(rn_data, list) or not rn_data:
                continue

            nut = rn_data[0]

            # Apply dietary filters
            if user_dietary:
                skip = False
                mt = (f.get("meat_type") or "").lower()
                name_l = f["name_en"].lower()
                if "VEG" in user_dietary or "VEGAN" in user_dietary:
                    # Block by meat_type
                    if mt in ["beef", "pork", "chicken", "lamb", "mutton",
                              "turkey", "duck", "goat", "fish", "seafood", "shellfish"]:
                        skip = True
                    # Also block by name keywords (catches untagged meats)
                    meat_words = ["chicken", "beef", "pork", "lamb", "mutton", "goat", "calf", "sheep", "mithun", "yak", "buffalo", "bison", "deer", "boar", "quail", "pheasant", "emu", "ostrich", "camel", "horse", "frog", "snail", "crocodile", "kangaroo",
                                  "turkey", "duck", "veal", "venison", "hare", "rabbit",
                                  "fish", "prawn", "shrimp", "crab", "lobster", "squid",
                                  "tuna", "salmon", "cod", "mackerel", "sardine",
                                  "sausage", "ham", "bacon", "steak", "mince", "roast",
                                  "drumstick", "breast", "thigh", "wing", "liver",
                                  "kidney", "tripe", "oxtail", "frankfurter"]
                    if any(w in name_l for w in meat_words):
                        skip = True
                if "VEGAN" in user_dietary:
                    if mt in ["egg", "dairy"]:
                        skip = True
                    if any(d in name_l for d in ["milk", "cheese", "yogurt", "butter",
                                                  "cream", "egg", "honey", "whey",
                                                  "ghee", "curd", "paneer"]):
                        skip = True
                if "HALAL" in user_dietary:
                    if mt in ["pork"]:
                        skip = True
                    if any(w in name_l for w in ["pork", "ham", "bacon", "lard",
                                                  "chorizo", "prosciutto", "salami"]):
                        skip = True
                if skip:
                    continue

            candidates.append(FoodProfile(
                food_id=f["id"],
                name=f["name_en"],
                culinary_role_id=f.get("culinary_role_id", 1),
                meat_type=f.get("meat_type"),
                calories_per_100g=float(nut.get("calories_kcal", 0) or 0),
                protein_per_100g=float(nut.get("protein_g", 0) or 0),
                fat_per_100g=float(nut.get("fat_g", 0) or 0),
                carbs_per_100g=float(nut.get("carbohydrate_g", 0) or 0),
                fibre_per_100g=float(nut.get("fibre_g", 0) or 0),
                is_available=True,  # assumed; full check is expensive
                price_per_kg=None,  # cost check deferred to scoring
            ))

            if len(candidates) >= limit:
                break
        if len(candidates) >= limit:
            break

    return candidates


# ==================================================================
# SCORING
# ==================================================================

def _score_nutrition_similarity(original: FoodProfile, candidate: FoodProfile) -> float:
    """
    Score 0-100 based on how nutritionally similar the candidate is.
    Compares calories, protein, fat, carbs per 100g.
    """
    if original.calories_per_100g <= 0:
        return 50  # can't compare, neutral score

    # Calculate % difference for each macro
    def pct_diff(a, b):
        if a == 0 and b == 0:
            return 0
        denom = max(a, b, 1)
        return abs(a - b) / denom

    cal_diff = pct_diff(original.calories_per_100g, candidate.calories_per_100g)
    pro_diff = pct_diff(original.protein_per_100g, candidate.protein_per_100g)
    fat_diff = pct_diff(original.fat_per_100g, candidate.fat_per_100g)
    carb_diff = pct_diff(original.carbs_per_100g, candidate.carbs_per_100g)

    # Weight protein most heavily (most important for substitution)
    avg_diff = pro_diff * 0.4 + cal_diff * 0.3 + fat_diff * 0.15 + carb_diff * 0.15

    # Convert to 0-100 score (0% diff = 100, 100%+ diff = 0)
    score = max(0, 100 - avg_diff * 100)
    return round(score, 1)


def _score_category_match(
    original: FoodProfile,
    candidate: FoodProfile,
    original_category: str,
) -> float:
    """
    Score 0-100 based on how well the candidate matches the original's
    culinary role in a recipe.
    """
    cand_category = infer_category(candidate.name, candidate.meat_type, candidate.culinary_role_id)

    # Same category = perfect match
    if cand_category == original_category:
        return 100.0

    # Check if candidate is in the allowed substitution list
    allowed = SUBSTITUTION_MAP.get(original_category, [])
    if cand_category in allowed:
        # Position in the list indicates preference (first = best sub)
        idx = allowed.index(cand_category)
        return max(30, 80 - idx * 20)

    # Not in substitution map at all
    return 10.0


def _score_cost(original: FoodProfile, candidate: FoodProfile) -> float:
    """Score 0-100. Cheaper = better. No price data = neutral 50."""
    if original.price_per_kg is None or candidate.price_per_kg is None:
        return 50.0
    if original.price_per_kg <= 0:
        return 50.0

    ratio = candidate.price_per_kg / original.price_per_kg
    if ratio <= 0.5:
        return 100.0  # much cheaper
    elif ratio <= 0.8:
        return 85.0
    elif ratio <= 1.0:
        return 70.0   # same or slightly cheaper
    elif ratio <= 1.3:
        return 50.0   # slightly more expensive
    elif ratio <= 2.0:
        return 30.0
    else:
        return 10.0   # much more expensive


def _calculate_adjusted_quantity(
    original: FoodProfile,
    candidate: FoodProfile,
    original_qty_g: float,
) -> float:
    """
    Calculate how much of the substitute to use to match original's
    primary nutritional contribution (usually protein or calories).
    """
    if candidate.calories_per_100g <= 0 or original.calories_per_100g <= 0:
        return original_qty_g  # can't calculate, use same amount

    # Match by calories (most universally applicable)
    original_cals = original.calories_per_100g * (original_qty_g / 100)
    adjusted_g = (original_cals / candidate.calories_per_100g) * 100

    # Clamp to reasonable range (50% to 200% of original quantity)
    min_g = original_qty_g * 0.5
    max_g = original_qty_g * 2.0
    adjusted_g = max(min_g, min(adjusted_g, max_g))

    return round(adjusted_g, 0)


def _generate_note(
    original: FoodProfile,
    candidate: FoodProfile,
    original_category: str,
    candidate_category: str,
    reason: str,
) -> str:
    """Generate a helpful note about why this substitute works."""
    parts = []

    if candidate_category == original_category:
        parts.append(f"Same type ({original_category})")
    else:
        parts.append(f"Substitutes {original_category} with {candidate_category}")

    # Protein comparison
    if original.protein_per_100g > 0:
        prot_ratio = candidate.protein_per_100g / original.protein_per_100g
        if prot_ratio >= 0.8:
            parts.append("similar protein content")
        elif prot_ratio >= 0.5:
            parts.append("moderate protein match")
        else:
            parts.append("lower protein - consider adding another protein source")

    # Calorie comparison
    if original.calories_per_100g > 0:
        cal_ratio = candidate.calories_per_100g / original.calories_per_100g
        if cal_ratio > 1.5:
            parts.append("higher calorie - use less")
        elif cal_ratio < 0.5:
            parts.append("lower calorie - use more")

    return ". ".join(parts)


# ==================================================================
# MAIN ENTRY POINT
# ==================================================================

def find_substitutes(
    blocked_food_id: int,
    original_quantity_g: float,
    country_id: int,
    user_dietary: list = None,
    reason: str = "dietary",
    count: int = 5,
    debug: bool = False,
) -> list:
    """
    Find the best substitutes for a blocked food ingredient.

    Args:
        blocked_food_id: The food_id that needs replacing
        original_quantity_g: How much of the original was needed (in grams)
        country_id: User's country (for availability + pricing)
        user_dietary: List of dietary restriction codes ['VEG', 'VEGAN', 'HALAL', etc.]
        reason: Why it's blocked ('allergen', 'dietary', 'preference', 'availability')
        count: How many substitutes to return
        debug: Print scoring details

    Returns:
        List of Substitute objects, sorted by composite_score descending
    """
    # Step 1: Get the blocked food's profile
    original = _fetch_food_profile(blocked_food_id, country_id)
    if not original:
        if debug:
            print(f"  [!] Could not find food_id {blocked_food_id}")
        return []

    original_category = infer_category(original.name, original.meat_type, original.culinary_role_id)

    if debug:
        print(f"  Original: {original.name} (category={original_category})")
        print(f"    Cal={original.calories_per_100g}/100g  Protein={original.protein_per_100g}/100g")
        print(f"    Quantity needed: {original_quantity_g}g")

    # Step 2: Fetch candidate substitutes
    candidates = _fetch_candidate_foods(
        category=original_category,
        country_id=country_id,
        blocked_food_id=blocked_food_id,
        user_dietary=user_dietary,
        limit=60,
    )

    if debug:
        print(f"  Found {len(candidates)} candidates")

    if not candidates:
        return []

    # Step 3: Score each candidate
    scored = []
    for cand in candidates:
        cand_category = infer_category(cand.name, cand.meat_type, cand.culinary_role_id)

        nutrition = _score_nutrition_similarity(original, cand)
        category = _score_category_match(original, cand, original_category)
        cost = _score_cost(original, cand)

        # Composite: 40% nutrition + 35% category + 25% cost
        composite = round(nutrition * 0.40 + category * 0.35 + cost * 0.25, 2)

        # Calculate adjusted quantity
        adj_qty = _calculate_adjusted_quantity(original, cand, original_quantity_g)

        # Generate note
        note = _generate_note(original, cand, original_category, cand_category, reason)

        scored.append(Substitute(
            food=cand,
            nutrition_score=nutrition,
            category_score=category,
            cost_score=cost,
            composite_score=composite,
            quantity_g=adj_qty,
            notes=note,
        ))

    # Step 4: Sort by composite, return top N
    scored.sort(key=lambda s: -s.composite_score)

    if debug:
        print(f"\n  Top {min(count, len(scored))} substitutes:")
        for i, s in enumerate(scored[:count], 1):
            print(f"    {i}. {s.food.name[:45]:<47} "
                  f"nutrition={s.nutrition_score:>5.1f} "
                  f"category={s.category_score:>5.1f} "
                  f"cost={s.cost_score:>5.1f} "
                  f"composite={s.composite_score:>6.2f} "
                  f"qty={s.quantity_g:.0f}g")
            print(f"       {s.notes}")

    return scored[:count]


def find_recipe_substitutes(
    recipe_id: int,
    blocked_food_ids: list,
    country_id: int,
    user_dietary: list = None,
    count_per_ingredient: int = 3,
    debug: bool = False,
) -> dict:
    """
    Find substitutes for multiple blocked ingredients in a recipe.

    Args:
        recipe_id: Recipe containing the blocked ingredients
        blocked_food_ids: List of food_ids that need replacing
        country_id: User's country
        user_dietary: Dietary restrictions
        count_per_ingredient: How many alternatives per blocked ingredient

    Returns:
        Dict of {food_id: [Substitute, ...]} for each blocked ingredient
    """
    # Fetch recipe ingredients to get quantities
    r = requests.get(
        f"{SUPABASE_URL}/rest/v1/recipe_ingredients?"
        f"recipe_id=eq.{recipe_id}&select=food_id,quantity_g",
        headers=HEADERS, timeout=10,
    )
    ingredients = {row["food_id"]: row["quantity_g"] for row in r.json()} if (isinstance(r.json(), list) and r.json()) else {}

    results = {}
    for food_id in blocked_food_ids:
        qty = ingredients.get(food_id, 100)  # default 100g if not found
        if debug:
            print(f"\n{'='*60}")
            print(f"  Finding substitutes for food_id={food_id} ({qty}g)")
            print(f"{'='*60}")

        subs = find_substitutes(
            blocked_food_id=food_id,
            original_quantity_g=qty,
            country_id=country_id,
            user_dietary=user_dietary,
            count=count_per_ingredient,
            debug=debug,
        )
        results[food_id] = subs

    return results
