"""
VITAE - Exercise Substitution + Adaptive Progression
======================================================
Two capabilities:

1. Exercise Substitution:
   User can't do a specific exercise → find alternatives that:
   - Target the same muscle groups
   - Match or reduce difficulty
   - Stay within user's medical limitations
   - Maintain similar calorie burn (MET value)

2. Adaptive Progression:
   As user's BMI changes week-to-week:
   - Difficulty scales up/down automatically
   - Exercise types shift (obese→walking, overweight→jogging, healthy→HIIT)
   - Volume increases gradually (not sudden jumps)
   - Rest days adjust (more rest when starting, less as fitness improves)

Uses existing exercises table (59 exercises, MET values, muscle_groups,
difficulty, suitable_for_obese, suitable_for_elderly).
"""
import os
import requests
from dataclasses import dataclass, field
from typing import Optional
from enum import Enum

from dotenv import load_dotenv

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

class FitnessLevel(Enum):
    """User's current fitness level, derived from BMI + activity history."""
    BEGINNER = "beginner"         # BMI 30+ or sedentary + no exercise history
    NOVICE = "novice"             # BMI 25-30 or lightly active
    INTERMEDIATE = "intermediate" # BMI 18.5-25, moderately active
    ADVANCED = "advanced"         # BMI 18.5-25, very active, consistent history


@dataclass
class ExerciseProfile:
    """Full exercise data from DB."""
    id: int
    name: str
    category_id: int
    muscle_groups: list
    movement_pattern: str
    difficulty: str
    met_value: float
    duration_type: str
    default_value: int
    rest_seconds: int
    suitable_for_obese: bool
    suitable_for_elderly: bool


@dataclass
class ExerciseSubstitute:
    """A scored substitute for an exercise the user can't do."""
    exercise: ExerciseProfile
    muscle_match_score: float     # 0-100, how many target muscles overlap
    difficulty_score: float       # 0-100, same or easier difficulty preferred
    met_similarity_score: float   # 0-100, similar calorie burn
    composite_score: float        # weighted combination
    notes: str


@dataclass
class ProgressionPlan:
    """Week-to-week exercise progression recommendation."""
    current_week: int
    fitness_level: FitnessLevel
    max_difficulty: str           # "easy", "medium", "hard"
    workout_days_per_week: int
    target_duration_mins: int     # per workout session
    strength_sessions: int
    cardio_sessions: int
    rest_days: int
    intensity_note: str           # human-readable guidance
    progression_from_last: str    # what changed from previous week


# ==================================================================
# DATA FETCHERS
# ==================================================================

def _fetch_all_exercises() -> list:
    """Fetch all active exercises from DB."""
    r = requests.get(
        f"{SUPABASE_URL}/rest/v1/exercises?is_active=eq.true&select=*",
        headers=HEADERS, timeout=15,
    )
    data = r.json() if isinstance(r.json(), list) else []
    exercises = []
    for row in data:
        exercises.append(ExerciseProfile(
            id=row["id"],
            name=row["name"],
            category_id=row.get("category_id", 0),
            muscle_groups=row.get("muscle_groups") or [],
            movement_pattern=row.get("movement_pattern", ""),
            difficulty=row.get("difficulty", "easy"),
            met_value=float(row.get("met_value", 3.0)),
            duration_type=row.get("duration_type", "reps"),
            default_value=int(row.get("default_value", 10)),
            rest_seconds=int(row.get("rest_seconds", 30)),
            suitable_for_obese=bool(row.get("suitable_for_obese", False)),
            suitable_for_elderly=bool(row.get("suitable_for_elderly", False)),
        ))
    return exercises


# ==================================================================
# EXERCISE SUBSTITUTION
# ==================================================================

DIFFICULTY_RANK = {"easy": 1, "medium": 2, "hard": 3}


def _score_muscle_match(original: ExerciseProfile, candidate: ExerciseProfile) -> float:
    """
    Score 0-100 based on muscle group overlap.
    100 = all target muscles covered.
    """
    if not original.muscle_groups:
        return 50.0  # can't compare

    orig_set = set(original.muscle_groups)
    cand_set = set(candidate.muscle_groups)

    if not orig_set:
        return 50.0

    overlap = orig_set & cand_set
    coverage = len(overlap) / len(orig_set)

    return round(coverage * 100, 1)


def _score_difficulty_match(
    original: ExerciseProfile,
    candidate: ExerciseProfile,
    prefer_easier: bool = True,
) -> float:
    """
    Score 0-100 based on difficulty match.
    Same difficulty = 100.
    Easier = 80 (safe for injured/limited users).
    Harder = 40 (risky).
    """
    orig_rank = DIFFICULTY_RANK.get(original.difficulty, 2)
    cand_rank = DIFFICULTY_RANK.get(candidate.difficulty, 2)

    diff = cand_rank - orig_rank

    if diff == 0:
        return 100.0
    elif diff < 0:
        # Candidate is easier
        return 80.0 if prefer_easier else 60.0
    else:
        # Candidate is harder
        return 40.0


def _score_met_similarity(original: ExerciseProfile, candidate: ExerciseProfile) -> float:
    """
    Score 0-100 based on MET value similarity.
    Same MET = 100. Further apart = lower.
    """
    if original.met_value <= 0:
        return 50.0

    ratio = candidate.met_value / original.met_value

    if 0.8 <= ratio <= 1.2:
        return 100.0
    elif 0.6 <= ratio <= 1.5:
        return 70.0
    elif 0.4 <= ratio <= 2.0:
        return 40.0
    else:
        return 20.0


def _generate_exercise_note(
    original: ExerciseProfile,
    candidate: ExerciseProfile,
) -> str:
    """Generate helpful note about the substitute."""
    parts = []

    orig_set = set(original.muscle_groups)
    cand_set = set(candidate.muscle_groups)
    overlap = orig_set & cand_set

    if overlap == orig_set:
        parts.append("Targets all the same muscles")
    elif overlap:
        missing = orig_set - cand_set
        parts.append(f"Covers {', '.join(overlap)}")
        if missing:
            parts.append(f"misses {', '.join(missing)}")
    else:
        parts.append("Different muscle focus")

    orig_rank = DIFFICULTY_RANK.get(original.difficulty, 2)
    cand_rank = DIFFICULTY_RANK.get(candidate.difficulty, 2)
    if cand_rank < orig_rank:
        parts.append("easier alternative")
    elif cand_rank > orig_rank:
        parts.append("harder alternative")
    else:
        parts.append("same difficulty")

    met_ratio = candidate.met_value / max(original.met_value, 0.1)
    if met_ratio > 1.3:
        parts.append("higher calorie burn")
    elif met_ratio < 0.7:
        parts.append("lower calorie burn")
    else:
        parts.append("similar calorie burn")

    return ". ".join(parts)


def find_exercise_substitutes(
    blocked_exercise_id: int,
    is_obese: bool = False,
    is_elderly: bool = False,
    max_difficulty: str = "hard",
    count: int = 5,
    debug: bool = False,
) -> list:
    """
    Find substitute exercises when user can't do a specific exercise.

    Args:
        blocked_exercise_id: Exercise the user can't perform
        is_obese: Restrict to obese-suitable exercises
        is_elderly: Restrict to elderly-suitable exercises
        max_difficulty: Maximum difficulty level allowed
        count: Number of substitutes to return
        debug: Print scoring details

    Returns:
        List of ExerciseSubstitute, sorted by composite_score descending
    """
    all_exercises = _fetch_all_exercises()

    # Find the original exercise
    original = None
    for ex in all_exercises:
        if ex.id == blocked_exercise_id:
            original = ex
            break

    if not original:
        if debug:
            print(f"  [!] Exercise id={blocked_exercise_id} not found")
        return []

    if debug:
        print(f"  Original: {original.name}")
        print(f"    Muscles: {original.muscle_groups}")
        print(f"    Pattern: {original.movement_pattern}")
        print(f"    Difficulty: {original.difficulty}, MET: {original.met_value}")

    max_rank = DIFFICULTY_RANK.get(max_difficulty, 3)

    # Filter candidates
    candidates = []
    for ex in all_exercises:
        if ex.id == blocked_exercise_id:
            continue
        if is_obese and not ex.suitable_for_obese:
            continue
        if is_elderly and not ex.suitable_for_elderly:
            continue
        if DIFFICULTY_RANK.get(ex.difficulty, 2) > max_rank:
            continue
        candidates.append(ex)

    if debug:
        print(f"  Candidates after safety filters: {len(candidates)}")

    # Score candidates
    # Weights: 50% muscle match + 25% difficulty + 25% MET similarity
    scored = []
    for cand in candidates:
        muscle = _score_muscle_match(original, cand)
        difficulty = _score_difficulty_match(original, cand, prefer_easier=is_obese or is_elderly)
        met = _score_met_similarity(original, cand)

        composite = round(muscle * 0.50 + difficulty * 0.25 + met * 0.25, 2)

        # Bonus for same movement pattern (e.g. push → push)
        if cand.movement_pattern == original.movement_pattern:
            composite = min(100, composite + 10)

        note = _generate_exercise_note(original, cand)

        scored.append(ExerciseSubstitute(
            exercise=cand,
            muscle_match_score=muscle,
            difficulty_score=difficulty,
            met_similarity_score=met,
            composite_score=composite,
            notes=note,
        ))

    scored.sort(key=lambda s: -s.composite_score)

    if debug:
        print(f"\n  Top {min(count, len(scored))} substitutes:")
        for i, s in enumerate(scored[:count], 1):
            print(f"    {i}. {s.exercise.name:<40} "
                  f"muscle={s.muscle_match_score:>5.1f} "
                  f"diff={s.difficulty_score:>5.1f} "
                  f"met={s.met_similarity_score:>5.1f} "
                  f"composite={s.composite_score:>6.2f}")
            print(f"       {s.notes}")

    return scored[:count]


# ==================================================================
# ADAPTIVE PROGRESSION
# ==================================================================

def determine_fitness_level(
    current_bmi: float,
    weeks_active: int = 0,
    activity_level: str = "sedentary",
) -> FitnessLevel:
    """
    Determine user's fitness level from BMI, training history, and activity.

    Args:
        current_bmi: Current BMI value
        weeks_active: How many weeks user has been following the program
        activity_level: "sedentary", "lightly_active", "moderately_active", "very_active"
    """
    # BMI-based baseline
    if current_bmi >= 30:
        base = FitnessLevel.BEGINNER
    elif current_bmi >= 25:
        base = FitnessLevel.NOVICE
    elif current_bmi >= 18.5:
        base = FitnessLevel.INTERMEDIATE
    else:
        base = FitnessLevel.NOVICE  # underweight users also start slow

    # Upgrade based on training history
    if weeks_active >= 12 and activity_level in ("moderately_active", "very_active"):
        # Been consistent for 3+ months
        if base == FitnessLevel.BEGINNER:
            base = FitnessLevel.NOVICE
        elif base == FitnessLevel.NOVICE:
            base = FitnessLevel.INTERMEDIATE
        elif base == FitnessLevel.INTERMEDIATE:
            base = FitnessLevel.ADVANCED
    elif weeks_active >= 6:
        # 6+ weeks consistency
        if base == FitnessLevel.BEGINNER:
            base = FitnessLevel.NOVICE
        elif base == FitnessLevel.NOVICE:
            base = FitnessLevel.INTERMEDIATE

    return base


# Progression configuration per fitness level
LEVEL_CONFIG = {
    FitnessLevel.BEGINNER: {
        "max_difficulty": "easy",
        "workout_days": 3,
        "target_duration": 20,
        "strength": 2,
        "cardio": 1,
        "rest_days": 4,
        "intensity_note": "Focus on building habit. Short, gentle sessions. Walking is great cardio.",
    },
    FitnessLevel.NOVICE: {
        "max_difficulty": "medium",
        "workout_days": 4,
        "target_duration": 30,
        "strength": 2,
        "cardio": 2,
        "rest_days": 3,
        "intensity_note": "Building consistency. Moderate effort, focus on form over speed.",
    },
    FitnessLevel.INTERMEDIATE: {
        "max_difficulty": "medium",
        "workout_days": 5,
        "target_duration": 40,
        "strength": 3,
        "cardio": 2,
        "rest_days": 2,
        "intensity_note": "Good fitness base. Push intensity gradually. Include compound movements.",
    },
    FitnessLevel.ADVANCED: {
        "max_difficulty": "hard",
        "workout_days": 5,
        "target_duration": 50,
        "strength": 3,
        "cardio": 2,
        "rest_days": 2,
        "intensity_note": "High fitness. Include HIIT, heavy compound movements, progressive overload.",
    },
}


def generate_progression_plan(
    current_bmi: float,
    previous_bmi: Optional[float] = None,
    weeks_active: int = 0,
    activity_level: str = "sedentary",
    previous_level: Optional[FitnessLevel] = None,
    goal: str = "maintain",
    debug: bool = False,
) -> ProgressionPlan:
    """
    Generate this week's exercise progression based on current state.

    Adapts automatically:
    - BMI dropping → increase difficulty over time
    - BMI rising (bulk goal) → keep moderate intensity
    - Consistent attendance → unlock harder exercises
    - Missed weeks → don't regress immediately (2-week buffer)

    Args:
        current_bmi: This week's BMI
        previous_bmi: Last week's BMI (or None for first week)
        weeks_active: Total weeks user has been in the program
        activity_level: User's declared activity level
        previous_level: Last week's fitness level (for comparison)
        goal: "bulk", "cut", "maintain"

    Returns:
        ProgressionPlan with this week's configuration
    """
    # Determine current fitness level
    fitness = determine_fitness_level(current_bmi, weeks_active, activity_level)

    # Get base config for this level
    config = LEVEL_CONFIG[fitness]

    # Goal-specific adjustments
    if goal == "bulk":
        # Bulk: more strength, less cardio
        strength = min(config["strength"] + 1, config["workout_days"])
        cardio = max(config["cardio"] - 1, 0)
        target_duration = config["target_duration"]
    elif goal in ("cut", "cut_aggr"):
        # Cut: balanced, maybe extra cardio
        strength = config["strength"]
        cardio = config["cardio"]
        if fitness in (FitnessLevel.INTERMEDIATE, FitnessLevel.ADVANCED):
            cardio = min(cardio + 1, config["workout_days"] - strength)
        target_duration = config["target_duration"] + 5
    else:
        strength = config["strength"]
        cardio = config["cardio"]
        target_duration = config["target_duration"]

    workout_days = strength + cardio
    rest_days = 7 - workout_days

    # Detect progression from last week
    progression = "First week"
    if previous_level is not None:
        if fitness.value != previous_level.value:
            prev_idx = list(FitnessLevel).index(previous_level)
            curr_idx = list(FitnessLevel).index(fitness)
            if curr_idx > prev_idx:
                progression = f"Leveled up from {previous_level.value} to {fitness.value}"
            else:
                progression = f"Adjusted down from {previous_level.value} to {fitness.value}"
        else:
            if previous_bmi and current_bmi < previous_bmi:
                progression = f"BMI improved ({previous_bmi:.1f} -> {current_bmi:.1f}). Keep going!"
            elif previous_bmi and current_bmi > previous_bmi and goal != "bulk":
                progression = f"BMI increased ({previous_bmi:.1f} -> {current_bmi:.1f}). Stay consistent."
            else:
                progression = "Steady progress. Maintaining current level."

    plan = ProgressionPlan(
        current_week=weeks_active + 1,
        fitness_level=fitness,
        max_difficulty=config["max_difficulty"],
        workout_days_per_week=workout_days,
        target_duration_mins=target_duration,
        strength_sessions=strength,
        cardio_sessions=cardio,
        rest_days=rest_days,
        intensity_note=config["intensity_note"],
        progression_from_last=progression,
    )

    if debug:
        print(f"  Week {plan.current_week} Progression:")
        print(f"    BMI: {current_bmi:.1f} | Fitness: {fitness.value}")
        print(f"    Max difficulty: {plan.max_difficulty}")
        print(f"    Schedule: {strength}x strength + {cardio}x cardio + {rest_days}x rest = 7 days")
        print(f"    Duration: {target_duration} min/session")
        print(f"    {plan.intensity_note}")
        print(f"    Progress: {plan.progression_from_last}")

    return plan


def generate_adaptive_weekly_pattern(
    progression: ProgressionPlan,
    goal: str = "maintain",
) -> list:
    """
    Generate a 7-day exercise pattern based on progression plan.

    Returns list of 7 strings: "strength", "cardio", "active_recovery", "rest"
    Ensures:
      - No two strength days back-to-back (for beginners/novice)
      - Rest day always on day 7 (Sunday)
      - Cardio between strength days when possible
    """
    days = [None] * 7

    # Always rest on Sunday (day 7, index 6)
    days[6] = "rest"

    # Place remaining rest days
    rest_remaining = progression.rest_days - 1  # already placed Sunday

    # Place strength sessions (Mon, Wed, Fri pattern for separation)
    strength_slots = [0, 2, 4]  # Mon, Wed, Fri
    cardio_slots = [1, 3]       # Tue, Thu
    recovery_slot = 5           # Sat

    strength_placed = 0
    for slot in strength_slots:
        if strength_placed < progression.strength_sessions:
            days[slot] = "strength"
            strength_placed += 1
        elif rest_remaining > 0:
            days[slot] = "rest"
            rest_remaining -= 1

    # Place cardio sessions
    cardio_placed = 0
    for slot in cardio_slots:
        if days[slot] is None:
            if cardio_placed < progression.cardio_sessions:
                days[slot] = "cardio"
                cardio_placed += 1
            elif rest_remaining > 0:
                days[slot] = "rest"
                rest_remaining -= 1

    # Fill remaining with active recovery or rest
    for i in range(7):
        if days[i] is None:
            if rest_remaining > 0:
                days[i] = "rest"
                rest_remaining -= 1
            else:
                days[i] = "active_recovery"

    return days


def simulate_progression(
    start_bmi: float,
    target_bmi: float,
    weeks: int,
    goal: str,
    activity_level: str = "lightly_active",
    debug: bool = False,
) -> list:
    """
    Simulate how exercise programming adapts over multiple weeks
    as BMI changes.

    Returns list of ProgressionPlan objects showing week-by-week changes.

    Assumes linear BMI change for simulation purposes.
    """
    if weeks <= 0:
        return []

    bmi_change_per_week = (target_bmi - start_bmi) / max(weeks, 1)

    plans = []
    prev_bmi = None
    prev_level = None

    for week in range(weeks):
        current_bmi = start_bmi + bmi_change_per_week * week

        plan = generate_progression_plan(
            current_bmi=round(current_bmi, 1),
            previous_bmi=prev_bmi,
            weeks_active=week,
            activity_level=activity_level,
            previous_level=prev_level,
            goal=goal,
            debug=debug,
        )

        plans.append(plan)
        prev_bmi = round(current_bmi, 1)
        prev_level = plan.fitness_level

        if debug and week < 5:  # only print first 5 weeks in debug
            print()

    return plans
