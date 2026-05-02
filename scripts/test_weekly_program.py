"""Test: Generate a full weekly program for an overweight Indian user."""
import sys
sys.path.insert(0, '.')
from engine.program_generator import generate_weekly_program, Gender, ActivityLevel
from engine.recommendation import UserContext, CityTier

# Indian male, 28 years, 85kg, 170cm (BMI ~29.4, overweight by Asian standard)
user = UserContext(
    user_id="test-overweight-indian",
    country_id=1, country_iso2="IN",
    city_tier=CityTier.METRO,
    daily_calorie_target=2000,  # will be overridden by health analysis
    daily_budget_local=None, daily_budget_usd=None,
    currency_code="INR", ppp_factor=24.13,
    dietary_restrictions=[],
    eats_beef=False, eats_pork=False, eats_chicken=True,
    eats_mutton=True, eats_seafood=True, eats_eggs=True,
    allergens=[], medical_conditions=[],
    equipment=["GAS_STOVE", "OVEN"],
)

print("Generating weekly program...")
program = generate_weekly_program(
    user=user,
    weight_kg=85, height_cm=170, age=28,
    sex=Gender.MALE,
    activity_level=ActivityLevel.LIGHTLY_ACTIVE,
    ethnicity="south_asian",
)

# Print results
h = program.health_analysis
print(f"\n{'='*65}")
print(f"  VITAE WEEKLY PROGRAM")
print(f"{'='*65}")
print(f"  Current BMI:    {h.current_bmi} ({h.current_status}) [{h.bmi_standard.value}]")
print(f"  Target BMI:     {h.target_bmi}")
print(f"  Target weight:  {h.target_weight_kg} kg (need to change {h.weight_to_change_kg:+.1f} kg)")
print(f"  Goal:           {h.program_goal.value}")
print(f"  TDEE:           {h.tdee:.0f} kcal")
print(f"  Daily target:   {h.daily_calorie_target} kcal")
print(f"  Calorie floor:  {'YES' if h.calorie_floor_applied else 'No'}")
print(f"  Est. weeks:     {h.estimated_weeks_to_target} weeks to target")

for day in program.daily_schedules:
    print(f"\n  {'-'*60}")
    print(f"  {day.day_name.upper()} (Day {day.day_number})")
    print(f"  {'-'*60}")

    for slot, label in [(day.breakfast, "Breakfast"), (day.lunch, "Lunch"), (day.dinner, "Dinner")]:
        if slot:
            cal = int(slot.recipe.calories_per_serving or 0)
            cuisine = slot.cuisine_group or slot.recipe.cuisine_type
            print(f"    {label:<12} {slot.recipe.name[:40]:<42} {cal:>4} kcal  [{cuisine}]")
        else:
            print(f"    {label:<12} -- no suitable meal found --")

    if day.workout:
        w = day.workout
        ex_names = ", ".join(e.name for e in w.exercises[:4])
        print(f"    Workout:     {w.name} ({w.estimated_duration_mins} min, ~{w.estimated_calories_burned} kcal burn)")
        print(f"                 Exercises: {ex_names}")
    else:
        print(f"    Workout:     REST DAY")

    print(f"    Daily total: {day.total_calories_in} kcal in | {day.total_calories_burned} kcal burn | net {day.net_calories} kcal")

print(f"\n{'='*65}")
print(f"  WEEKLY SUMMARY")
print(f"{'='*65}")
print(f"  Total calories eaten:   {program.total_week_calories}")
print(f"  Total exercise burn:    {program.total_week_burn}")
print(f"  Workouts completed:     {program.workouts_count}/7 days")
print(f"  Unique recipes:         {program.unique_recipes_count}")
print(f"  Cuisines represented:   {', '.join(program.unique_cuisines_used)}")
if program.warnings:
    print(f"\n  WARNINGS:")
    for w in program.warnings:
        print(f"    - {w}")
