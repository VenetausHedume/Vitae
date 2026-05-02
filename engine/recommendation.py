"""
VITAE — Recommendation Engine
==============================
Core meal recommendation logic. Pure Python, no AI APIs.

Architecture:
  1. fetch_recipe_data() — load all recipes + ingredients into memory ONCE
  2. fetch_user_context() — load user profile + restrictions ONCE
  3. Hard filter chain (any fail = recipe excluded):
     a. filter_by_allergens
     b. filter_by_dietary
     c. filter_by_meat_prefs
     d. filter_by_availability
     e. filter_by_equipment
     f. filter_by_medical
     g. filter_by_budget
  4. Score remaining recipes:
     a. score_nutrition_quality (60%)
     b. score_cost_efficiency (40%)
  5. recommend_meals() — orchestrates everything, returns top N

Each filter is independently testable.
The "fetch wide, filter narrow" pattern minimizes Supabase queries.
"""

import os
import time
from dataclasses import dataclass, field
from typing import Optional
from enum import Enum

import requests
from dotenv import load_dotenv
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from engine.cuisine_mapping import (
    get_user_cuisine_preference,
    score_cultural_fit,
    get_cuisine_group,
)

load_dotenv()

# ─────────────────────────────────────────────
# Supabase connection
# ─────────────────────────────────────────────

SUPABASE_URL = os.getenv("SUPABASE_URL")
SERVICE_KEY = os.getenv("SUPABASE_SERVICE_KEY")

_session = requests.Session()
_retries = Retry(total=5, backoff_factor=2, status_forcelist=[502, 503, 504])
_session.mount("https://", HTTPAdapter(max_retries=_retries))


def _api_get(path: str) -> Optional[list]:
    """GET from Supabase REST API with retry."""
    if not SUPABASE_URL:
        return None
    headers = {"apikey": SERVICE_KEY, "Authorization": f"Bearer {SERVICE_KEY}"}
    for attempt in range(3):
        try:
            r = _session.get(f"{SUPABASE_URL}/rest/v1/{path}", headers=headers, timeout=30)
            if r.status_code == 200:
                return r.json()
        except Exception:
            time.sleep(2 * (attempt + 1))
    return None


# ─────────────────────────────────────────────
# Enums and data classes
# ─────────────────────────────────────────────

class MealType(str, Enum):
    BREAKFAST = "breakfast"
    LUNCH = "lunch"
    DINNER = "dinner"
    SNACK = "snack"


class CityTier(str, Enum):
    METRO = "metro"
    MIDSIZE = "midsize"
    SMALL = "small"
    RURAL = "rural"


class AllergenSeverity(str, Enum):
    ALLERGY = "allergy"          # blocks contains AND may_contain
    INTOLERANCE = "intolerance"  # blocks only contains


@dataclass
class UserAllergen:
    allergen_id: int
    allergen_code: str
    severity: AllergenSeverity


@dataclass
class UserMedicalCondition:
    condition_id: int
    condition_code: str
    severity: str  # mild / moderate / severe


@dataclass
class UserContext:
    """Everything we need to know about a user to recommend meals."""
    user_id: Optional[str]
    country_id: int
    country_iso2: str
    city_tier: CityTier
    daily_calorie_target: int
    daily_budget_local: Optional[float]   # None = no budget limit
    daily_budget_usd: Optional[float]
    currency_code: str
    ppp_factor: float

    # Dietary
    dietary_restrictions: list  # list of restriction codes ['VEG', 'HALAL', etc.]
    eats_beef: bool
    eats_pork: bool
    eats_chicken: bool
    eats_mutton: bool
    eats_seafood: bool
    eats_eggs: bool

    # Allergens
    allergens: list  # list of UserAllergen

    # Medical
    medical_conditions: list  # list of UserMedicalCondition

    # Equipment (list of equipment codes user has)
    equipment: list  # ['GAS_STOVE', 'MICROWAVE', etc.]

    # Cooking preferences
    max_prep_time_mins: Optional[int] = None
    cooking_difficulty: Optional[str] = None  # easy / medium / hard / any

    # Cultural preferences (for cultural fit scoring)
    cultural_background: Optional[list] = None  # for diaspora users, e.g. ['indian']
    preferred_cuisines_override: Optional[list] = None  # explicit override, or ['ALL']
    recent_cuisines: list = field(default_factory=list)  # for variety bonus in meal plans
    continent: str = ""  # fallback for unknown countries (e.g. 'Asia', 'Africa')


@dataclass
class Recipe:
    """Lightweight recipe representation for filtering."""
    id: int
    name: str
    cuisine_type: str
    meal_types: list  # ['breakfast', 'lunch', 'dinner', 'snack']
    difficulty: str
    prep_time_mins: int
    cook_time_mins: int
    servings: int
    calories_per_serving: float
    protein_per_serving: float
    carbs_per_serving: float
    fat_per_serving: float
    fibre_per_serving: float
    is_vegetarian: bool
    is_vegan: bool
    estimated_cost_usd: Optional[float]
    instructions: str
    source_id: int

    # Joined data (filled by fetch)
    ingredients: list = field(default_factory=list)  # list of (food_id, quantity_g)
    required_equipment: list = field(default_factory=list)  # list of equipment codes


@dataclass
class ScoredRecipe:
    recipe: Recipe
    nutrition_score: float       # 0-100
    cost_score: float            # 0-100
    composite_score: float       # weighted: 50% nutrition + 25% cultural + 20% cost + 5% variety
    estimated_cost_local: float  # in user's currency
    rejection_reason: Optional[str] = None  # for debugging
    cultural_score: float = 0.0  # 0-100, cultural fit with user preferences
    variety_score: float = 100.0  # 0-100, rewards cuisines user hasn't had recently
    cuisine_group: str = ""  # broad cuisine group (e.g. 'indian', 'chinese', 'western')


# ─────────────────────────────────────────────
# Data fetchers — minimize Supabase calls
# ─────────────────────────────────────────────

def fetch_all_recipes(meal_type: Optional[str] = None) -> list:
    """Fetch all recipes from Supabase, optionally filtered by meal type."""
    recipes = []
    offset = 0
    while True:
        path = (
            f"recipes?select=id,name,cuisine_type,meal_type,difficulty,"
            f"prep_time_mins,cook_time_mins,servings,calories_per_serving,"
            f"protein_per_serving,carbs_per_serving,fat_per_serving,"
            f"fibre_per_serving,is_vegetarian,is_vegan,estimated_cost_usd,"
            f"instructions,source_id&limit=1000&offset={offset}&is_active=eq.true"
        )
        batch = _api_get(path)
        if not batch:
            break
        for r in batch:
            # meal_type comes as a Postgres array string like "{breakfast,lunch}"
            meal_types = r.get("meal_type") or []
            if isinstance(meal_types, str):
                meal_types = meal_types.strip("{}").split(",")
            meal_types = [m.strip() for m in meal_types if m.strip()]

            # Skip if filtering by meal type and recipe doesn't match
            if meal_type and meal_type not in meal_types:
                continue

            recipes.append(Recipe(
                id=r["id"],
                name=r["name"],
                cuisine_type=r.get("cuisine_type", ""),
                meal_types=meal_types,
                difficulty=r.get("difficulty", "medium"),
                prep_time_mins=r.get("prep_time_mins") or 0,
                cook_time_mins=r.get("cook_time_mins") or 0,
                servings=r.get("servings") or 1,
                calories_per_serving=r.get("calories_per_serving") or 0,
                protein_per_serving=r.get("protein_per_serving") or 0,
                carbs_per_serving=r.get("carbs_per_serving") or 0,
                fat_per_serving=r.get("fat_per_serving") or 0,
                fibre_per_serving=r.get("fibre_per_serving") or 0,
                is_vegetarian=r.get("is_vegetarian", False),
                is_vegan=r.get("is_vegan", False),
                estimated_cost_usd=r.get("estimated_cost_usd"),
                instructions=r.get("instructions", ""),
                source_id=r.get("source_id", 0),
            ))

        if len(batch) < 1000:
            break
        offset += 1000
        time.sleep(0.3)

    return recipes


def fetch_ingredients_for_recipes(recipe_ids: list) -> dict:
    """
    Fetch ingredients for a batch of recipes.
    Returns: {recipe_id: [(food_id, quantity_g), ...]}
    """
    if not recipe_ids:
        return {}

    result = {rid: [] for rid in recipe_ids}

    # Batch in chunks of 100 recipe_ids per query
    chunk_size = 100
    for i in range(0, len(recipe_ids), chunk_size):
        chunk = recipe_ids[i:i + chunk_size]
        ids_str = ",".join(str(r) for r in chunk)
        path = (
            f"recipe_ingredients?recipe_id=in.({ids_str})"
            f"&select=recipe_id,food_id,quantity_g&limit=10000"
        )
        batch = _api_get(path)
        if batch:
            for row in batch:
                rid = row["recipe_id"]
                if rid in result:
                    result[rid].append((row["food_id"], row["quantity_g"]))
        time.sleep(0.2)

    return result


def fetch_food_allergens() -> dict:
    """
    Fetch allergen tags for all foods.
    Returns: {food_id: {allergen_code: (contains, may_contain)}}
    """
    result = {}
    offset = 0
    while True:
        path = (
            f"food_allergens?select=food_id,contains,may_contain,"
            f"allergens(code)&limit=1000&offset={offset}"
        )
        batch = _api_get(path)
        if not batch:
            break
        for row in batch:
            fid = row["food_id"]
            code = row.get("allergens", {}).get("code") if row.get("allergens") else None
            if not code:
                continue
            if fid not in result:
                result[fid] = {}
            result[fid][code] = (
                row.get("contains", False),
                row.get("may_contain", False),
            )
        if len(batch) < 1000:
            break
        offset += 1000
        time.sleep(0.2)
    return result


def fetch_food_meta() -> dict:
    """
    Fetch meta info about foods needed for filtering.
    Returns: {food_id: {name, culinary_role_id, food_group}}
    """
    result = {}
    offset = 0
    while True:
        path = (
            f"foods?select=id,name_en,culinary_role_id,food_group"
            f"&limit=1000&offset={offset}"
        )
        batch = _api_get(path)
        if not batch:
            break
        for f in batch:
            result[f["id"]] = {
                "name": f.get("name_en", ""),
                "culinary_role_id": f.get("culinary_role_id"),
                "food_group": f.get("food_group", ""),
            }
        if len(batch) < 1000:
            break
        offset += 1000
        time.sleep(0.2)
    return result


def fetch_food_availability(country_id: int) -> dict:
    """
    Fetch availability data for a specific country.
    Returns: {food_id: {availability, city_tier_metro, city_tier_midsize, ...}}
    """
    result = {}
    offset = 0
    while True:
        path = (
            f"food_availability?country_id=eq.{country_id}"
            f"&select=food_id,availability,city_tier_metro,city_tier_midsize,"
            f"city_tier_small,city_tier_rural&limit=1000&offset={offset}"
        )
        batch = _api_get(path)
        if not batch:
            break
        for row in batch:
            result[row["food_id"]] = row
        if len(batch) < 1000:
            break
        offset += 1000
        time.sleep(0.2)
    return result


def fetch_food_prices(country_id: int) -> dict:
    """
    Fetch food prices for a specific country.
    Returns: {food_id: price_per_100g_local}
    """
    result = {}
    offset = 0
    while True:
        path = (
            f"food_prices_country?country_id=eq.{country_id}"
            f"&select=food_id,display_price_local&limit=1000&offset={offset}"
        )
        batch = _api_get(path)
        if not batch:
            break
        for row in batch:
            result[row["food_id"]] = row.get("display_price_local")
        if len(batch) < 1000:
            break
        offset += 1000
        time.sleep(0.2)
    return result


def fetch_recipe_equipment() -> dict:
    """
    Fetch equipment requirements for all recipes.
    Returns: {recipe_id: [equipment_code, ...]}
    """
    result = {}
    offset = 0
    while True:
        path = (
            f"recipe_equipment?select=recipe_id,is_required,"
            f"cooking_equipment(code)&limit=1000&offset={offset}"
        )
        batch = _api_get(path)
        if not batch:
            break
        for row in batch:
            if not row.get("is_required", True):
                continue
            rid = row["recipe_id"]
            code = row.get("cooking_equipment", {}).get("code") if row.get("cooking_equipment") else None
            if not code:
                continue
            if rid not in result:
                result[rid] = []
            result[rid].append(code)
        if len(batch) < 1000:
            break
        offset += 1000
        time.sleep(0.2)
    return result


# ─────────────────────────────────────────────
# Hard filter functions
# ─────────────────────────────────────────────

def filter_by_allergens(
    recipes: list,
    user: UserContext,
    food_allergens: dict,
) -> tuple:
    """
    Remove recipes containing any user allergen.
    Returns: (passed_recipes, rejection_log)
    """
    if not user.allergens:
        return recipes, {}

    user_allergen_codes = {a.allergen_code: a.severity for a in user.allergens}
    passed = []
    rejected = {}

    for recipe in recipes:
        rejection_reason = None
        for food_id, _qty in recipe.ingredients:
            food_tags = food_allergens.get(food_id, {})
            for code, (contains, may_contain) in food_tags.items():
                if code not in user_allergen_codes:
                    continue

                severity = user_allergen_codes[code]
                if contains:
                    rejection_reason = f"Contains {code}"
                    break
                # may_contain only blocks for full allergies, not intolerances
                if may_contain and severity == AllergenSeverity.ALLERGY:
                    rejection_reason = f"May contain {code}"
                    break

            if rejection_reason:
                break

        if rejection_reason:
            rejected[recipe.id] = rejection_reason
        else:
            passed.append(recipe)

    return passed, rejected


def filter_by_dietary(
    recipes: list,
    user: UserContext,
) -> tuple:
    """
    Apply VEG/VEGAN/HALAL/KOSHER/JAIN/DIABETIC restrictions.
    """
    restrictions = set(user.dietary_restrictions)
    if not restrictions:
        return recipes, {}

    passed = []
    rejected = {}

    for recipe in recipes:
        reason = None
        if "VEGAN" in restrictions and not recipe.is_vegan:
            reason = "Not vegan"
        elif "VEG" in restrictions and not recipe.is_vegetarian:
            reason = "Not vegetarian"
        elif "JAIN" in restrictions and not recipe.is_vegetarian:
            reason = "Not Jain (requires vegetarian)"
        # HALAL and KOSHER need ingredient-level checks (no pork, no alcohol, etc.)
        # That's handled by meat preferences below

        if reason:
            rejected[recipe.id] = reason
        else:
            passed.append(recipe)

    return passed, rejected


def filter_by_meat_prefs(
    recipes: list,
    user: UserContext,
    food_meta: dict,
) -> tuple:
    """
    Filter recipes based on user's specific meat preferences.
    Checks every ingredient against meat keywords.
    """
    # Vegetarian users skip this entirely (already filtered)
    if user.eats_beef and user.eats_pork and user.eats_chicken \
       and user.eats_mutton and user.eats_seafood and user.eats_eggs:
        return recipes, {}  # eats everything, no filter needed

    # Build keyword sets for what user does NOT eat
    blocked_keywords = []
    if not user.eats_beef:
        blocked_keywords += ["beef", "veal", "ox", "cow"]
    if not user.eats_pork:
        blocked_keywords += ["pork", "bacon", "ham", "salami", "prosciutto"]
    if not user.eats_chicken:
        blocked_keywords += ["chicken", "poultry", "fowl"]
    if not user.eats_mutton:
        blocked_keywords += ["lamb", "mutton", "goat"]
    if not user.eats_seafood:
        blocked_keywords += ["fish", "salmon", "tuna", "shrimp", "prawn",
                             "crab", "lobster", "mussel", "oyster", "squid",
                             "octopus", "anchovy", "sardine", "mackerel"]
    if not user.eats_eggs:
        blocked_keywords += ["egg"]

    if not blocked_keywords:
        return recipes, {}

    passed = []
    rejected = {}

    for recipe in recipes:
        reason = None
        for food_id, _qty in recipe.ingredients:
            food = food_meta.get(food_id, {})
            food_name = food.get("name", "").lower()
            for kw in blocked_keywords:
                if kw in food_name:
                    reason = f"Contains {kw} (user doesn't eat)"
                    break
            if reason:
                break

        if reason:
            rejected[recipe.id] = reason
        else:
            passed.append(recipe)

    return passed, rejected


def filter_by_availability(
    recipes: list,
    user: UserContext,
    food_availability: dict,
) -> tuple:
    """
    Remove recipes whose ingredients are not available in user's country/city tier.
    """
    if not food_availability:
        # No data for this country — pass everything through (don't block)
        return recipes, {}

    tier_field = f"city_tier_{user.city_tier.value}"
    passed = []
    rejected = {}

    for recipe in recipes:
        reason = None
        for food_id, _qty in recipe.ingredients:
            avail = food_availability.get(food_id)
            if avail is None:
                # No data = assume available (don't block)
                continue
            if avail.get("availability") == "UNAVAILABLE":
                reason = f"Ingredient unavailable in country"
                break
            # Check city tier
            if not avail.get(tier_field, True):
                reason = f"Ingredient not in {user.city_tier.value} stores"
                break

        if reason:
            rejected[recipe.id] = reason
        else:
            passed.append(recipe)

    return passed, rejected


def filter_by_equipment(
    recipes: list,
    user: UserContext,
    recipe_equipment: dict,
) -> tuple:
    """
    Remove recipes that need equipment the user doesn't have.
    """
    if not user.equipment:
        return recipes, {}

    user_equip = set(user.equipment)
    passed = []
    rejected = {}

    for recipe in recipes:
        required = recipe_equipment.get(recipe.id, [])
        if not required:
            # No equipment requirements known — pass through
            passed.append(recipe)
            continue

        missing = [eq for eq in required if eq not in user_equip]
        if missing:
            rejected[recipe.id] = f"Missing equipment: {', '.join(missing)}"
        else:
            passed.append(recipe)

    return passed, rejected


def filter_by_medical(
    recipes: list,
    user: UserContext,
) -> tuple:
    """
    Filter recipes based on medical conditions.
    Currently a basic implementation — expanded in v2.

    Examples:
      - Hypertension: avoid high-sodium recipes (we don't have sodium per recipe yet)
      - Diabetes: prefer low-GI / low-sugar (placeholder)
      - Kidney disease: avoid high-protein recipes
    """
    if not user.medical_conditions:
        return recipes, {}

    passed = []
    rejected = {}

    has_diabetes = any(c.condition_code == "DIABETES" for c in user.medical_conditions)
    has_kidney = any(c.condition_code == "CKD" for c in user.medical_conditions)

    for recipe in recipes:
        reason = None

        # Diabetes: skip recipes very high in carbs (>60% of calories)
        if has_diabetes and recipe.calories_per_serving > 0:
            carb_kcal = recipe.carbs_per_serving * 4
            if carb_kcal > recipe.calories_per_serving * 0.65:
                reason = "Too high in carbs (diabetes)"

        # CKD: avoid very high protein (>40g per serving)
        if has_kidney and recipe.protein_per_serving > 40:
            reason = "Too high in protein (kidney condition)"

        if reason:
            rejected[recipe.id] = reason
        else:
            passed.append(recipe)

    return passed, rejected


def calculate_recipe_cost_local(
    recipe: Recipe,
    food_prices: dict,
) -> Optional[float]:
    """
    Calculate recipe cost per serving in user's local currency.
    Returns None if we can't calculate (missing prices).
    """
    if not recipe.ingredients:
        return None

    total_cost = 0
    priced_count = 0
    for food_id, qty_g in recipe.ingredients:
        price_per_100g = food_prices.get(food_id)
        if price_per_100g is not None:
            total_cost += (qty_g / 100) * price_per_100g
            priced_count += 1

    if priced_count == 0:
        return None

    # Cost per serving
    return round(total_cost / max(recipe.servings, 1), 2)


def filter_by_budget(
    recipes: list,
    user: UserContext,
    food_prices: dict,
) -> tuple:
    """
    Remove recipes that exceed user's per-meal budget.
    Per-meal budget = daily_budget / 3 (assuming 3 main meals).
    """
    if not user.daily_budget_local:
        return recipes, {}

    per_meal_budget = user.daily_budget_local / 3
    passed = []
    rejected = {}

    for recipe in recipes:
        cost = calculate_recipe_cost_local(recipe, food_prices)
        if cost is None:
            # Can't calculate — give benefit of the doubt
            passed.append(recipe)
            continue
        if cost > per_meal_budget:
            rejected[recipe.id] = f"Over budget ({cost:.0f} > {per_meal_budget:.0f})"
        else:
            passed.append(recipe)

    return passed, rejected


# ─────────────────────────────────────────────
# Scoring functions
# ─────────────────────────────────────────────

def score_nutrition_quality(recipe: Recipe, user: UserContext) -> float:
    """
    Score 0-100 based on nutritional quality.

    Factors:
      - Protein density (g per 100 kcal): higher = better
      - Fibre content: higher = better
      - Caloric density appropriate to user goal
    """
    if recipe.calories_per_serving <= 0:
        return 0

    score = 50  # base

    # Meal completeness: multi-ingredient recipes are proper meals, single items are snacks
    ing_count = len(recipe.ingredients) if recipe.ingredients else 0
    if ing_count >= 5:
        score += 15  # proper composed meal
    elif ing_count >= 3:
        score += 8   # partial meal
    elif ing_count <= 1:
        score -= 15  # single-food item, not a meal

    # Meal completeness: multi-ingredient recipes are proper meals, single items are snacks
    ing_count = len(recipe.ingredients) if recipe.ingredients else 0
    if ing_count >= 5:
        score += 15  # proper composed meal
    elif ing_count >= 3:
        score += 8   # partial meal
    elif ing_count <= 1:
        score -= 15  # single-food item, not a meal

    # Protein density: target 5g+ per 100 kcal
    protein_density = (recipe.protein_per_serving / recipe.calories_per_serving) * 100
    if protein_density >= 8:
        score += 25
    elif protein_density >= 5:
        score += 15
    elif protein_density >= 3:
        score += 5

    # Fibre: target 3g+ per serving
    if recipe.fibre_per_serving >= 5:
        score += 15
    elif recipe.fibre_per_serving >= 3:
        score += 10
    elif recipe.fibre_per_serving >= 1:
        score += 5

    # Calorie appropriateness — prefer recipes that fit ~1/3 of daily target
    target_per_meal = user.daily_calorie_target / 3
    diff_pct = abs(recipe.calories_per_serving - target_per_meal) / target_per_meal
    if diff_pct < 0.2:
        score += 10
    elif diff_pct < 0.4:
        score += 5
    elif diff_pct > 1.0:
        score -= 10  # way off target

    return max(0, min(100, score))


def score_variety_bonus(cuisine_group: str, recent_cuisines: list) -> float:
    """
    Score 0-100 based on cuisine variety within a meal plan.
    Rewards cuisines the user hasn't had recently.

    - 100 points if cuisine not in recent list (or list is empty)
    - 70 points if appeared once recently
    - 50 points if appeared twice recently
    - 30 points if appeared 3+ times recently (never zero - some variety value)

    For single-meal recommendations (empty recent_cuisines), always returns 100.
    """
    if not recent_cuisines or not cuisine_group:
        return 100.0
    count = recent_cuisines.count(cuisine_group)
    if count == 0:
        return 100.0
    if count == 1:
        return 70.0
    if count == 2:
        return 50.0
    return 30.0


def score_cost_efficiency(
    recipe: Recipe,
    user: UserContext,
    food_prices: dict,
) -> float:
    """
    Score 0-100 based on nutrition per local currency unit.
    Cheaper recipes with good nutrition score higher.
    """
    cost = calculate_recipe_cost_local(recipe, food_prices)
    if cost is None or cost <= 0:
        return 50  # neutral if we don't know

    # Calories per currency unit
    if cost == 0:
        return 100
    kcal_per_currency = recipe.calories_per_serving / cost

    # Score based on kcal per currency unit
    # Tuned for typical local prices (e.g. 50-200 kcal per ₹10 in India)
    if kcal_per_currency >= 50:
        return 100
    elif kcal_per_currency >= 30:
        return 80
    elif kcal_per_currency >= 20:
        return 60
    elif kcal_per_currency >= 10:
        return 40
    elif kcal_per_currency >= 5:
        return 20
    else:
        return 10


# ─────────────────────────────────────────────
# Main orchestration
# ─────────────────────────────────────────────

@dataclass
class RecommendationResult:
    """Output of a recommendation call."""
    recipes: list  # list of ScoredRecipe
    total_recipes_evaluated: int
    rejection_summary: dict  # {filter_name: count_rejected}
    user_context: UserContext


def recommend_meals(
    user: UserContext,
    meal_type: Optional[str] = None,
    count: int = 10,
    debug: bool = False,
) -> RecommendationResult:
    """
    Main recommendation entry point.

    Args:
        user: UserContext with all user data
        meal_type: Filter to one meal type (breakfast/lunch/dinner/snack) or None
        count: Number of recipes to return
        debug: If True, print rejection counts at each filter stage

    Returns:
        RecommendationResult with top scored recipes
    """
    # Step 1: Fetch all recipes (filtered by meal_type if given)
    recipes = fetch_all_recipes(meal_type=meal_type)
    initial_count = len(recipes)
    if debug:
        print(f"  Initial recipes: {initial_count}")

    if not recipes:
        return RecommendationResult([], 0, {}, user)

    # Step 2: Fetch ingredients for all these recipes
    recipe_ids = [r.id for r in recipes]
    ingredients_map = fetch_ingredients_for_recipes(recipe_ids)
    for r in recipes:
        r.ingredients = ingredients_map.get(r.id, [])

    # Step 3: Fetch reference data we need for filtering
    food_allergens = fetch_food_allergens() if user.allergens else {}
    food_meta = fetch_food_meta() if not (
        user.eats_beef and user.eats_pork and user.eats_chicken
        and user.eats_mutton and user.eats_seafood and user.eats_eggs
    ) else {}
    food_availability = fetch_food_availability(user.country_id)
    food_prices = fetch_food_prices(user.country_id)
    recipe_equipment = fetch_recipe_equipment() if user.equipment else {}

    rejection_summary = {}

    # Step 4: Run hard filters in order
    recipes, rej = filter_by_allergens(recipes, user, food_allergens)
    rejection_summary["allergens"] = len(rej)
    if debug:
        print(f"  After allergen filter: {len(recipes)} (-{len(rej)})")

    recipes, rej = filter_by_dietary(recipes, user)
    rejection_summary["dietary"] = len(rej)
    if debug:
        print(f"  After dietary filter: {len(recipes)} (-{len(rej)})")

    recipes, rej = filter_by_meat_prefs(recipes, user, food_meta)
    rejection_summary["meat_prefs"] = len(rej)
    if debug:
        print(f"  After meat prefs filter: {len(recipes)} (-{len(rej)})")

    recipes, rej = filter_by_availability(recipes, user, food_availability)
    rejection_summary["availability"] = len(rej)
    if debug:
        print(f"  After availability filter: {len(recipes)} (-{len(rej)})")

    recipes, rej = filter_by_equipment(recipes, user, recipe_equipment)
    rejection_summary["equipment"] = len(rej)
    if debug:
        print(f"  After equipment filter: {len(recipes)} (-{len(rej)})")

    recipes, rej = filter_by_medical(recipes, user)
    rejection_summary["medical"] = len(rej)
    if debug:
        print(f"  After medical filter: {len(recipes)} (-{len(rej)})")

    recipes, rej = filter_by_budget(recipes, user, food_prices)
    rejection_summary["budget"] = len(rej)
    if debug:
        print(f"  After budget filter: {len(recipes)} (-{len(rej)})")

    # Step 5: Derive user's cuisine preferences (from country/continent + cultural bg + override)
    primary_groups, secondary_groups = get_user_cuisine_preference(
        country_iso2=user.country_iso2,
        cultural_background=user.cultural_background,
        user_override=user.preferred_cuisines_override,
        continent=user.continent,
    )
    if debug:
        print(f"  Cuisine preference: primary={primary_groups}, secondary={secondary_groups}")

    # Step 6: Score remaining recipes (50% nutrition + 25% cultural + 20% cost + 5% variety)
    scored = []
    for recipe in recipes:
        nutrition = score_nutrition_quality(recipe, user)
        cost = score_cost_efficiency(recipe, user, food_prices)
        cultural = score_cultural_fit(recipe.cuisine_type, primary_groups, secondary_groups)
        cuisine_grp = get_cuisine_group(recipe.cuisine_type)
        variety = score_variety_bonus(cuisine_grp, user.recent_cuisines)
        composite = round(
            nutrition * 0.50 + cultural * 0.25 + cost * 0.20 + variety * 0.05, 2
        )
        cost_local = calculate_recipe_cost_local(recipe, food_prices) or 0
        scored.append(ScoredRecipe(
            recipe=recipe,
            nutrition_score=nutrition,
            cost_score=cost,
            composite_score=composite,
            estimated_cost_local=cost_local,
            cultural_score=cultural,
            variety_score=variety,
            cuisine_group=cuisine_grp,
        ))

    # Step 6: Sort by composite score, return top N
    scored.sort(key=lambda s: -s.composite_score)
    top = scored[:count]

    if debug:
        print(f"  Final scored: {len(scored)}, returning top {len(top)}")

    return RecommendationResult(
        recipes=top,
        total_recipes_evaluated=initial_count,
        rejection_summary=rejection_summary,
        user_context=user,
    )
