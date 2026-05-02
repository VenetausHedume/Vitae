"""
VITAE - Price Engine
=====================
Generates and manages food prices across all countries.

Three price layers (highest priority wins):
  Layer 1: User's own reported prices (most accurate)
  Layer 2: Crowdsourced city/region averages (other users nearby)
  Layer 3: FAO baseline x PPP x city tier (always available fallback)

Price generation uses:
  - FAO/World Bank international reference prices (USD/kg)
  - Country PPP factors (from countries table)
  - City tier multipliers (METRO/MIDSIZE/SMALL/RURAL)
  - Food category multipliers (processed > raw staples)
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
# FAO BASELINE REFERENCE PRICES (USD/kg, international average 2024)
# ==================================================================
# Sources:
#   - FAO Food Price Monitoring Analysis (FPMA) 2024
#   - World Bank Pink Sheet commodity prices 2024
#   - USDA Agricultural Marketing Service
#   - FAO GIEWS country price databases
#
# These are approximate INTERNATIONAL wholesale prices in USD/kg.
# They get adjusted by PPP, category, and city tier to create local prices.

FAO_REFERENCE_PRICES_USD = {
    # Grains & Staples
    "rice":          0.55,    # long grain white rice
    "wheat flour":   0.45,    # refined wheat flour
    "rice flour":    0.70,    # rice flour
    "rice noodles":  1.20,    # dried rice noodles

    # Legumes & Pulses
    "lentil":        0.90,    # red/brown lentils
    "chickpea":      1.00,    # dried chickpeas
    "black bean":    0.85,    # dried black beans
    "pea":           0.80,    # green peas (dried)

    # Animal Protein
    "chicken":       3.50,    # whole chicken/parts average
    "beef":          8.00,    # beef cuts average
    "pork":          4.50,    # pork cuts average
    "lamb":          9.00,    # lamb/goat
    "mutton":        8.50,    # mutton
    "fish":          5.00,    # white fish average
    "prawn":         10.00,   # shrimp/prawns
    "egg":           2.50,    # per kg (about 16-18 eggs)

    # Dairy
    "milk":          1.00,    # fresh whole milk per liter
    "yogurt":        1.50,    # plain yogurt
    "cheese":        6.00,    # basic cheese
    "butter":        5.50,    # unsalted butter
    "cream":         4.00,    # heavy cream

    # Plant Protein
    "tofu":          2.00,    # firm tofu
    "peanut":        2.50,    # raw peanuts
    "almond":        8.00,    # raw almonds
    "sesame":        4.00,    # sesame seeds

    # Vegetables
    "onion":         0.60,    # yellow/red onions
    "tomato":        0.80,    # fresh tomatoes
    "potato":        0.50,    # white potatoes
    "carrot":        0.70,    # fresh carrots
    "cabbage":       0.40,    # green cabbage
    "spinach":       1.20,    # fresh spinach
    "pepper":        1.50,    # bell peppers
    "lettuce":       1.00,    # cos/romaine
    "cucumber":      0.60,    # fresh cucumber
    "eggplant":      0.80,    # aubergine
    "mushroom":      3.00,    # button mushrooms
    "broccoli":      1.50,    # fresh broccoli
    "zucchini":      0.90,    # fresh zucchini
    "sweet corn":    0.70,    # fresh corn
    "bean sprouts":  1.00,    # fresh sprouts
    "pumpkin":       0.50,    # whole pumpkin
    "sweet potato":  0.60,    # fresh sweet potato
    "turnip":        0.50,    # fresh turnips

    # Fruits
    "banana":        0.80,    # fresh bananas
    "mango":         1.50,    # fresh mangoes (seasonal avg)
    "pineapple":     0.90,    # fresh pineapple
    "lemon":         1.20,    # fresh lemons/limes
    "orange":        0.80,    # fresh oranges
    "pear":          1.20,    # fresh pears
    "coconut":       1.00,    # coconut milk (canned equivalent)

    # Fats & Oils
    "oil":           1.50,    # vegetable/palm oil
    "garlic":        3.00,    # fresh garlic
    "ginger":        2.50,    # fresh ginger

    # Sweeteners & Condiments
    "sugar":         0.60,    # white granulated sugar
    "honey":         6.00,    # raw honey
    "salt":          0.30,    # table salt
    "chocolate":     4.00,    # cocoa powder
    "cinnamon":      8.00,    # ground cinnamon
    "coffee":        5.00,    # instant coffee
}


# ==================================================================
# ADJUSTMENT FACTORS
# ==================================================================

# City tier multipliers (relative to national average)
CITY_TIER_MULTIPLIER = {
    "METRO":   1.25,   # major cities 25% above national avg
    "MIDSIZE": 1.10,   # mid-size cities 10% above
    "SMALL":   0.95,   # small towns 5% below
    "RURAL":   0.80,   # rural areas 20% below
}

# Regional price adjustment — some regions are systematically cheaper/more expensive
# Multiplied on top of PPP adjustment
REGION_MULTIPLIER = {
    "Asia":          0.75,    # generally cheaper food costs
    "Africa":        0.70,    # cheapest food globally
    "Europe":        1.30,    # more expensive
    "North America": 1.20,    # moderate-expensive
    "South America": 0.85,    # moderate
    "Americas":      1.00,    # average (for DB that uses "Americas")
    "Oceania":       1.35,    # expensive (Australia/NZ)
}

# Category availability multiplier — some foods cost more in regions
# where they're not locally produced (imported)
IMPORT_PENALTY = {
    # (food_category, continent) -> multiplier
    # Foods that need importing in certain regions cost more
    ("prawn", "Africa"):     1.8,
    ("cheese", "Asia"):      1.5,
    ("butter", "Asia"):      1.4,
    ("cream", "Asia"):       1.5,
    ("almond", "Africa"):    2.0,
    ("almond", "Asia"):      1.6,
    ("broccoli", "Africa"):  1.5,
    ("mushroom", "Africa"):  1.8,
    ("pear", "Asia"):        1.3,
    ("coffee", "Americas"):  0.8,  # cheaper where produced
    ("rice", "Africa"):      1.2,  # imported in many African countries
    ("coconut", "Europe"):   1.5,
    ("mango", "Europe"):     2.0,
    ("mango", "North America"): 1.5,
}


# ==================================================================
# PRICE CALCULATION
# ==================================================================

@dataclass
class PriceEstimate:
    """Estimated price for a food item in a specific location."""
    food_id: int
    food_name: str
    country_id: int
    currency_code: str
    estimated_price_local: float    # per kg in local currency
    estimated_min: float            # -20% for budget shopping
    estimated_max: float            # +20% for premium
    price_source: str               # "fao_baseline", "user_reported", "crowdsourced"
    confidence: str                 # "low", "medium", "high"


def calculate_local_price(
    food_name: str,
    ppp_factor: float,
    continent: str = "",
    city_tier: str = "MIDSIZE",
) -> float:
    """
    Calculate estimated local price per kg for a food item.

    Formula: FAO_USD_price × PPP_factor × region_mult × city_tier_mult × import_penalty
    """
    # Get base USD price
    base_usd = FAO_REFERENCE_PRICES_USD.get(food_name.lower())
    if base_usd is None:
        # Try partial match
        for key, price in FAO_REFERENCE_PRICES_USD.items():
            if key in food_name.lower() or food_name.lower() in key:
                base_usd = price
                break
    if base_usd is None:
        base_usd = 1.50  # fallback median price

    # Apply PPP factor (converts USD to local currency equivalent)
    local_price = base_usd * ppp_factor

    # Apply regional multiplier
    region_mult = REGION_MULTIPLIER.get(continent, 1.0)
    local_price *= region_mult

    # Apply city tier
    tier_mult = CITY_TIER_MULTIPLIER.get(city_tier, 1.0)
    local_price *= tier_mult

    # Apply import penalty if applicable
    import_key = (food_name.lower(), continent)
    import_mult = IMPORT_PENALTY.get(import_key, 1.0)
    local_price *= import_mult

    return round(local_price, 2)


def estimate_recipe_cost(
    ingredient_quantities: dict,
    ppp_factor: float,
    continent: str = "",
    city_tier: str = "MIDSIZE",
    servings: int = 1,
) -> dict:
    """
    Estimate total cost of a recipe from its ingredients.

    Args:
        ingredient_quantities: {ingredient_name: quantity_g, ...}
        ppp_factor: Country's PPP factor
        continent: For regional pricing
        city_tier: METRO/MIDSIZE/SMALL/RURAL
        servings: Number of servings the recipe makes

    Returns:
        {
            "total_cost_local": float,
            "cost_per_serving": float,
            "ingredient_costs": {name: cost, ...},
            "currency_note": "Prices in local currency"
        }
    """
    total = 0.0
    breakdown = {}

    for ing_name, qty_g in ingredient_quantities.items():
        price_per_kg = calculate_local_price(ing_name, ppp_factor, continent, city_tier)
        cost = price_per_kg * (qty_g / 1000.0)
        breakdown[ing_name] = round(cost, 2)
        total += cost

    return {
        "total_cost_local": round(total, 2),
        "cost_per_serving": round(total / max(servings, 1), 2),
        "ingredient_costs": breakdown,
        "currency_note": "Prices in local currency",
    }


# ==================================================================
# USER PRICE CALIBRATION
# ==================================================================

def calibrate_from_user_prices(
    user_prices: dict,
    ppp_factor: float,
    continent: str = "",
    city_tier: str = "MIDSIZE",
) -> float:
    """
    When user reports prices for a few staples, calculate a calibration
    factor to adjust ALL prices.

    Args:
        user_prices: {ingredient_name: actual_local_price_per_kg, ...}
                     User reports 3-5 staple prices
        ppp_factor: Country PPP
        continent: Region
        city_tier: City tier

    Returns:
        calibration_factor: multiply all estimated prices by this
        (e.g., 1.15 means our estimates are 15% too low)
    """
    if not user_prices:
        return 1.0

    ratios = []
    for name, actual_price in user_prices.items():
        estimated = calculate_local_price(name, ppp_factor, continent, city_tier)
        if estimated > 0 and actual_price > 0:
            ratios.append(actual_price / estimated)

    if not ratios:
        return 1.0

    # Use median ratio (robust to outliers)
    ratios.sort()
    mid = len(ratios) // 2
    if len(ratios) % 2 == 0:
        calibration = (ratios[mid - 1] + ratios[mid]) / 2
    else:
        calibration = ratios[mid]

    # Clamp to reasonable range (prices shouldn't be 5x off)
    calibration = max(0.3, min(calibration, 3.0))

    return round(calibration, 3)


def calculate_calibrated_price(
    food_name: str,
    ppp_factor: float,
    continent: str = "",
    city_tier: str = "MIDSIZE",
    calibration_factor: float = 1.0,
) -> float:
    """Calculate price with user calibration applied."""
    base = calculate_local_price(food_name, ppp_factor, continent, city_tier)
    return round(base * calibration_factor, 2)


# ==================================================================
# BUDGET-CONSTRAINED MEAL PLANNING
# ==================================================================

def check_meal_budget(
    meal_ingredients: dict,
    daily_budget_local: float,
    meal_ratio: float,
    ppp_factor: float,
    continent: str = "",
    city_tier: str = "MIDSIZE",
    calibration_factor: float = 1.0,
) -> dict:
    """
    Check if a meal fits within its budget allocation.

    Args:
        meal_ingredients: {ingredient_name: quantity_g}
        daily_budget_local: User's daily food budget in local currency
        meal_ratio: This meal's share of daily budget (0.25 for breakfast, 0.375 for lunch/dinner)
        ppp_factor, continent, city_tier: For price calculation
        calibration_factor: User's price calibration

    Returns:
        {
            "meal_budget": float,
            "estimated_cost": float,
            "within_budget": bool,
            "overage": float,  # how much over (0 if within)
            "ingredient_costs": {...},
        }
    """
    meal_budget = daily_budget_local * meal_ratio

    total = 0.0
    breakdown = {}
    for name, qty_g in meal_ingredients.items():
        price = calculate_calibrated_price(name, ppp_factor, continent, city_tier, calibration_factor)
        cost = price * (qty_g / 1000.0)
        breakdown[name] = round(cost, 2)
        total += cost

    return {
        "meal_budget": round(meal_budget, 2),
        "estimated_cost": round(total, 2),
        "within_budget": total <= meal_budget,
        "overage": round(max(0, total - meal_budget), 2),
        "ingredient_costs": breakdown,
    }


def suggest_budget_swaps(
    meal_ingredients: dict,
    daily_budget_local: float,
    meal_ratio: float,
    ppp_factor: float,
    continent: str = "",
    city_tier: str = "MIDSIZE",
    calibration_factor: float = 1.0,
) -> list:
    """
    If a meal is over budget, suggest ingredient swaps to bring it within budget.

    Returns list of suggestions: [{"replace": name, "with": name, "saves": amount}, ...]
    """
    budget_check = check_meal_budget(
        meal_ingredients, daily_budget_local, meal_ratio,
        ppp_factor, continent, city_tier, calibration_factor,
    )

    if budget_check["within_budget"]:
        return []  # no swaps needed

    # Sort ingredients by cost (most expensive first)
    costs = budget_check["ingredient_costs"]
    sorted_by_cost = sorted(costs.items(), key=lambda x: -x[1])

    suggestions = []

    # Cheaper alternatives mapping
    CHEAPER_SWAPS = {
        # Expensive → Cheaper alternatives
        "beef":      ["chicken", "lentil", "tofu"],
        "lamb":      ["chicken", "lentil", "tofu"],
        "mutton":    ["chicken", "lentil", "tofu"],
        "prawn":     ["fish", "chicken", "tofu"],
        "fish":      ["chicken", "egg", "tofu"],
        "cheese":    ["yogurt", "tofu"],
        "almond":    ["peanut", "sesame"],
        "cream":     ["yogurt", "coconut"],
        "butter":    ["oil"],
        "mushroom":  ["eggplant", "cabbage"],
        "broccoli":  ["cabbage", "spinach"],
        "mango":     ["banana", "pineapple"],
        "honey":     ["sugar"],
    }

    overage = budget_check["overage"]

    for ing_name, ing_cost in sorted_by_cost:
        if overage <= 0:
            break

        swaps = CHEAPER_SWAPS.get(ing_name.lower(), [])
        for swap_name in swaps:
            swap_price = calculate_calibrated_price(
                swap_name, ppp_factor, continent, city_tier, calibration_factor
            )
            qty_g = meal_ingredients.get(ing_name, 0)
            swap_cost = swap_price * (qty_g / 1000.0)
            savings = ing_cost - swap_cost

            if savings > 0:
                suggestions.append({
                    "replace": ing_name,
                    "with": swap_name,
                    "original_cost": round(ing_cost, 2),
                    "swap_cost": round(swap_cost, 2),
                    "saves": round(savings, 2),
                })
                overage -= savings
                break  # one swap per ingredient

    return suggestions


# ==================================================================
# SQL GENERATION - Seed prices for all countries
# ==================================================================

def generate_price_seed_sql(
    ingredient_food_ids: dict,
    countries: list,
    output_path: str = "scripts/seed_prices.sql",
) -> str:
    """
    Generate SQL to seed food_prices_country for all ingredients × all countries.

    Args:
        ingredient_food_ids: {ingredient_name: food_id, ...}
        countries: list of {id, iso2, name, continent, ppp_factor, currency_code}
        output_path: where to write the SQL file

    Returns:
        path to generated SQL file
    """
    rows = []

    for country in countries:
        cid = country["id"]
        ppp = float(country.get("ppp_factor") or 1.0)
        continent = country.get("continent", "")
        currency = country.get("currency_code", "USD")

        for ing_name, food_id in ingredient_food_ids.items():
            price = calculate_local_price(ing_name, ppp, continent)
            price_min = round(price * 0.80, 2)
            price_max = round(price * 1.20, 2)

            rows.append((food_id, cid, price, price_min, price_max, currency))

    # Write SQL
    with open(output_path, "w", encoding="utf-8") as f:
        f.write("-- VITAE: Seed food prices for all ingredients x all countries\n")
        f.write(f"-- Total rows: {len(rows)}\n")
        f.write("-- Source: FAO FPMA 2024 baseline x PPP x region multiplier\n\n")

        # Delete old data for these food_ids first
        food_ids = list(ingredient_food_ids.values())
        f.write(f"DELETE FROM food_prices_country WHERE food_id IN ({','.join(str(fid) for fid in food_ids)});\n\n")

        # Insert in batches
        batch_size = 500
        for i in range(0, len(rows), batch_size):
            batch = rows[i:i+batch_size]
            f.write("INSERT INTO food_prices_country (food_id, country_id, estimated_price_local, estimated_min, estimated_max, currency_code) VALUES\n")
            vals = []
            for fid, cid, price, pmin, pmax, curr in batch:
                vals.append(f"  ({fid}, {cid}, {price}, {pmin}, {pmax}, '{curr}')")
            f.write(",\n".join(vals))
            f.write("\nON CONFLICT DO NOTHING;\n\n")

    print(f"  Generated {len(rows)} price rows -> {output_path}")
    return output_path
