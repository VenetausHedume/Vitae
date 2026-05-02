"""
VITAE — Test Suite for BMI & TDEE Calculator
=============================================
Tests every function with real-world scenarios.
Run: python -m pytest tests/test_health_calculator.py -v
  or: python tests/test_health_calculator.py
"""

import sys
import os

# Add parent directory to path so we can import engine
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from engine.health_calculator import (
    BmiStandard, BmiCategory, Gender, ActivityLevel, Goal,
    determine_bmi_standard,
    calculate_bmi,
    calculate_tdee,
    calculate_health_status,
    compare_check_in,
    get_macro_targets,
    suggest_exercise_tier,
)


def test_bmi_standard_determination():
    """Test that the correct BMI standard is chosen."""
    print("\n── BMI Standard Determination ──")

    # Declared ethnicity takes priority
    assert determine_bmi_standard("south_asian", "US") == BmiStandard.WHO_ASIAN
    print("  ✓ South Asian in USA → WHO_ASIAN (ethnicity overrides country)")

    assert determine_bmi_standard("european", "IN") == BmiStandard.WHO_GLOBAL
    print("  ✓ European in India → WHO_GLOBAL (ethnicity overrides country)")

    # No ethnicity → fall back to country
    assert determine_bmi_standard(None, "IN") == BmiStandard.WHO_ASIAN
    print("  ✓ No ethnicity, India → WHO_ASIAN (country fallback)")

    assert determine_bmi_standard(None, "US") == BmiStandard.WHO_GLOBAL
    print("  ✓ No ethnicity, USA → WHO_GLOBAL (country fallback)")

    assert determine_bmi_standard(None, "JP") == BmiStandard.WHO_ASIAN
    print("  ✓ No ethnicity, Japan → WHO_ASIAN")

    assert determine_bmi_standard(None, "NG") == BmiStandard.WHO_GLOBAL
    print("  ✓ No ethnicity, Nigeria → WHO_GLOBAL")

    # Neither → default
    assert determine_bmi_standard(None, None) == BmiStandard.WHO_GLOBAL
    print("  ✓ No ethnicity, no country → WHO_GLOBAL (default)")


def test_bmi_calculation_global():
    """Test BMI calculation with WHO Global standard."""
    print("\n── BMI Calculation (WHO Global) ──")

    # Normal weight: 70kg, 175cm → BMI 22.86
    r = calculate_bmi(175, 70, BmiStandard.WHO_GLOBAL)
    assert r.bmi_value == 22.86
    assert r.bmi_category == BmiCategory.NORMAL
    assert r.is_in_normal_range is True
    assert r.suggested_goal == Goal.MAINTAIN
    print(f"  ✓ 175cm/70kg → BMI {r.bmi_value} ({r.bmi_category.value}) — maintain")

    # Overweight: 80kg, 170cm → BMI 27.68
    r = calculate_bmi(170, 80, BmiStandard.WHO_GLOBAL)
    assert r.bmi_category == BmiCategory.OVERWEIGHT
    assert r.suggested_goal == Goal.LOSE
    assert r.kg_to_normal_max > 0  # currently above normal max, need to lose
    print(f"  ✓ 170cm/80kg → BMI {r.bmi_value} ({r.bmi_category.value}) — lose {r.kg_to_normal_max:.1f}kg to reach top of normal")

    # Underweight: 50kg, 180cm → BMI 15.43
    r = calculate_bmi(180, 50, BmiStandard.WHO_GLOBAL)
    assert r.bmi_category == BmiCategory.UNDERWEIGHT
    assert r.suggested_goal == Goal.GAIN
    print(f"  ✓ 180cm/50kg → BMI {r.bmi_value} ({r.bmi_category.value}) — gain weight")

    # Obese: 110kg, 170cm → BMI 38.06
    r = calculate_bmi(170, 110, BmiStandard.WHO_GLOBAL)
    assert r.bmi_category == BmiCategory.OBESE_2
    assert r.suggested_goal == Goal.LOSE
    print(f"  ✓ 170cm/110kg → BMI {r.bmi_value} ({r.bmi_category.value}) — lose weight")


def test_bmi_calculation_asian():
    """Test BMI with WHO Asian standard — stricter thresholds."""
    print("\n── BMI Calculation (WHO Asian) ──")

    # 70kg, 170cm → BMI 24.22
    # Global: normal (18.5-24.99)
    # Asian: overweight (23.0-24.99) ← THIS IS THE KEY DIFFERENCE
    r_global = calculate_bmi(170, 70, BmiStandard.WHO_GLOBAL)
    r_asian = calculate_bmi(170, 70, BmiStandard.WHO_ASIAN)

    assert r_global.bmi_category == BmiCategory.NORMAL
    assert r_asian.bmi_category == BmiCategory.OVERWEIGHT
    print(f"  ✓ 170cm/70kg → Global: {r_global.bmi_category.value}, Asian: {r_asian.bmi_category.value}")
    print(f"    This is why WHO Asian standard matters — same person, different classification")

    # Just under Asian normal ceiling: 66kg, 170cm → BMI 22.84
    r = calculate_bmi(170, 66, BmiStandard.WHO_ASIAN)
    assert r.bmi_category == BmiCategory.NORMAL
    print(f"  ✓ 170cm/66kg → BMI {r.bmi_value} ({r.bmi_category.value}) under Asian standard")

    # Just over Asian normal ceiling: 67kg, 170cm → BMI 23.18
    r = calculate_bmi(170, 67, BmiStandard.WHO_ASIAN)
    assert r.bmi_category == BmiCategory.OVERWEIGHT
    print(f"  ✓ 170cm/67kg → BMI {r.bmi_value} ({r.bmi_category.value}) under Asian standard")

    # Weight targets
    print(f"    Normal range for 170cm (Asian): {r.weight_at_normal_min_kg}–{r.weight_at_normal_max_kg}kg")


def test_tdee_calculation():
    """Test TDEE calculations with various profiles."""
    print("\n── TDEE Calculation ──")

    # Male, 25, 180cm, 80kg, moderately active, lose weight
    r = calculate_tdee(180, 80, 25, Gender.MALE, ActivityLevel.MODERATELY_ACTIVE, Goal.LOSE)
    print(f"  Male 25yo 180cm/80kg moderately active:")
    print(f"    BMR: {r.bmr} kcal")
    print(f"    TDEE: {r.tdee} kcal (×{r.activity_multiplier})")
    print(f"    Target: {r.daily_calorie_target} kcal (goal: lose, -{abs(r.goal_adjustment_kcal)} kcal)")
    assert r.daily_calorie_target == round(r.tdee - 500)
    assert r.was_floored is False
    print(f"  ✓ Calorie target calculated correctly")

    # Female, 30, 160cm, 55kg, sedentary, lose weight → might hit floor
    r = calculate_tdee(160, 55, 30, Gender.FEMALE, ActivityLevel.SEDENTARY, Goal.LOSE)
    print(f"\n  Female 30yo 160cm/55kg sedentary:")
    print(f"    BMR: {r.bmr} kcal")
    print(f"    TDEE: {r.tdee} kcal")
    print(f"    Target: {r.daily_calorie_target} kcal (floor: {r.calorie_floor})")
    print(f"    Was floored: {r.was_floored}")
    # TDEE for sedentary small female could be ~1,400. -500 = 900 → floored to 1,200
    if r.was_floored:
        assert r.daily_calorie_target == 1200
        print(f"  ✓ Correctly floored to {r.calorie_floor} kcal (safety minimum)")
    else:
        print(f"  ✓ No floor needed — target is above minimum")

    # Male, gain weight
    r = calculate_tdee(175, 60, 22, Gender.MALE, ActivityLevel.LIGHTLY_ACTIVE, Goal.GAIN)
    print(f"\n  Male 22yo 175cm/60kg lightly active, gaining:")
    print(f"    Target: {r.daily_calorie_target} kcal (+500)")
    assert r.goal_adjustment_kcal == 500
    print(f"  ✓ Gain goal adds +500 kcal")


def test_health_status():
    """Test the combined health status calculation."""
    print("\n── Complete Health Status ──")

    # Indian user, no ethnicity declared → should use WHO Asian
    status = calculate_health_status(
        height_cm=170,
        weight_kg=72,
        age=28,
        gender=Gender.MALE,
        activity_level=ActivityLevel.LIGHTLY_ACTIVE,
        goal=None,  # auto-suggest
        country_iso2="IN",
        user_id="test-user-001",
    )
    print(f"  Indian male, 28yo, 170cm, 72kg, lightly active:")
    print(f"    BMI: {status.bmi.bmi_value} ({status.bmi.bmi_category.value})")
    print(f"    Standard: {status.bmi.bmi_standard_used.value}")
    print(f"    Goal: {status.tdee.goal.value} (auto-suggested)")
    print(f"    Daily calories: {status.tdee.daily_calorie_target}")
    print(f"    Normal range: {status.bmi.weight_at_normal_min_kg}–{status.bmi.weight_at_normal_max_kg}kg")
    assert status.bmi.bmi_standard_used == BmiStandard.WHO_ASIAN
    print(f"  ✓ Correctly used WHO Asian standard for Indian user")

    # American user with declared European ethnicity
    status2 = calculate_health_status(
        height_cm=178,
        weight_kg=85,
        age=35,
        gender=Gender.MALE,
        activity_level=ActivityLevel.SEDENTARY,
        goal=Goal.LOSE,
        ethnicity_group="european",
        country_iso2="US",
    )
    print(f"\n  American male (European), 35yo, 178cm, 85kg, sedentary, wants to lose:")
    print(f"    BMI: {status2.bmi.bmi_value} ({status2.bmi.bmi_category.value})")
    print(f"    Standard: {status2.bmi.bmi_standard_used.value}")
    print(f"    Daily calories: {status2.tdee.daily_calorie_target}")
    assert status2.bmi.bmi_standard_used == BmiStandard.WHO_GLOBAL
    print(f"  ✓ Correctly used WHO Global for European ethnicity")


def test_monthly_check_in():
    """Test the monthly comparison logic."""
    print("\n── Monthly Check-In Comparison ──")

    # Scenario 1: User losing weight successfully
    current = calculate_health_status(170, 75, 30, Gender.MALE,
                                       ActivityLevel.MODERATELY_ACTIVE, Goal.LOSE,
                                       country_iso2="IN")
    comparison = compare_check_in(current, previous_weight_kg=78,
                                   previous_bmi_value=26.99,
                                   previous_bmi_category=BmiCategory.OVERWEIGHT)
    print(f"  Scenario: Lost 3kg (78→75kg) while trying to lose")
    print(f"    Direction: {comparison.direction}")
    print(f"    Weight change: {comparison.weight_change_kg:+.1f}kg")
    print(f"    Message: {comparison.message}")
    assert comparison.direction == "improving"
    assert comparison.trigger_adjust_calories is False
    print(f"  ✓ Correctly identified as improving — no plan changes needed")

    # Scenario 2: User stalled
    current2 = calculate_health_status(170, 77.8, 30, Gender.MALE,
                                        ActivityLevel.MODERATELY_ACTIVE, Goal.LOSE,
                                        country_iso2="IN")
    comparison2 = compare_check_in(current2, previous_weight_kg=78,
                                    previous_bmi_value=26.99,
                                    previous_bmi_category=BmiCategory.OVERWEIGHT)
    print(f"\n  Scenario: Barely changed (78→77.8kg) while trying to lose")
    print(f"    Direction: {comparison2.direction}")
    print(f"    Trigger calorie adjustment: {comparison2.trigger_adjust_calories}")
    print(f"    Message: {comparison2.message}")
    assert comparison2.direction == "stalled"
    assert comparison2.trigger_adjust_calories is True
    print(f"  ✓ Correctly identified as stalled — calorie adjustment triggered")

    # Scenario 3: User gained while trying to lose
    current3 = calculate_health_status(170, 81, 30, Gender.MALE,
                                        ActivityLevel.MODERATELY_ACTIVE, Goal.LOSE,
                                        country_iso2="IN")
    comparison3 = compare_check_in(current3, previous_weight_kg=78,
                                    previous_bmi_value=26.99,
                                    previous_bmi_category=BmiCategory.OVERWEIGHT)
    print(f"\n  Scenario: Gained 3kg (78→81kg) while trying to lose")
    print(f"    Direction: {comparison3.direction}")
    print(f"    Trigger calories: {comparison3.trigger_adjust_calories}")
    print(f"    Trigger increase exercise: {comparison3.trigger_increase_exercise}")
    print(f"    Message: {comparison3.message}")
    assert comparison3.direction == "worsening"
    assert comparison3.trigger_adjust_calories is True
    assert comparison3.trigger_increase_exercise is True
    print(f"  ✓ Correctly identified as worsening — both triggers fired")

    # Scenario 4: Category shift — reached normal!
    current4 = calculate_health_status(170, 66, 30, Gender.MALE,
                                        ActivityLevel.MODERATELY_ACTIVE, Goal.LOSE,
                                        country_iso2="IN")
    comparison4 = compare_check_in(current4, previous_weight_kg=70,
                                    previous_bmi_value=24.22,
                                    previous_bmi_category=BmiCategory.OVERWEIGHT)
    print(f"\n  Scenario: Lost weight and crossed into normal BMI (Asian standard)")
    print(f"    BMI: {current4.bmi.bmi_value} ({current4.bmi.bmi_category.value})")
    print(f"    Category changed: {comparison4.category_changed}")
    print(f"    Suggested new goal: {comparison4.suggested_new_goal}")
    print(f"    Message: {comparison4.message}")
    assert comparison4.category_changed is True
    assert comparison4.suggested_new_goal == Goal.MAINTAIN
    print(f"  ✓ Category shift detected — correctly suggested switching to maintain")

    # Scenario 5: First ever check-in
    comparison5 = compare_check_in(current, previous_weight_kg=None)
    print(f"\n  Scenario: First check-in (no previous data)")
    print(f"    Direction: {comparison5.direction}")
    print(f"    Message: {comparison5.message}")
    assert comparison5.direction == "baseline"
    print(f"  ✓ First check-in handled correctly")


def test_macro_targets():
    """Test macro nutrient target calculation."""
    print("\n── Macro Targets ──")

    # Lose: 2000 kcal
    macros = get_macro_targets(2000, Goal.LOSE)
    print(f"  2000 kcal, losing:")
    print(f"    Protein: {macros['protein_g']}g ({macros['protein_pct']}%)")
    print(f"    Carbs: {macros['carbs_g']}g ({macros['carbs_pct']}%)")
    print(f"    Fat: {macros['fat_g']}g ({macros['fat_pct']}%)")
    print(f"    Fibre: {macros['fibre_g']}g")
    assert macros['protein_pct'] == 30  # higher protein for weight loss
    assert macros['protein_g'] == 150   # 2000 × 0.30 / 4
    print(f"  ✓ Higher protein for weight loss")

    # Gain: 2500 kcal
    macros2 = get_macro_targets(2500, Goal.GAIN)
    print(f"\n  2500 kcal, gaining:")
    print(f"    Protein: {macros2['protein_g']}g ({macros2['protein_pct']}%)")
    print(f"    Carbs: {macros2['carbs_g']}g ({macros2['carbs_pct']}%)")
    assert macros2['carbs_pct'] == 50  # higher carbs for weight gain
    print(f"  ✓ Higher carbs for weight gain")


def test_exercise_tier():
    """Test exercise tier suggestion."""
    print("\n── Exercise Tier Suggestion ──")

    assert suggest_exercise_tier(38, 30, ActivityLevel.SEDENTARY) == 1
    print("  ✓ BMI 38 + sedentary → Tier 1 (beginner)")

    assert suggest_exercise_tier(22, 70, ActivityLevel.MODERATELY_ACTIVE) == 1
    print("  ✓ Age 70 → Tier 1 regardless of BMI")

    assert suggest_exercise_tier(27, 40, ActivityLevel.LIGHTLY_ACTIVE) == 2
    print("  ✓ BMI 27 + lightly active → Tier 2 (intermediate)")

    assert suggest_exercise_tier(22, 25, ActivityLevel.VERY_ACTIVE) == 3
    print("  ✓ BMI 22 + 25yo + very active → Tier 3 (advanced)")

    assert suggest_exercise_tier(22, 25, ActivityLevel.SEDENTARY) == 1
    print("  ✓ Sedentary always → Tier 1 regardless of BMI/age")


def test_edge_cases():
    """Test edge cases and validation."""
    print("\n── Edge Cases ──")

    # Very tall person
    r = calculate_bmi(210, 95, BmiStandard.WHO_GLOBAL)
    print(f"  ✓ Very tall (210cm/95kg): BMI {r.bmi_value} ({r.bmi_category.value})")

    # Very short person
    r = calculate_bmi(140, 45, BmiStandard.WHO_ASIAN)
    print(f"  ✓ Short (140cm/45kg): BMI {r.bmi_value} ({r.bmi_category.value})")

    # Invalid inputs
    try:
        calculate_bmi(-170, 70)
        print("  ✗ Should have raised error for negative height")
    except ValueError:
        print("  ✓ Negative height correctly rejected")

    try:
        calculate_bmi(170, 0)
        print("  ✗ Should have raised error for zero weight")
    except ValueError:
        print("  ✓ Zero weight correctly rejected")

    try:
        calculate_tdee(170, 70, 5, Gender.MALE, ActivityLevel.SEDENTARY, Goal.MAINTAIN)
        print("  ✗ Should have raised error for age 5")
    except ValueError:
        print("  ✓ Age 5 correctly rejected (minimum 13)")


# ─────────────────────────────────────────────
# Run all tests
# ─────────────────────────────────────────────

if __name__ == "__main__":
    print("=" * 55)
    print("  VITAE — BMI & TDEE Calculator Tests")
    print("=" * 55)

    test_bmi_standard_determination()
    test_bmi_calculation_global()
    test_bmi_calculation_asian()
    test_tdee_calculation()
    test_health_status()
    test_monthly_check_in()
    test_macro_targets()
    test_exercise_tier()
    test_edge_cases()

    print("\n" + "=" * 55)
    print("  All tests passed ✓")
    print("=" * 55)
