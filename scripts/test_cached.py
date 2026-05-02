import sys
sys.path.insert(0, '.')
import engine.recommendation as rec

# Monkey-patch: cache prices globally so they're fetched only once
_price_cache = {}

original_fetch = rec.fetch_food_prices

def cached_fetch_prices(country_id):
    if country_id not in _price_cache:
        print(f"  [cache] Fetching prices for country {country_id}...")
        _price_cache[country_id] = original_fetch(country_id)
        print(f"  [cache] Got {len(_price_cache[country_id])} prices")
    return _price_cache[country_id]

rec.fetch_food_prices = cached_fetch_prices

from engine.program_generator import generate_weekly_program, Gender, ActivityLevel
from engine.recommendation import UserContext, CityTier

user = UserContext(
    user_id="test", country_id=1, country_iso2="IN",
    city_tier=CityTier.METRO, daily_calorie_target=1944,
    daily_budget_local=300, daily_budget_usd=12.0,
    currency_code="INR", ppp_factor=24.13,
    dietary_restrictions=[], eats_beef=False, eats_pork=False,
    eats_chicken=True, eats_mutton=True, eats_seafood=True, eats_eggs=True,
    allergens=[], medical_conditions=[], equipment=["GAS_STOVE"]
)

import time
start = time.time()
program = generate_weekly_program(
    user=user, weight_kg=85, height_cm=170, age=28,
    sex=Gender.MALE, activity_level=ActivityLevel.LIGHTLY_ACTIVE,
    ethnicity="south_asian"
)
elapsed = time.time() - start

print(f"\nDone in {elapsed:.0f} seconds!")
print(f"Goal: {program.health_analysis.program_goal}")
print(f"Unique recipes: {program.unique_recipes_count}")
for day in program.daily_schedules[:2]:
    print(f"\n{day.day_name}:")
    if day.breakfast: print(f"  Breakfast: {day.breakfast.recipe.name[:40]}")
    if day.lunch: print(f"  Lunch: {day.lunch.recipe.name[:40]}")
    if day.dinner: print(f"  Dinner: {day.dinner.recipe.name[:40]}")
