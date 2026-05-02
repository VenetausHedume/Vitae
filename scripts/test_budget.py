import sys
sys.path.insert(0, '.')
from engine.price_engine import estimate_recipe_cost, check_meal_budget, suggest_budget_swaps

# Test 1: Cost of a typical Indian meal
print("TEST 1: Cost of Chicken Chowmein in India")
cost = estimate_recipe_cost(
    ingredient_quantities={"chicken": 400, "wheat flour": 200, "onion": 60, "oil": 20, "garlic": 15},
    ppp_factor=24.13, continent="Asia", city_tier="METRO", servings=2
)
print(f"  Total: {cost['total_cost_local']:.2f} INR")
print(f"  Per serving: {cost['cost_per_serving']:.2f} INR")
for ing, c in cost["ingredient_costs"].items():
    print(f"    {ing}: {c:.2f} INR")

# Test 2: Budget check
print("\nTEST 2: Does this meal fit a 200 INR/day budget?")
budget = check_meal_budget(
    meal_ingredients={"chicken": 400, "wheat flour": 200, "onion": 60, "oil": 20, "garlic": 15},
    daily_budget_local=200, meal_ratio=0.375,
    ppp_factor=24.13, continent="Asia", city_tier="METRO"
)
print(f"  Meal budget: {budget['meal_budget']:.2f} INR")
print(f"  Estimated cost: {budget['estimated_cost']:.2f} INR")
print(f"  Within budget: {budget['within_budget']}")

# Test 3: Budget swap suggestions
print("\nTEST 3: Cheaper alternatives if over budget")
swaps = suggest_budget_swaps(
    meal_ingredients={"beef": 500, "cheese": 100, "cream": 100, "mushroom": 200},
    daily_budget_local=150, meal_ratio=0.375,
    ppp_factor=24.13, continent="Asia", city_tier="METRO"
)
for s in swaps:
    print(f"  Replace {s['replace']} ({s['original_cost']:.2f}) with {s['with']} ({s['swap_cost']:.2f}) -> saves {s['saves']:.2f} INR")
