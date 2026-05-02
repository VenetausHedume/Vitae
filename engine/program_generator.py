"""
VITAE - Integrated Weekly Program Generator
=============================================
Generates a 7-day program combining meals + exercises, goal-aware.

Flow:
  1. Analyze user health (BMI, target BMI, recommended goal)
  2. Calculate daily calorie target via existing health_calculator
  3. Generate 7-day exercise plan (goal-driven: bulk/cut/maintain differ)
  4. Generate 7-day meal plan (uses recommendation engine with cultural fit)
  5. Combine into daily schedules with proper timing
  6. Return complete WeeklyProgram with progress estimates

Key principles:
  - Diet-alone is never the answer; exercise is integrated from day 1
  - Goal shifts automatically when BMI reaches target range
  - Cultural preferences honored throughout the week
  - No recipe repeats across 7 days
  - Exercise variety: don't work same muscle groups back-to-back
  - Safe for medical conditions and equipment limitations
"""
import os
import requests
from dataclasses import dataclass, field
from typing import Optional
from enum import Enum
from copy import deepcopy

from dotenv import load_dotenv

from engine.health_calculator import (
    calculate_bmi, calculate_tdee,
    Gender, ActivityLevel, Goal, BmiStandard,
    BmiResult, TdeeResult,
)
from engine.recommendation import (
    UserContext, recommend_meals, RecommendationResult, ScoredRecipe,
)
from engine.cuisine_mapping import get_cuisine_group

load_dotenv()
SUPABASE_URL = os.getenv("SUPABASE_URL")
SERVICE_KEY = os.getenv("SUPABASE_SERVICE_KEY")
HEADERS = {
    "apikey": SERVICE_KEY,
    "Authorization": f"Bearer {SERVICE_KEY}",
    "Content-Type": "application/json",
}


# ==================================================================
# DATACLASSES
# ==================================================================

class ProgramGoal(Enum):
    """High-level program goal based on BMI vs target."""
    BULK = "bulk"                 # BMI below healthy range
    MAINTAIN = "maintain"         # BMI in healthy range
    CUT = "cut"                   # BMI above healthy, moderate
    CUT_AGGRESSIVE = "cut_aggr"   # BMI in obese range


@dataclass
class HealthAnalysis:
    """Result of analyzing user's current health state."""
    current_bmi: float
    current_status: str           # "underweight", "healthy", "overweight", "obese"
    target_bmi: float             # the BMI we're aiming for
    target_weight_kg: float       # derived from target BMI and height
    weight_to_change_kg: float    # positive = need to gain, negative = lose
    program_goal: ProgramGoal
    bmi_standard: BmiStandard
    estimated_weeks_to_target: int
    tdee: float                   # maintenance calories
    daily_calorie_target: int     # adjusted for goal
    calorie_floor_applied: bool   # did we hit safety floor?


@dataclass
class Exercise:
    """A single exercise pulled from the DB."""
    id: int
    name: str
    category_id: int
    muscle_groups: list
    movement_pattern: str
    difficulty: str
    met_value: float
    duration_type: str            # "duration_seconds" or "reps"
    default_value: int
    rest_seconds: int
    suitable_for_obese: bool
    suitable_for_elderly: bool


@dataclass
class Workout:
    """A full workout session = warmup + main exercises + cooldown."""
    name: str                     # e.g. "Full Body Strength"
    day_type: str                 # "strength", "cardio", "active_recovery", "rest"
    exercises: list               # list of Exercise
    estimated_duration_mins: int
    estimated_calories_burned: int
    focus_muscles: list           # primary muscle groups worked


@dataclass
class DailySchedule:
    """One day of the program."""
    day_number: int               # 1-7 (Mon-Sun)
    day_name: str
    breakfast: Optional[ScoredRecipe]
    lunch: Optional[ScoredRecipe]
    dinner: Optional[ScoredRecipe]
    workout: Optional[Workout]
    total_calories_in: int
    total_calories_burned: int    # from workout
    net_calories: int             # in - burned
    notes: list = field(default_factory=list)


@dataclass
class WeeklyProgram:
    """Complete 7-day program output."""
    health_analysis: HealthAnalysis
    daily_schedules: list         # 7 DailySchedule objects
    total_week_calories: int
    total_week_burn: int
    workouts_count: int
    unique_recipes_count: int
    unique_cuisines_used: list
    warnings: list = field(default_factory=list)


# ==================================================================
# HEALTH ANALYSIS
# ==================================================================

def _should_use_asian_standard(country_iso2: str, ethnicity: Optional[str]) -> bool:
    """Determine whether to use WHO Asian BMI thresholds."""
    if ethnicity:
        asian_ethnicities = ["south_asian", "east_asian", "southeast_asian", "asian"]
        if ethnicity.lower() in asian_ethnicities:
            return True
    # Country-based fallback
    asian_countries = {"IN", "PK", "BD", "LK", "NP", "BT", "CN", "JP", "KR",
                       "TW", "HK", "TH", "VN", "PH", "ID", "MY", "SG", "MM",
                       "KH", "LA", "MN"}
    return country_iso2 and country_iso2.upper() in asian_countries


def analyze_user_health(
    weight_kg: float,
    height_cm: float,
    age: int,
    sex: Gender,
    activity_level: ActivityLevel,
    country_iso2: str = "",
    ethnicity: Optional[str] = None,
) -> HealthAnalysis:
    """
    Analyze user's current state and determine what program they need.

    Returns HealthAnalysis with:
      - current BMI + status
      - target BMI (mid-healthy range)
      - recommended program goal
      - daily calorie target with floors applied
      - time estimate to reach target
    """
    # Step 1: Pick BMI standard
    use_asian = _should_use_asian_standard(country_iso2, ethnicity)
    bmi_std = BmiStandard.WHO_ASIAN if use_asian else BmiStandard.WHO_GLOBAL

    # Step 2: Current BMI
    bmi_result = calculate_bmi(height_cm, weight_kg, standard=bmi_std)
    current_bmi = bmi_result.bmi_value
    current_status = bmi_result.bmi_category.lower()

    # Step 3: Set target BMI based on standard
    # Aim for the MIDDLE of healthy range (less stress than just barely in)
    if bmi_std == BmiStandard.WHO_ASIAN:
        # Healthy range 18.5-22.9, mid = 20.7
        target_bmi = 20.7
    else:
        # Healthy range 18.5-24.9, mid = 21.7
        target_bmi = 21.7

    # Step 4: Calculate target weight
    height_m = height_cm / 100.0
    target_weight_kg = round(target_bmi * (height_m ** 2), 1)
    weight_to_change = round(target_weight_kg - weight_kg, 1)

    # Step 5: Determine program goal using BMI category enum
    from engine.health_calculator import BmiCategory
    cat = bmi_result.bmi_category
    if cat == BmiCategory.UNDERWEIGHT:
        program_goal = ProgramGoal.BULK
        goal_enum = Goal.GAIN
    elif cat in (BmiCategory.OBESE_1, BmiCategory.OBESE_2):
        program_goal = ProgramGoal.CUT_AGGRESSIVE
        goal_enum = Goal.LOSE
    elif cat == BmiCategory.OVERWEIGHT:
        program_goal = ProgramGoal.CUT
        goal_enum = Goal.LOSE
    else:
        program_goal = ProgramGoal.MAINTAIN
        goal_enum = Goal.MAINTAIN

    # Step 6: Calculate TDEE and calorie target
    tdee_result = calculate_tdee(
        height_cm=height_cm,
        weight_kg=weight_kg,
        age=age,
        gender=sex,
        activity_level=activity_level,
        goal=goal_enum,
    )

    # Step 7: Estimate weeks to target
    # Rate depends on goal aggressiveness
    if program_goal == ProgramGoal.CUT_AGGRESSIVE:
        rate_per_week = 0.7  # kg/week - aggressive but safe
    elif program_goal == ProgramGoal.CUT:
        rate_per_week = 0.4
    elif program_goal == ProgramGoal.BULK:
        rate_per_week = 0.3
    else:
        rate_per_week = 0

    if rate_per_week > 0 and abs(weight_to_change) > 0:
        weeks = int(abs(weight_to_change) / rate_per_week)
    else:
        weeks = 0

    return HealthAnalysis(
        current_bmi=round(current_bmi, 1),
        current_status=current_status,
        target_bmi=target_bmi,
        target_weight_kg=target_weight_kg,
        weight_to_change_kg=weight_to_change,
        program_goal=program_goal,
        bmi_standard=bmi_std,
        estimated_weeks_to_target=weeks,
        tdee=round(tdee_result.tdee, 0),
        daily_calorie_target=tdee_result.daily_calorie_target,
        calorie_floor_applied=tdee_result.was_floored,
    )


# ==================================================================
# EXERCISE PLANNING
# ==================================================================

def _fetch_exercises(
    allow_obese_only: bool = False,
    exclude_difficulty: list = None,
) -> list:
    """Fetch exercises from DB, filtered by safety criteria."""
    url = f"{SUPABASE_URL}/rest/v1/exercises?is_active=eq.true&select=*"
    if allow_obese_only:
        url += "&suitable_for_obese=eq.true"
    r = requests.get(url, headers=HEADERS, timeout=15)
    data = r.json() if isinstance(r.json(), list) else []
    exercises = []
    for row in data:
        diff = row.get("difficulty", "easy")
        if exclude_difficulty and diff in exclude_difficulty:
            continue
        exercises.append(Exercise(
            id=row["id"],
            name=row["name"],
            category_id=row.get("category_id", 0),
            muscle_groups=row.get("muscle_groups") or [],
            movement_pattern=row.get("movement_pattern", ""),
            difficulty=diff,
            met_value=float(row.get("met_value", 3.0)),
            duration_type=row.get("duration_type", "reps"),
            default_value=int(row.get("default_value", 10)),
            rest_seconds=int(row.get("rest_seconds", 30)),
            suitable_for_obese=bool(row.get("suitable_for_obese", False)),
            suitable_for_elderly=bool(row.get("suitable_for_elderly", False)),
        ))
    return exercises


def _build_workout(
    day_type: str,
    exercises_pool: list,
    avoid_muscles: set,
    weight_kg: float,
    target_duration_mins: int = 35,
    rotation_offset: int = 0,
) -> Workout:
    """
    Build a workout from the pool, avoiding recently-worked muscles.
    Selects exercises by movement pattern for balanced coverage.
    """
    selected = []
    muscles_hit = set()

    if day_type == "strength":
        # Pick exercises covering: push, pull, squat/hinge, core
        desired_patterns = ["push", "pull", "squat", "hinge", "core"]
    elif day_type == "cardio":
        desired_patterns = ["cardio_low", "cardio_medium", "cardio_high"]
    else:  # active_recovery
        desired_patterns = ["stretch", "balance", "cardio_low"]

    for pattern in desired_patterns:
        candidates = [
            e for e in exercises_pool
            if e.movement_pattern == pattern
            and not (set(e.muscle_groups) & avoid_muscles)
        ]
        if not candidates:
            # Fall back to any exercise of this pattern (even if overlapping)
            candidates = [e for e in exercises_pool if e.movement_pattern == pattern]
        if candidates:
            # Rotate selection so different days pick different exercises
            pick_idx = rotation_offset % len(candidates)
            ex = candidates[pick_idx]
            selected.append(ex)
            muscles_hit.update(ex.muscle_groups)

    # Estimate total duration and calories
    # Each exercise ~5 min (including rest, 2-3 sets). Add 5 min warmup + 5 min cooldown.
    per_exercise_mins = 5
    total_duration = 10 + len(selected) * per_exercise_mins

    # Calorie burn: sum of (MET * weight_kg * duration_hrs) per exercise
    # Simplified: weighted average MET * weight * total_hours
    if selected:
        avg_met = sum(e.met_value for e in selected) / len(selected)
    else:
        avg_met = 3.5
    hours = total_duration / 60.0
    kcal_burned = int(avg_met * weight_kg * hours)

    # Adjust to target duration
    total_duration = min(max(total_duration, 20), target_duration_mins + 10)

    name_map = {
        "strength": "Full Body Strength",
        "cardio": "Cardio Session",
        "active_recovery": "Active Recovery",
    }

    return Workout(
        name=name_map.get(day_type, "Workout"),
        day_type=day_type,
        exercises=selected,
        estimated_duration_mins=total_duration,
        estimated_calories_burned=kcal_burned,
        focus_muscles=list(muscles_hit)[:5],
    )


def generate_exercise_plan(
    health: HealthAnalysis,
    weight_kg: float,
    has_injuries: bool = False,
    age: int = 30,
) -> list:
    """
    Generate 7-day exercise plan based on program goal.

    Returns list of 7 Workout objects (or None for rest days).

    Structure by goal:
      BULK: 5 strength, 2 rest
      CUT: 3 strength, 2 cardio, 1 active_recovery, 1 rest
      CUT_AGGRESSIVE: 3 strength, 3 cardio, 1 rest
      MAINTAIN: 2 strength, 2 cardio, 1 active_recovery, 2 rest
    """
    # Choose exercise safety profile
    is_obese = health.current_status == "obese"
    is_elderly = age >= 60

    exclude = []
    if is_obese or is_elderly or has_injuries:
        exclude = ["hard"]

    pool = _fetch_exercises(
        allow_obese_only=is_obese,
        exclude_difficulty=exclude,
    )

    # Define weekly pattern based on goal
    if health.program_goal == ProgramGoal.BULK:
        pattern = ["strength", "strength", "rest", "strength", "strength", "rest", "strength"]
    elif health.program_goal == ProgramGoal.CUT:
        pattern = ["strength", "cardio", "strength", "active_recovery", "strength", "cardio", "rest"]
    elif health.program_goal == ProgramGoal.CUT_AGGRESSIVE:
        pattern = ["strength", "cardio", "strength", "cardio", "strength", "cardio", "rest"]
    else:  # MAINTAIN
        pattern = ["strength", "cardio", "rest", "strength", "active_recovery", "cardio", "rest"]

    # Track muscles worked in last 2 days to avoid overtraining
    muscle_history = []  # list of sets, one per day
    workouts = []

    for day_idx, day_type in enumerate(pattern):
        if day_type == "rest":
            workouts.append(None)
            muscle_history.append(set())
            continue

        # Avoid muscles worked in last day (for strength only)
        avoid = set()
        if day_type == "strength" and muscle_history:
            if muscle_history[-1]:
                avoid = muscle_history[-1]

        workout = _build_workout(
            day_type=day_type,
            exercises_pool=pool,
            avoid_muscles=avoid,
            weight_kg=weight_kg,
            rotation_offset=day_idx,
        )
        workouts.append(workout)
        muscle_history.append(set(workout.focus_muscles))

    return workouts


# ==================================================================
# MEAL PLANNING
# ==================================================================

# Meal calorie distribution (must sum to 1.0)
MEAL_RATIOS = {
    "breakfast": 0.25,
    "lunch":     0.375,
    "dinner":    0.375,
}


def _pick_meal(
    user: UserContext,
    meal_type: str,
    daily_target_cal: int,
    used_recipe_ids: set,
    exercise_bonus_cal: int = 0,
) -> Optional[ScoredRecipe]:
    """
    Pick a meal for a slot. Uses recommend_meals, filters out used recipes,
    picks best-fit by calorie target.
    """
    # Calculate this meal's calorie target
    slot_ratio = MEAL_RATIOS.get(meal_type, 0.33)
    meal_target_cal = int(daily_target_cal * slot_ratio) + int(exercise_bonus_cal * slot_ratio)

    # Temporarily set user's target to influence scoring
    # Engine scores against daily_calorie_target/3 for per-meal, so set daily = meal * 3
    original_target = user.daily_calorie_target
    user.daily_calorie_target = daily_target_cal  # pass full daily target; engine divides by 3

    try:
        result = recommend_meals(user=user, meal_type=meal_type, count=50, debug=False)
    finally:
        user.daily_calorie_target = original_target

    if not result.recipes:
        return None

    # Filter out already-used recipes
    candidates = [r for r in result.recipes if r.recipe.id not in used_recipe_ids]

    if not candidates:
        # Progressive relaxation: allow repeats if no new options
        candidates = result.recipes

    # Score by composite (already ranked) but weight calorie-fit heavily
    # Expand search to top 30 candidates for better calorie matching
    pool = candidates[:30]

    def meal_fitness(sr):
        """Combined score: 60% composite + 40% calorie proximity."""
        if sr.recipe.calories_per_serving is None or sr.recipe.calories_per_serving <= 0:
            return -9999
        cal_diff_pct = abs(sr.recipe.calories_per_serving - meal_target_cal) / max(meal_target_cal, 1)
        cal_score = max(0, 100 - cal_diff_pct * 100)
        return sr.composite_score * 0.6 + cal_score * 0.4

    pool.sort(key=meal_fitness, reverse=True)
    return pool[0] if pool else None


def generate_meal_plan(
    user: UserContext,
    health: HealthAnalysis,
    exercise_plan: list,
) -> list:
    """
    Generate 7-day meal plan.

    Each day gets breakfast + lunch + dinner, chosen to:
      - Hit daily calorie target
      - Avoid repeating recipes across the week
      - Maintain cultural variety via recent_cuisines tracking
      - Add small cal buffer on workout days (for bulk/maintain only)
    """
    meal_plans = []  # list of dicts {breakfast, lunch, dinner}
    used_ids = set()

    # Make a working copy of user context; we'll mutate recent_cuisines
    work_user = deepcopy(user)
    if not work_user.recent_cuisines:
        work_user.recent_cuisines = []

    for day_idx in range(7):
        workout = exercise_plan[day_idx]
        workout_burn = workout.estimated_calories_burned if workout else 0

        # For bulk goal, eat more on workout days; for cut, keep same (bigger deficit)
        if health.program_goal == ProgramGoal.BULK:
            bonus = workout_burn  # eat back the burn, surplus preserved
        elif health.program_goal == ProgramGoal.MAINTAIN:
            bonus = workout_burn // 2  # partial refeed
        else:  # CUT or CUT_AGGRESSIVE
            bonus = 0  # let the burn create additional deficit

        daily_target = health.daily_calorie_target + bonus

        day_meals = {}
        for meal_type in ["breakfast", "lunch", "dinner"]:
            picked = _pick_meal(
                user=work_user,
                meal_type=meal_type,
                daily_target_cal=daily_target,
                used_recipe_ids=used_ids,
            )
            day_meals[meal_type] = picked
            if picked:
                used_ids.add(picked.recipe.id)
                # Track cuisine for variety
                cg = get_cuisine_group(picked.recipe.cuisine_type)
                if cg:
                    work_user.recent_cuisines.append(cg)

        meal_plans.append(day_meals)

    return meal_plans


# ==================================================================
# DAILY SCHEDULE ASSEMBLY
# ==================================================================

DAY_NAMES = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]


def combine_into_schedule(
    meal_plan: list,
    exercise_plan: list,
) -> list:
    """Combine meal + exercise into 7 DailySchedule objects."""
    schedules = []
    for day_idx in range(7):
        meals = meal_plan[day_idx]
        workout = exercise_plan[day_idx]

        b = meals.get("breakfast")
        l = meals.get("lunch")
        d = meals.get("dinner")

        cal_in = 0
        for m in [b, l, d]:
            if m and m.recipe.calories_per_serving:
                cal_in += int(m.recipe.calories_per_serving)

        cal_burn = workout.estimated_calories_burned if workout else 0
        notes = []
        if not b: notes.append("No suitable breakfast found")
        if not l: notes.append("No suitable lunch found")
        if not d: notes.append("No suitable dinner found")

        schedules.append(DailySchedule(
            day_number=day_idx + 1,
            day_name=DAY_NAMES[day_idx],
            breakfast=b,
            lunch=l,
            dinner=d,
            workout=workout,
            total_calories_in=cal_in,
            total_calories_burned=cal_burn,
            net_calories=cal_in - cal_burn,
            notes=notes,
        ))
    return schedules


# ==================================================================
# MAIN ENTRY POINT
# ==================================================================

def generate_weekly_program(
    user: UserContext,
    weight_kg: float,
    height_cm: float,
    age: int,
    sex: Gender,
    activity_level: ActivityLevel,
    ethnicity: Optional[str] = None,
    has_injuries: bool = False,
) -> WeeklyProgram:
    """
    Main entry point. Generates complete 7-day program.

    Returns WeeklyProgram with:
      - Health analysis (current state + goals)
      - 7 DailySchedule objects (meals + workouts per day)
      - Week totals and variety stats
    """
    # Step 1: Analyze health
    health = analyze_user_health(
        weight_kg=weight_kg,
        height_cm=height_cm,
        age=age,
        sex=sex,
        activity_level=activity_level,
        country_iso2=user.country_iso2,
        ethnicity=ethnicity,
    )

    # Step 2: Update user's daily_calorie_target to match analysis
    user.daily_calorie_target = health.daily_calorie_target

    # Step 3: Generate exercise plan
    exercise_plan = generate_exercise_plan(
        health=health,
        weight_kg=weight_kg,
        has_injuries=has_injuries,
        age=age,
    )

    # Step 4: Generate meal plan (knows about exercise burns)
    meal_plan = generate_meal_plan(
        user=user,
        health=health,
        exercise_plan=exercise_plan,
    )

    # Step 5: Combine into daily schedules
    schedules = combine_into_schedule(meal_plan, exercise_plan)

    # Step 6: Calculate week totals
    total_cal_in = sum(s.total_calories_in for s in schedules)
    total_burn = sum(s.total_calories_burned for s in schedules)
    workouts_count = sum(1 for s in schedules if s.workout is not None)

    unique_recipes = set()
    cuisines = set()
    for s in schedules:
        for m in [s.breakfast, s.lunch, s.dinner]:
            if m:
                unique_recipes.add(m.recipe.id)
                cg = get_cuisine_group(m.recipe.cuisine_type)
                if cg:
                    cuisines.add(cg)

    warnings = []
    if health.calorie_floor_applied:
        warnings.append(f"Calorie floor applied - target was very low for safety")
    if health.program_goal == ProgramGoal.CUT_AGGRESSIVE:
        warnings.append("Aggressive cut - please consult a healthcare professional")
    missing_meals = sum(len(s.notes) for s in schedules)
    if missing_meals > 3:
        warnings.append(f"{missing_meals} meal slots could not be filled - expand dietary prefs or equipment")

    return WeeklyProgram(
        health_analysis=health,
        daily_schedules=schedules,
        total_week_calories=total_cal_in,
        total_week_burn=total_burn,
        workouts_count=workouts_count,
        unique_recipes_count=len(unique_recipes),
        unique_cuisines_used=sorted(cuisines),
        warnings=warnings,
    )
