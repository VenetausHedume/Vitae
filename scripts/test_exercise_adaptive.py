import sys
sys.path.insert(0, '.')
from engine.exercise_adaptive import (
    find_exercise_substitutes,
    generate_progression_plan,
    simulate_progression,
    FitnessLevel,
)

print("=" * 65)
print("  TEST 1: Substitute for Burpee (obese user can't do it)")
print("=" * 65)
# Burpee is hard, high-impact. Obese user needs safer alternative.
# Need to find burpee's ID first
from engine.exercise_adaptive import _fetch_all_exercises
exercises = _fetch_all_exercises()
burpee = next((e for e in exercises if "burpee" in e.name.lower()), None)
if burpee:
    print(f"  Burpee: id={burpee.id}, muscles={burpee.muscle_groups}, MET={burpee.met_value}")
    subs = find_exercise_substitutes(
        blocked_exercise_id=burpee.id,
        is_obese=True,
        max_difficulty="medium",
        count=5,
        debug=True,
    )

print("\n" + "=" * 65)
print("  TEST 2: Substitute for Running (knee injury)")
print("=" * 65)
running = next((e for e in exercises if "interval running" in e.name.lower()), None)
if running:
    print(f"  Running: id={running.id}, muscles={running.muscle_groups}, MET={running.met_value}")
    subs2 = find_exercise_substitutes(
        blocked_exercise_id=running.id,
        is_obese=False,
        max_difficulty="medium",
        count=5,
        debug=True,
    )

print("\n" + "=" * 65)
print("  TEST 3: Adaptive Progression - Obese to Healthy (36 weeks)")
print("=" * 65)
plans = simulate_progression(
    start_bmi=32.0,
    target_bmi=22.0,
    weeks=36,
    goal="cut",
    activity_level="lightly_active",
    debug=True,
)
print(f"\n  Summary over {len(plans)} weeks:")
print(f"  {'Week':<6} {'BMI':<6} {'Level':<15} {'Difficulty':<12} {'Workouts':<10} {'Duration'}")
for i, p in enumerate(plans):
    if i % 6 == 0 or i == len(plans)-1:  # show every 6th week
        bmi = 32.0 + (22.0 - 32.0) / 36 * i
        print(f"  {p.current_week:<6} {bmi:<6.1f} {p.fitness_level.value:<15} {p.max_difficulty:<12} {p.workout_days_per_week:<10} {p.target_duration_mins} min")
