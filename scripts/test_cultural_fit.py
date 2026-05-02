"""
VITAE — Cultural Fit Integration Test
======================================
Runs 4 diverse user scenarios and verifies cultural awareness works.

Balanced success criteria:
  - Top 10 recipes average >= 70 on cultural_score
  - Top 3 recipes are in user's primary cuisine group
  - No exotic (cultural_score == 25) recipes in top 5

Scenarios:
  1. Indian user in India         -> expect mostly Indian
  2. Filipino diaspora in Germany -> expect Filipino primary + Western secondary
  3. Mexican user in USA          -> expect Mexican + Western mix
  4. Japanese vegan               -> expect vegan Japanese + East Asian
"""
import sys
sys.path.insert(0, '.')

from engine.recommendation import (
    UserContext, CityTier, recommend_meals
)


def make_base_user(country_id, country_iso2, **overrides):
    """Build a default UserContext with overrides."""
    base = dict(
        user_id="test-user",
        country_id=country_id,
        country_iso2=country_iso2,
        city_tier=CityTier.METRO,
        daily_calorie_target=2000,
        daily_budget_local=None,
        daily_budget_usd=None,
        currency_code="USD",
        ppp_factor=1.0,
        dietary_restrictions=[],
        eats_beef=True, eats_pork=True, eats_chicken=True,
        eats_mutton=True, eats_seafood=True, eats_eggs=True,
        allergens=[],
        medical_conditions=[],
        equipment=["GAS_STOVE", "OVEN"],
        max_prep_time_mins=None,
        cooking_difficulty=None,
    )
    base.update(overrides)
    return UserContext(**base)


def evaluate(label, user, meal_type="dinner", count=10):
    print(f"\n{'='*65}")
    print(f"  {label}")
    print('='*65)

    result = recommend_meals(user=user, meal_type=meal_type, count=count, debug=True)

    if not result.recipes:
        print("  [X] NO RECIPES RETURNED")
        return False

    print(f"\n  Top {len(result.recipes)} recipes:")
    print(f"  {'Rank':<5}{'Cultural':<10}{'Nutrition':<11}{'Cost':<7}{'Variety':<9}{'Composite':<11}{'Cuisine':<18}Name")
    print(f"  {'-'*5}{'-'*10}{'-'*11}{'-'*7}{'-'*9}{'-'*11}{'-'*18}{'-'*40}")
    for i, sr in enumerate(result.recipes, 1):
        name = sr.recipe.name[:38]
        cuisine = (sr.cuisine_group or sr.recipe.cuisine_type or "?")[:16]
        print(f"  {i:<5}{sr.cultural_score:<10.1f}{sr.nutrition_score:<11.1f}"
              f"{sr.cost_score:<7.1f}{sr.variety_score:<9.1f}"
              f"{sr.composite_score:<11.2f}{cuisine:<18}{name}")

    # Balanced criteria
    cultural_scores = [sr.cultural_score for sr in result.recipes]
    avg_cultural = sum(cultural_scores) / len(cultural_scores)

    top3_cultural = [sr.cultural_score for sr in result.recipes[:3]]
    top3_all_primary = all(s == 100.0 for s in top3_cultural)

    top5_no_exotic = all(sr.cultural_score > 25.0 for sr in result.recipes[:5])

    print(f"\n  Evaluation:")
    print(f"    Avg cultural score (top {len(result.recipes)}): {avg_cultural:.1f}  "
          f"(target >= 70)  {'PASS' if avg_cultural >= 70 else 'FAIL'}")
    print(f"    Top 3 all in primary cuisine: {top3_all_primary}  "
          f"{'PASS' if top3_all_primary else 'FAIL'}")
    print(f"    Top 5 no exotic recipes: {top5_no_exotic}  "
          f"{'PASS' if top5_no_exotic else 'FAIL'}")

    passed = (avg_cultural >= 70) and top3_all_primary and top5_no_exotic
    print(f"    OVERALL: {'PASS' if passed else 'FAIL'}")
    return passed


# Scenario 1: Indian user in India
user1 = make_base_user(country_id=1, country_iso2="IN",
                       currency_code="INR", ppp_factor=24.13)
p1 = evaluate("SCENARIO 1: Indian user in India", user1)

# Scenario 2: Filipino diaspora in Germany
# country_iso2=DE (Germany) but cultural_background=['southeast_asian']
# Need country_id for Germany - will need to look up. Using a placeholder ID.
user2 = make_base_user(
    country_id=32,  # Germany - any country_id works for this test
    country_iso2="DE",
    cultural_background=["southeast_asian"],
    currency_code="EUR",
    ppp_factor=0.75,
)
p2 = evaluate("SCENARIO 2: Filipino diaspora in Germany", user2)

# Scenario 3: Mexican user in USA (2nd gen)
user3 = make_base_user(
    country_id=23,  # USA
    country_iso2="US",
    cultural_background=["latin_american"],
    currency_code="USD",
    ppp_factor=1.0,
)
p3 = evaluate("SCENARIO 3: Mexican-American user in USA", user3)

# Scenario 4: Japanese vegan
user4 = make_base_user(
    country_id=7,  # Japan
    country_iso2="JP",
    currency_code="JPY",
    ppp_factor=107.0,
    dietary_restrictions=["VEG", "VEGAN"],
    eats_beef=False, eats_pork=False, eats_chicken=False,
    eats_mutton=False, eats_seafood=False, eats_eggs=False,
)
p4 = evaluate("SCENARIO 4: Japanese vegan", user4)

print(f"\n{'='*65}")
print(f"  SUMMARY")
print('='*65)
print(f"  Scenario 1 (Indian in India):         {'PASS' if p1 else 'FAIL'}")
print(f"  Scenario 2 (Filipino in Germany):     {'PASS' if p2 else 'FAIL'}")
print(f"  Scenario 3 (Mexican in USA):          {'PASS' if p3 else 'FAIL'}")
print(f"  Scenario 4 (Japanese vegan):          {'PASS' if p4 else 'FAIL'}")
print(f"  Overall: {sum([p1,p2,p3,p4])}/4 scenarios passed")
