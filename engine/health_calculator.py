"""
VITAE — BMI & TDEE Calculator Module
=====================================
Core health calculations tied to user accounts.

BMI:
  - WHO Global standard: normal 18.5–24.9
  - WHO Asian-adjusted: normal 18.5–22.9 (Lancet 2004)
  - Ethnicity declared → lookup ethnicity_bmi_map
  - Ethnicity skipped  → infer from country via country_bmi_standard
  - User can override in settings

TDEE:
  - Mifflin-St Jeor equation for BMR
  - Activity multiplier → TDEE
  - Goal adjustment: lose -500 kcal, gain +500 kcal, maintain 0
  - Floor: 1,200 kcal (women) / 1,500 kcal (men)

Monthly check-in:
  - Recalculate BMI + TDEE with new weight
  - Compare to previous → set trigger flags
  - Auto-suggest goal change if BMI category shifts

Sources:
  - WHO Expert Consultation 2004, The Lancet (Asian BMI thresholds)
  - Mifflin MD et al. 1990, Am J Clin Nutr (BMR equation)
  - Ainsworth et al. 2011, Compendium of Physical Activities (MET values)
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import Optional
from datetime import date, datetime


# ─────────────────────────────────────────────
# Constants
# ─────────────────────────────────────────────

class BmiStandard(str, Enum):
    WHO_GLOBAL = "WHO_GLOBAL"
    WHO_ASIAN  = "WHO_ASIAN"


class BmiCategory(str, Enum):
    UNDERWEIGHT = "underweight"
    NORMAL      = "normal"
    OVERWEIGHT  = "overweight"
    OBESE_1     = "obese_1"
    OBESE_2     = "obese_2"


class Gender(str, Enum):
    MALE   = "male"
    FEMALE = "female"


class ActivityLevel(str, Enum):
    SEDENTARY        = "sedentary"
    LIGHTLY_ACTIVE   = "lightly_active"
    MODERATELY_ACTIVE = "moderately_active"
    VERY_ACTIVE      = "very_active"


class Goal(str, Enum):
    LOSE     = "lose"
    GAIN     = "gain"
    MAINTAIN = "maintain"


# WHO Global thresholds
BMI_THRESHOLDS_GLOBAL = {
    BmiCategory.UNDERWEIGHT: (0,     18.49),
    BmiCategory.NORMAL:      (18.5,  24.99),
    BmiCategory.OVERWEIGHT:  (25.0,  29.99),
    BmiCategory.OBESE_1:     (30.0,  34.99),
    BmiCategory.OBESE_2:     (35.0,  999),
}

# WHO Asian-adjusted thresholds (Lancet 2004)
BMI_THRESHOLDS_ASIAN = {
    BmiCategory.UNDERWEIGHT: (0,     18.49),
    BmiCategory.NORMAL:      (18.5,  22.99),
    BmiCategory.OVERWEIGHT:  (23.0,  24.99),
    BmiCategory.OBESE_1:     (25.0,  29.99),
    BmiCategory.OBESE_2:     (30.0,  999),
}

# Activity level multipliers for TDEE
ACTIVITY_MULTIPLIERS = {
    ActivityLevel.SEDENTARY:         1.2,
    ActivityLevel.LIGHTLY_ACTIVE:    1.375,
    ActivityLevel.MODERATELY_ACTIVE: 1.55,
    ActivityLevel.VERY_ACTIVE:       1.725,
}

# Goal calorie adjustments
GOAL_ADJUSTMENTS = {
    Goal.LOSE:     -500,
    Goal.GAIN:     +500,
    Goal.MAINTAIN:  0,
}

# Minimum calorie floors — never go below these
CALORIE_FLOOR = {
    Gender.FEMALE: 1200,
    Gender.MALE:   1500,
}

# Ethnicity groups → BMI standard mapping
# This mirrors the ethnicity_bmi_map table in Supabase
ETHNICITY_TO_STANDARD = {
    "south_asian":    BmiStandard.WHO_ASIAN,
    "east_asian":     BmiStandard.WHO_ASIAN,
    "southeast_asian": BmiStandard.WHO_ASIAN,
    "central_asian":  BmiStandard.WHO_ASIAN,
    "pacific_islander": BmiStandard.WHO_ASIAN,
    "european":       BmiStandard.WHO_GLOBAL,
    "african":        BmiStandard.WHO_GLOBAL,
    "latin_american": BmiStandard.WHO_GLOBAL,
}

# Countries that use WHO Asian standard (iso2 codes)
# Mirrors country_bmi_standard table — used as fallback when ethnicity not declared
ASIAN_STANDARD_COUNTRIES = {
    "IN", "CN", "JP", "KR", "TW", "SG", "MY", "TH",
    "VN", "ID", "PH", "MM", "KH", "LA", "BD", "LK", "NP",
}


# ─────────────────────────────────────────────
# Data classes for structured output
# ─────────────────────────────────────────────

@dataclass
class BmiResult:
    """Result of a BMI calculation."""
    bmi_value: float                   # e.g. 24.3
    bmi_category: BmiCategory          # e.g. "normal"
    bmi_standard_used: BmiStandard     # WHO_GLOBAL or WHO_ASIAN
    normal_range_min_bmi: float        # 18.5 for both standards
    normal_range_max_bmi: float        # 24.99 or 22.99
    weight_at_normal_min_kg: float     # weight needed for BMI = 18.5
    weight_at_normal_max_kg: float     # weight needed for top of normal
    kg_to_normal_min: float            # how much to lose/gain to reach bottom of normal
    kg_to_normal_max: float            # how much to lose/gain to reach top of normal
    is_in_normal_range: bool           # True if already normal
    suggested_goal: Goal               # lose / gain / maintain based on category


@dataclass
class TdeeResult:
    """Result of a TDEE calculation."""
    bmr: float                         # Basal Metabolic Rate (Mifflin-St Jeor)
    tdee: float                        # BMR × activity multiplier
    activity_multiplier: float         # the multiplier used
    goal: Goal                         # lose / gain / maintain
    goal_adjustment_kcal: int          # -500, +500, or 0
    daily_calorie_target: int          # final target after adjustment + floor
    calorie_floor: int                 # minimum safe calories for this gender
    was_floored: bool                  # True if target was raised to meet floor


@dataclass
class HealthStatus:
    """Complete health snapshot for a user. Drives all plan decisions."""
    user_id: Optional[str]             # Supabase Auth UUID — None for anonymous calc
    calculated_at: datetime
    height_cm: float
    weight_kg: float
    age: int
    gender: Gender
    activity_level: ActivityLevel
    bmi: BmiResult
    tdee: TdeeResult


@dataclass
class CheckInComparison:
    """Monthly check-in result comparing current vs previous."""
    current: HealthStatus
    previous_weight_kg: Optional[float]
    previous_bmi_value: Optional[float]
    previous_bmi_category: Optional[BmiCategory]
    weight_change_kg: float            # negative = lost weight, positive = gained
    bmi_change: float
    category_changed: bool             # True if BMI category shifted
    direction: str                     # "improving", "stalled", "worsening"
    # Trigger flags — read by meal planner and exercise planner
    trigger_adjust_calories: bool      # True if calorie target should change
    trigger_increase_exercise: bool    # True if exercise intensity should step up
    trigger_decrease_exercise: bool    # True if exercise needs to back off
    suggested_new_goal: Optional[Goal] # None if goal stays the same
    message: str                       # human-readable status message


# ─────────────────────────────────────────────
# Core calculation functions
# ─────────────────────────────────────────────

def determine_bmi_standard(
    ethnicity_group: Optional[str] = None,
    country_iso2: Optional[str] = None,
) -> BmiStandard:
    """
    Determine which BMI standard to use for a user.

    Priority:
    1. Ethnicity declared → lookup ethnicity_bmi_map
    2. Ethnicity not declared → lookup country_bmi_standard
    3. Neither → default to WHO_GLOBAL
    """
    if ethnicity_group:
        ethnicity_key = ethnicity_group.lower().strip()
        if ethnicity_key in ETHNICITY_TO_STANDARD:
            return ETHNICITY_TO_STANDARD[ethnicity_key]

    if country_iso2:
        if country_iso2.upper() in ASIAN_STANDARD_COUNTRIES:
            return BmiStandard.WHO_ASIAN

    return BmiStandard.WHO_GLOBAL


def calculate_bmi(
    height_cm: float,
    weight_kg: float,
    standard: BmiStandard = BmiStandard.WHO_GLOBAL,
) -> BmiResult:
    """
    Calculate BMI and classify using the appropriate WHO standard.

    Args:
        height_cm: User's height in centimetres
        weight_kg: User's weight in kilograms
        standard: Which BMI classification to use

    Returns:
        BmiResult with value, category, targets, and suggested goal

    Raises:
        ValueError: If height or weight are not positive numbers
    """
    if height_cm <= 0:
        raise ValueError(f"Height must be positive, got {height_cm}")
    if weight_kg <= 0:
        raise ValueError(f"Weight must be positive, got {weight_kg}")
    if height_cm < 50 or height_cm > 300:
        raise ValueError(f"Height {height_cm}cm seems unrealistic (expected 50-300)")
    if weight_kg < 15 or weight_kg > 500:
        raise ValueError(f"Weight {weight_kg}kg seems unrealistic (expected 15-500)")

    height_m = height_cm / 100.0
    bmi_value = round(weight_kg / (height_m ** 2), 2)

    # Pick the right threshold table
    thresholds = (
        BMI_THRESHOLDS_ASIAN if standard == BmiStandard.WHO_ASIAN
        else BMI_THRESHOLDS_GLOBAL
    )

    # Classify
    category = BmiCategory.OBESE_2  # default to highest if nothing matches
    for cat, (low, high) in thresholds.items():
        if low <= bmi_value <= high:
            category = cat
            break

    # Normal range boundaries
    normal_min_bmi = thresholds[BmiCategory.NORMAL][0]  # 18.5
    normal_max_bmi = thresholds[BmiCategory.NORMAL][1]  # 24.99 or 22.99

    # Weight targets for normal range
    height_m_sq = height_m ** 2
    weight_at_normal_min = round(normal_min_bmi * height_m_sq, 1)
    weight_at_normal_max = round(normal_max_bmi * height_m_sq, 1)

    # How far from normal range
    kg_to_normal_min = round(weight_kg - weight_at_normal_min, 1)
    kg_to_normal_max = round(weight_kg - weight_at_normal_max, 1)

    is_normal = category == BmiCategory.NORMAL

    # Suggest goal based on category
    if category == BmiCategory.UNDERWEIGHT:
        suggested_goal = Goal.GAIN
    elif category == BmiCategory.NORMAL:
        suggested_goal = Goal.MAINTAIN
    else:
        suggested_goal = Goal.LOSE

    return BmiResult(
        bmi_value=bmi_value,
        bmi_category=category,
        bmi_standard_used=standard,
        normal_range_min_bmi=normal_min_bmi,
        normal_range_max_bmi=normal_max_bmi,
        weight_at_normal_min_kg=weight_at_normal_min,
        weight_at_normal_max_kg=weight_at_normal_max,
        kg_to_normal_min=kg_to_normal_min,
        kg_to_normal_max=kg_to_normal_max,
        is_in_normal_range=is_normal,
        suggested_goal=suggested_goal,
    )


def calculate_tdee(
    height_cm: float,
    weight_kg: float,
    age: int,
    gender: Gender,
    activity_level: ActivityLevel,
    goal: Goal,
) -> TdeeResult:
    """
    Calculate TDEE using the Mifflin-St Jeor equation.

    Mifflin-St Jeor (1990):
      Male BMR   = (10 × weight_kg) + (6.25 × height_cm) - (5 × age) + 5
      Female BMR = (10 × weight_kg) + (6.25 × height_cm) - (5 × age) - 161

    TDEE = BMR × activity_multiplier
    Target = TDEE + goal_adjustment
    Target = max(target, calorie_floor)

    Args:
        height_cm: Height in centimetres
        weight_kg: Weight in kilograms
        age: Age in years
        gender: Male or Female
        activity_level: Sedentary to Very Active
        goal: Lose, Gain, or Maintain

    Returns:
        TdeeResult with BMR, TDEE, and final calorie target

    Raises:
        ValueError: If inputs are unrealistic
    """
    if age < 13 or age > 120:
        raise ValueError(f"Age {age} is outside supported range (13-120)")
    if height_cm <= 0 or weight_kg <= 0:
        raise ValueError("Height and weight must be positive")

    # Mifflin-St Jeor BMR
    base = (10 * weight_kg) + (6.25 * height_cm) - (5 * age)
    if gender == Gender.MALE:
        bmr = base + 5
    else:
        bmr = base - 161

    bmr = round(bmr, 1)

    # TDEE
    multiplier = ACTIVITY_MULTIPLIERS[activity_level]
    tdee = round(bmr * multiplier, 1)

    # Goal adjustment
    adjustment = GOAL_ADJUSTMENTS[goal]
    target = round(tdee + adjustment)

    # Apply calorie floor
    floor = CALORIE_FLOOR[gender]
    was_floored = target < floor
    if was_floored:
        target = floor

    return TdeeResult(
        bmr=bmr,
        tdee=tdee,
        activity_multiplier=multiplier,
        goal=goal,
        goal_adjustment_kcal=adjustment,
        daily_calorie_target=target,
        calorie_floor=floor,
        was_floored=was_floored,
    )


def calculate_health_status(
    height_cm: float,
    weight_kg: float,
    age: int,
    gender: Gender,
    activity_level: ActivityLevel,
    goal: Optional[Goal] = None,
    ethnicity_group: Optional[str] = None,
    country_iso2: Optional[str] = None,
    user_id: Optional[str] = None,
) -> HealthStatus:
    """
    Calculate complete health status for a user.

    This is the main entry point. It:
    1. Determines the correct BMI standard
    2. Calculates BMI and classifies it
    3. Uses BMI result to suggest a goal if none provided
    4. Calculates TDEE and daily calorie target
    5. Returns a complete HealthStatus that drives all plan decisions

    Args:
        height_cm, weight_kg, age, gender, activity_level: User body metrics
        goal: User's goal. If None, auto-suggested from BMI category
        ethnicity_group: Optional declared ethnicity (e.g. "south_asian")
        country_iso2: Country ISO2 code for BMI standard fallback
        user_id: Supabase Auth UUID (None for anonymous/onboarding preview)

    Returns:
        HealthStatus — complete snapshot used by meal planner + exercise planner
    """
    # Step 1: determine BMI standard
    standard = determine_bmi_standard(ethnicity_group, country_iso2)

    # Step 2: calculate BMI
    bmi_result = calculate_bmi(height_cm, weight_kg, standard)

    # Step 3: use suggested goal if user hasn't set one
    effective_goal = goal if goal is not None else bmi_result.suggested_goal

    # Step 4: calculate TDEE
    tdee_result = calculate_tdee(
        height_cm, weight_kg, age, gender, activity_level, effective_goal
    )

    return HealthStatus(
        user_id=user_id,
        calculated_at=datetime.utcnow(),
        height_cm=height_cm,
        weight_kg=weight_kg,
        age=age,
        gender=gender,
        activity_level=activity_level,
        bmi=bmi_result,
        tdee=tdee_result,
    )


# ─────────────────────────────────────────────
# Monthly check-in comparison
# ─────────────────────────────────────────────

def compare_check_in(
    current: HealthStatus,
    previous_weight_kg: Optional[float] = None,
    previous_bmi_value: Optional[float] = None,
    previous_bmi_category: Optional[BmiCategory] = None,
) -> CheckInComparison:
    """
    Compare current health status to previous check-in.

    Called monthly when user enters new weight. Determines:
    - Direction (improving / stalled / worsening)
    - Whether to trigger plan adjustments
    - Whether to suggest a goal change

    Logic:
    - User goal is "lose":
        - Lost weight → improving
        - Same weight (±0.5kg) → stalled → trigger calorie adjustment
        - Gained weight → worsening → trigger both calorie + exercise adjustment
    - User goal is "gain":
        - Gained weight → improving
        - Same weight → stalled
        - Lost weight → worsening
    - User goal is "maintain":
        - Within ±1kg → improving (stable)
        - Outside ±1kg → needs adjustment

    Category shift detection:
    - If BMI category changed (e.g. obese_1 → overweight), check if goal should change
    - Reached normal → suggest "maintain"
    - Dropped to underweight → suggest "gain"
    """
    if previous_weight_kg is None:
        # First check-in — no comparison possible
        return CheckInComparison(
            current=current,
            previous_weight_kg=None,
            previous_bmi_value=None,
            previous_bmi_category=None,
            weight_change_kg=0,
            bmi_change=0,
            category_changed=False,
            direction="baseline",
            trigger_adjust_calories=False,
            trigger_increase_exercise=False,
            trigger_decrease_exercise=False,
            suggested_new_goal=None,
            message="First check-in recorded. Your personalised plan starts now.",
        )

    weight_change = round(current.weight_kg - previous_weight_kg, 2)
    bmi_change = round(
        current.bmi.bmi_value - (previous_bmi_value or current.bmi.bmi_value), 2
    )
    category_changed = (
        previous_bmi_category is not None
        and current.bmi.bmi_category != previous_bmi_category
    )

    goal = current.tdee.goal
    direction = "stalled"
    trigger_calories = False
    trigger_increase_ex = False
    trigger_decrease_ex = False
    suggested_new_goal = None
    message = ""

    # ── Direction determination ──
    if goal == Goal.LOSE:
        if weight_change < -0.5:
            direction = "improving"
            message = (
                f"Great progress! You've lost {abs(weight_change):.1f}kg. "
                f"Keep going — your plan is working."
            )
        elif weight_change > 0.5:
            direction = "worsening"
            trigger_calories = True
            trigger_increase_ex = True
            message = (
                f"You've gained {weight_change:.1f}kg this month. "
                f"Let's adjust your calorie target and exercise plan."
            )
        else:
            direction = "stalled"
            trigger_calories = True
            message = (
                f"Your weight is stable (change: {weight_change:+.1f}kg). "
                f"Let's try a small calorie adjustment to get things moving."
            )

    elif goal == Goal.GAIN:
        if weight_change > 0.5:
            direction = "improving"
            message = (
                f"Good progress! You've gained {weight_change:.1f}kg. "
                f"Your plan is working well."
            )
        elif weight_change < -0.5:
            direction = "worsening"
            trigger_calories = True
            trigger_decrease_ex = True
            message = (
                f"You've lost {abs(weight_change):.1f}kg — the opposite of your goal. "
                f"Let's increase your calorie target and reduce exercise intensity."
            )
        else:
            direction = "stalled"
            trigger_calories = True
            message = (
                f"Your weight hasn't changed much ({weight_change:+.1f}kg). "
                f"Let's add a bit more to your daily calorie target."
            )

    elif goal == Goal.MAINTAIN:
        if abs(weight_change) <= 1.0:
            direction = "improving"
            message = (
                f"Stable weight ({weight_change:+.1f}kg). "
                f"You're maintaining well — keep it up!"
            )
        else:
            direction = "worsening"
            trigger_calories = True
            if weight_change > 1.0:
                message = (
                    f"You've gained {weight_change:.1f}kg while maintaining. "
                    f"Let's make a small calorie adjustment."
                )
            else:
                message = (
                    f"You've lost {abs(weight_change):.1f}kg while maintaining. "
                    f"Let's make sure you're eating enough."
                )

    # ── Goal change suggestions based on BMI category shift ──
    if category_changed:
        new_cat = current.bmi.bmi_category
        if new_cat == BmiCategory.NORMAL and goal != Goal.MAINTAIN:
            suggested_new_goal = Goal.MAINTAIN
            message += (
                f" Congratulations — you've reached the normal BMI range! "
                f"Consider switching your goal to 'maintain'."
            )
        elif new_cat == BmiCategory.UNDERWEIGHT and goal != Goal.GAIN:
            suggested_new_goal = Goal.GAIN
            message += (
                f" Your BMI has dropped to underweight. "
                f"We strongly recommend switching your goal to 'gain'."
            )
        elif new_cat in (BmiCategory.OBESE_1, BmiCategory.OBESE_2) and goal != Goal.LOSE:
            suggested_new_goal = Goal.LOSE
            message += (
                f" Your BMI is now in the obese range. "
                f"Consider switching your goal to 'lose'."
            )

    return CheckInComparison(
        current=current,
        previous_weight_kg=previous_weight_kg,
        previous_bmi_value=previous_bmi_value,
        previous_bmi_category=previous_bmi_category,
        weight_change_kg=weight_change,
        bmi_change=bmi_change,
        category_changed=category_changed,
        direction=direction,
        trigger_adjust_calories=trigger_calories,
        trigger_increase_exercise=trigger_increase_ex,
        trigger_decrease_exercise=trigger_decrease_ex,
        suggested_new_goal=suggested_new_goal,
        message=message.strip(),
    )


# ─────────────────────────────────────────────
# Utility: macro targets based on goal
# ─────────────────────────────────────────────

def get_macro_targets(daily_calories: int, goal: Goal) -> dict:
    """
    Calculate macro nutrient gram targets based on daily calorie target and goal.

    Ranges (from VITAE design decisions):
      Protein: 15-35% of calories
      Carbs:   45-65% of calories
      Fat:     20-35% of calories

    We pick specific targets within these ranges based on goal:
      Lose:     higher protein (30%), moderate carbs (45%), moderate fat (25%)
      Gain:     moderate protein (25%), higher carbs (50%), moderate fat (25%)
      Maintain: balanced protein (20%), balanced carbs (55%), balanced fat (25%)

    1g protein = 4 kcal, 1g carbs = 4 kcal, 1g fat = 9 kcal
    """
    if goal == Goal.LOSE:
        protein_pct, carb_pct, fat_pct = 0.30, 0.45, 0.25
    elif goal == Goal.GAIN:
        protein_pct, carb_pct, fat_pct = 0.25, 0.50, 0.25
    else:  # maintain
        protein_pct, carb_pct, fat_pct = 0.20, 0.55, 0.25

    return {
        "protein_g": round((daily_calories * protein_pct) / 4),
        "carbs_g":   round((daily_calories * carb_pct) / 4),
        "fat_g":     round((daily_calories * fat_pct) / 9),
        "protein_pct": int(protein_pct * 100),
        "carbs_pct":   int(carb_pct * 100),
        "fat_pct":     int(fat_pct * 100),
        "fibre_g":     25 if goal != Goal.GAIN else 30,  # WHO recommendation
    }


# ─────────────────────────────────────────────
# Utility: exercise tier suggestion
# ─────────────────────────────────────────────

def suggest_exercise_tier(
    bmi_value: float,
    age: int,
    activity_level: ActivityLevel,
) -> int:
    """
    Suggest an exercise tier (1, 2, or 3) based on user profile.

    Tier 1 (Beginner): BMI > 35 OR age > 65 OR sedentary
    Tier 2 (Intermediate): BMI 25-35 OR age 50-65 OR lightly active
    Tier 3 (Advanced): BMI < 25 AND age < 50 AND moderately+ active

    User always confirms or overrides — this is just a suggestion.
    """
    if bmi_value > 35 or age > 65 or activity_level == ActivityLevel.SEDENTARY:
        return 1
    if (25 <= bmi_value <= 35
        or 50 <= age <= 65
        or activity_level == ActivityLevel.LIGHTLY_ACTIVE):
        return 2
    return 3
