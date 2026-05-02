"""
VITAE — Recommendation Engine Test
===================================
Tests the recommendation engine with realistic user scenarios
against the live Supabase database.

Run: python tests/test_recommendation.py
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from engine.recommendation import (
    UserContext, UserAllergen, UserMedicalCondition,
    AllergenSeverity, CityTier, MealType,
    recommend_meals,
)


def print_results(scenario_name, result):
    print(f"\n{'=' * 65}")
    print(f"  SCENARIO: {scenario_name}")
    print(f"{'=' * 65}")
    print(f"  Total recipes evaluated: {result.total_recipes_evaluated}")
    print(f"  Rejection summary:")
    for filter_name, count in result.rejection_summary.items():
        print(f"    {filter_name:15s} -{count}")
    print(f"  Recommendations: {len(result.recipes)}")
    print()
    for i, scored in enumerate(result.recipes[:10], 1):
        r = scored.recipe
        print(f"  {i:2d}. {r.name[:45]:47s} "
              f"score={scored.composite_score:5.1f} "
              f"({r.calories_per_serving:.0f} kcal)")


def test_indian_vegetarian_breakfast():
    """Indian vegetarian user looking for breakfast in Hyderabad."""
    user = UserContext(
        user_id="test_indian_veg",
        country_id=1,  # India
        country_iso2="IN",
        city_tier=CityTier.METRO,
        daily_calorie_target=2000,
        daily_budget_local=300.0,  # ₹300/day
        daily_budget_usd=3.6,
        currency_code="INR",
        ppp_factor=1.0,
        dietary_restrictions=["VEG"],
        eats_beef=False,
        eats_pork=False,
        eats_chicken=False,
        eats_mutton=False,
        eats_seafood=False,
        eats_eggs=True,  # ovo-vegetarian
        allergens=[],
        medical_conditions=[],
        equipment=["GAS_STOVE", "PRESSURE_COOKER"],
    )
    result = recommend_meals(user, meal_type="breakfast", count=10, debug=True)
    print_results("Indian Vegetarian — Breakfast", result)


def test_us_gluten_free_dinner():
    """US user with gluten allergy looking for dinner."""
    user = UserContext(
        user_id="test_us_gf",
        country_id=23,  # USA
        country_iso2="US",
        city_tier=CityTier.METRO,
        daily_calorie_target=2200,
        daily_budget_local=20.0,  # $20/day
        daily_budget_usd=20.0,
        currency_code="USD",
        ppp_factor=1.0,
        dietary_restrictions=[],
        eats_beef=True,
        eats_pork=True,
        eats_chicken=True,
        eats_mutton=True,
        eats_seafood=True,
        eats_eggs=True,
        allergens=[
            UserAllergen(
                allergen_id=1,  # GLUTEN
                allergen_code="GLUTEN",
                severity=AllergenSeverity.ALLERGY,
            )
        ],
        medical_conditions=[],
        equipment=["GAS_STOVE", "OVEN", "MICROWAVE"],
    )
    result = recommend_meals(user, meal_type="dinner", count=10, debug=True)
    print_results("US Gluten-Free — Dinner", result)


def test_diabetic_lunch():
    """User with diabetes looking for lunch."""
    user = UserContext(
        user_id="test_diabetic",
        country_id=1,
        country_iso2="IN",
        city_tier=CityTier.METRO,
        daily_calorie_target=1800,
        daily_budget_local=400.0,
        daily_budget_usd=4.8,
        currency_code="INR",
        ppp_factor=1.0,
        dietary_restrictions=[],
        eats_beef=True,
        eats_pork=True,
        eats_chicken=True,
        eats_mutton=True,
        eats_seafood=True,
        eats_eggs=True,
        allergens=[],
        medical_conditions=[
            UserMedicalCondition(
                condition_id=1,
                condition_code="DIABETES",
                severity="moderate",
            )
        ],
        equipment=["GAS_STOVE", "PRESSURE_COOKER"],
    )
    result = recommend_meals(user, meal_type="lunch", count=10, debug=True)
    print_results("Diabetic User — Lunch", result)


def main():
    print("\n" + "=" * 65)
    print("  VITAE RECOMMENDATION ENGINE — Test Suite")
    print("=" * 65)

    try:
        test_indian_vegetarian_breakfast()
    except Exception as e:
        print(f"\n  [X] Indian veg breakfast test failed: {e}")
        import traceback
        traceback.print_exc()

    try:
        test_us_gluten_free_dinner()
    except Exception as e:
        print(f"\n  [X] US GF dinner test failed: {e}")
        import traceback
        traceback.print_exc()

    try:
        test_diabetic_lunch()
    except Exception as e:
        print(f"\n  [X] Diabetic lunch test failed: {e}")
        import traceback
        traceback.print_exc()

    print(f"\n{'=' * 65}")
    print(f"  Tests complete.")
    print(f"{'=' * 65}\n")


if __name__ == "__main__":
    main()
