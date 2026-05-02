import sys
sys.path.insert(0, '.')
from engine.substitution import find_substitutes

print("TEST 1: Replace chicken for a vegetarian Indian user\n")
subs = find_substitutes(
    blocked_food_id=2993,       # Chicken, mince, raw
    original_quantity_g=400,
    country_id=1,               # India
    user_dietary=["VEG"],
    reason="dietary",
    count=5,
    debug=True,
)

print("\n\nTEST 2: Replace pork for a halal user\n")
subs2 = find_substitutes(
    blocked_food_id=731,        # Pork, Ground, Raw
    original_quantity_g=300,
    country_id=1,
    user_dietary=["HALAL"],
    reason="dietary",
    count=5,
    debug=True,
)

print("\n\nTEST 3: Replace peanuts (allergen) for anyone\n")
subs3 = find_substitutes(
    blocked_food_id=737,        # Peanuts, Raw
    original_quantity_g=80,
    country_id=1,
    user_dietary=[],
    reason="allergen",
    count=5,
    debug=True,
)
