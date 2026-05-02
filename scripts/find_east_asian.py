import sys
sys.path.insert(0, '.')
from engine.recommendation import UserContext, CityTier, recommend_meals

u = UserContext(user_id="t", country_id=7, country_iso2="JP", city_tier=CityTier.METRO,
    daily_calorie_target=2000, daily_budget_local=None, daily_budget_usd=None,
    currency_code="JPY", ppp_factor=107.0,
    dietary_restrictions=["VEG","VEGAN"], eats_beef=False, eats_pork=False,
    eats_chicken=False, eats_mutton=False, eats_seafood=False, eats_eggs=False,
    allergens=[], medical_conditions=[], equipment=["GAS_STOVE","OVEN"])

result = recommend_meals(user=u, meal_type="dinner", count=200, debug=False)
# Filter to just Japanese/East Asian cuisine results
print("All East Asian results (any rank):\n")
for i, sr in enumerate(result.recipes, 1):
    g = sr.cuisine_group
    if g in ["japanese", "chinese", "korean"]:
        print(f"#{i:>3} cultural={sr.cultural_score:>5.0f} nutrition={sr.nutrition_score:>5.1f} composite={sr.composite_score:>6.2f} [{g}] cal={sr.recipe.calories_per_serving} {sr.recipe.name}")
