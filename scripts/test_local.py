import sys
sys.path.insert(0, '.')
from engine.health_calculator import calculate_bmi, calculate_tdee, BmiStandard, Gender, ActivityLevel, Goal
from engine.recommendation import UserContext, CityTier, recommend_meals
from engine.program_generator import generate_weekly_program, Gender as PGender, ActivityLevel as PAL

print("=" * 50)
print("TEST 1: BMI Calculator")
print("=" * 50)
bmi = calculate_bmi(170, 85, BmiStandard.WHO_ASIAN)
print(f"  BMI: {bmi.bmi_value}")
print(f"  Category: {bmi.bmi_category}")
print(f"  Suggested goal: {bmi.suggested_goal}")

print("\n" + "=" * 50)
print("TEST 2: TDEE Calculator")
print("=" * 50)
tdee = calculate_tdee(170, 85, 28, Gender.MALE, ActivityLevel.LIGHTLY_ACTIVE, Goal.LOSE)
print(f"  BMR: {tdee.bmr:.0f} kcal")
print(f"  TDEE: {tdee.tdee:.0f} kcal")
print(f"  Daily target: {tdee.daily_calorie_target} kcal")

print("\n" + "=" * 50)
print("TEST 3: Meal Recommendation")
print("=" * 50)
user = UserContext(
    user_id="test", country_id=1, country_iso2="IN",
    city_tier=CityTier.METRO, daily_calorie_target=1800,
    daily_budget_local=300, daily_budget_usd=12.0,
    currency_code="INR", ppp_factor=24.13,
    dietary_restrictions=[], eats_beef=False, eats_pork=False,
    eats_chicken=True, eats_mutton=True, eats_seafood=True, eats_eggs=True,
    allergens=[], medical_conditions=[], equipment=["GAS_STOVE"]
)
result = recommend_meals(user=user, meal_type="breakfast", count=5, debug=True)
print(f"  Top recommendations:")
for i, r in enumerate(result.recipes, 1):
    print(f"  {i}. {r.recipe.name[:40]} | cultural={r.cultural_score} | composite={r.composite_score}")

print("\n" + "=" * 50)
print("TEST 4: Weekly Program Generator")
print("=" * 50)
program = generate_weekly_program(
    user=user, weight_kg=85, height_cm=170, age=28,
    sex=PGender.MALE, activity_level=PAL.LIGHTLY_ACTIVE,
    ethnicity="south_asian"
)
print(f"  Goal: {program.health_analysis.program_goal}")
print(f"  Daily calories: {program.health_analysis.daily_calorie_target}")
print(f"  Workouts/week: {program.workouts_count}")
print(f"  Unique recipes: {program.unique_recipes_count}")
for day in program.daily_schedules[:2]:
    print(f"\n  {day.day_name}:")
    if day.breakfast: print(f"    Breakfast: {day.breakfast.recipe.name[:40]}")
    if day.lunch: print(f"    Lunch: {day.lunch.recipe.name[:40]}")
    if day.dinner: print(f"    Dinner: {day.dinner.recipe.name[:40]}")
    if day.workout: print(f"    Workout: {day.workout.name}")

print("\nAll tests done!")
