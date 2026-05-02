"""
VITAE - FastAPI Server
=======================
Bridges the frontend (HTML/CSS/JS) to the Python engine modules.

Endpoints:
  POST /api/health-analysis     -> BMI + TDEE + goal determination
  POST /api/weekly-program      -> full 7-day meal + exercise plan
  POST /api/substitute-food     -> find food substitutes
  POST /api/substitute-exercise -> find exercise substitutes
  POST /api/estimate-cost       -> estimate recipe cost
  POST /api/budget-check        -> check if meal fits budget
  POST /api/budget-swaps        -> suggest cheaper alternatives
  POST /api/calibrate-prices    -> user reports local prices
  POST /api/progression         -> adaptive exercise progression

Run: python api/server.py
Then open: http://localhost:8000
"""
import sys
import os

# Add project root to path so engine imports work
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
from typing import Optional
from dotenv import load_dotenv

load_dotenv()

# Import engine modules
from engine.health_calculator import (
    calculate_bmi, calculate_tdee,
    Gender, ActivityLevel, Goal, BmiStandard,
)
from engine.program_generator import (
    generate_weekly_program, analyze_user_health,
    Gender as PGGender, ActivityLevel as PGActivity,
)
from engine.recommendation import UserContext, CityTier, recommend_meals
from engine.substitution import find_substitutes, find_recipe_substitutes
from engine.exercise_adaptive import (
    find_exercise_substitutes, generate_progression_plan,
    simulate_progression, FitnessLevel,
)
from engine.price_engine import (
    estimate_recipe_cost, check_meal_budget,
    suggest_budget_swaps, calibrate_from_user_prices,
    calculate_local_price,
)
from engine.cuisine_mapping import get_cuisine_group


# ==================================================================
# APP SETUP
# ==================================================================

app = FastAPI(title="VITAE API", version="1.0.0")

# Allow frontend to call API (CORS)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Serve static frontend files
FRONTEND_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "frontend")
if os.path.exists(FRONTEND_DIR):
    app.mount("/static", StaticFiles(directory=FRONTEND_DIR), name="static")


# ==================================================================
# REQUEST/RESPONSE MODELS
# ==================================================================

class HealthRequest(BaseModel):
    weight_kg: float
    height_cm: float
    age: int
    sex: str                          # "male" or "female"
    activity_level: str               # "sedentary", "lightly_active", etc.
    country_iso2: str = "IN"
    ethnicity: Optional[str] = None


class ProgramRequest(BaseModel):
    weight_kg: float
    height_cm: float
    age: int
    sex: str
    activity_level: str
    country_iso2: str = "IN"
    country_id: int = 1
    city_tier: str = "METRO"
    currency_code: str = "INR"
    ppp_factor: float = 24.13
    ethnicity: Optional[str] = None
    # Dietary
    dietary_restrictions: list = []
    eats_beef: bool = True
    eats_pork: bool = True
    eats_chicken: bool = True
    eats_mutton: bool = True
    eats_seafood: bool = True
    eats_eggs: bool = True
    # Budget
    daily_budget_local: Optional[float] = None
    # Equipment
    equipment: list = ["GAS_STOVE"]
    # Cultural
    cultural_background: Optional[list] = None
    preferred_cuisines_override: Optional[list] = None
    has_injuries: bool = False


class SubstituteFoodRequest(BaseModel):
    blocked_food_id: int
    original_quantity_g: float = 100
    country_id: int = 1
    user_dietary: list = []
    count: int = 5


class SubstituteExerciseRequest(BaseModel):
    blocked_exercise_id: int
    is_obese: bool = False
    is_elderly: bool = False
    max_difficulty: str = "hard"
    count: int = 5


class CostRequest(BaseModel):
    ingredients: dict                  # {name: quantity_g}
    ppp_factor: float = 24.13
    continent: str = "Asia"
    city_tier: str = "METRO"
    servings: int = 1


class BudgetCheckRequest(BaseModel):
    ingredients: dict
    daily_budget_local: float
    meal_ratio: float = 0.375
    ppp_factor: float = 24.13
    continent: str = "Asia"
    city_tier: str = "METRO"


class CalibrateRequest(BaseModel):
    user_prices: dict                  # {ingredient_name: local_price_per_kg}
    ppp_factor: float = 24.13
    continent: str = "Asia"
    city_tier: str = "METRO"


class ProgressionRequest(BaseModel):
    current_bmi: float
    previous_bmi: Optional[float] = None
    weeks_active: int = 0
    activity_level: str = "sedentary"
    goal: str = "maintain"


# ==================================================================
# HELPER FUNCTIONS
# ==================================================================

def parse_gender(s: str) -> Gender:
    return Gender.FEMALE if s.lower().startswith("f") else Gender.MALE


def parse_activity(s: str) -> ActivityLevel:
    mapping = {
        "sedentary": ActivityLevel.SEDENTARY,
        "lightly_active": ActivityLevel.LIGHTLY_ACTIVE,
        "moderately_active": ActivityLevel.MODERATELY_ACTIVE,
        "very_active": ActivityLevel.VERY_ACTIVE,
    }
    return mapping.get(s.lower(), ActivityLevel.SEDENTARY)


def parse_city_tier(s: str) -> CityTier:
    mapping = {
        "METRO": CityTier.METRO,
        "MIDSIZE": CityTier.MIDSIZE,
        "SMALL": CityTier.SMALL,
        "RURAL": CityTier.RURAL,
    }
    return mapping.get(s.upper(), CityTier.METRO)


def scored_recipe_to_dict(sr):
    """Convert ScoredRecipe to JSON-serializable dict."""
    r = sr.recipe
    return {
        "id": r.id,
        "name": r.name,
        "cuisine_type": r.cuisine_type,
        "cuisine_group": sr.cuisine_group,
        "calories": r.calories_per_serving,
        "protein": r.protein_per_serving,
        "carbs": getattr(r, "carbs_per_serving", None),
        "fat": r.fat_per_serving,
        "nutrition_score": sr.nutrition_score,
        "cultural_score": sr.cultural_score,
        "cost_score": sr.cost_score,
        "variety_score": sr.variety_score,
        "composite_score": sr.composite_score,
        "estimated_cost": sr.estimated_cost_local,
    }


def workout_to_dict(w):
    """Convert Workout to JSON-serializable dict."""
    if w is None:
        return None
    return {
        "name": w.name,
        "day_type": w.day_type,
        "duration_mins": w.estimated_duration_mins,
        "calories_burned": w.estimated_calories_burned,
        "focus_muscles": w.focus_muscles,
        "exercises": [
            {
                "name": e.name,
                "muscle_groups": e.muscle_groups,
                "difficulty": e.difficulty,
                "met_value": e.met_value,
                "duration_type": e.duration_type,
                "default_value": e.default_value,
                "rest_seconds": e.rest_seconds,
            }
            for e in w.exercises
        ],
    }


# ==================================================================
# API ENDPOINTS
# ==================================================================

@app.get("/")
async def root():
    """Serve the landing page."""
    index_path = os.path.join(FRONTEND_DIR, "index.html")
    if os.path.exists(index_path):
        return FileResponse(index_path)
    return {"status": "VITAE API running", "docs": "/docs"}


@app.get("/login.html")
async def login_page():
    return FileResponse(os.path.join(FRONTEND_DIR, "login.html"))


@app.get("/dashboard.html")
async def dashboard_page():
    return FileResponse(os.path.join(FRONTEND_DIR, "dashboard.html"))


@app.post("/api/health-analysis")
async def api_health_analysis(req: HealthRequest):
    """Analyze user health: BMI, TDEE, goal recommendation."""
    health = analyze_user_health(
        weight_kg=req.weight_kg,
        height_cm=req.height_cm,
        age=req.age,
        sex=parse_gender(req.sex),
        activity_level=parse_activity(req.activity_level),
        country_iso2=req.country_iso2,
        ethnicity=req.ethnicity,
    )
    return {
        "current_bmi": health.current_bmi,
        "current_status": health.current_status,
        "target_bmi": health.target_bmi,
        "target_weight_kg": health.target_weight_kg,
        "weight_to_change_kg": health.weight_to_change_kg,
        "program_goal": health.program_goal.value,
        "bmi_standard": health.bmi_standard.value,
        "estimated_weeks_to_target": health.estimated_weeks_to_target,
        "tdee": health.tdee,
        "daily_calorie_target": health.daily_calorie_target,
        "calorie_floor_applied": health.calorie_floor_applied,
    }


@app.post("/api/weekly-program")
async def api_weekly_program(req: ProgramRequest):
    """Generate complete 7-day meal + exercise program."""
    user = UserContext(
        user_id="web-user",
        country_id=req.country_id,
        country_iso2=req.country_iso2,
        city_tier=parse_city_tier(req.city_tier),
        daily_calorie_target=2000,  # will be overridden by health analysis
        daily_budget_local=req.daily_budget_local,
        daily_budget_usd=None,
        currency_code=req.currency_code,
        ppp_factor=req.ppp_factor,
        dietary_restrictions=req.dietary_restrictions,
        eats_beef=req.eats_beef,
        eats_pork=req.eats_pork,
        eats_chicken=req.eats_chicken,
        eats_mutton=req.eats_mutton,
        eats_seafood=req.eats_seafood,
        eats_eggs=req.eats_eggs,
        allergens=[],
        medical_conditions=[],
        equipment=req.equipment,
        cultural_background=req.cultural_background,
        preferred_cuisines_override=req.preferred_cuisines_override,
    )

    program = generate_weekly_program(
        user=user,
        weight_kg=req.weight_kg,
        height_cm=req.height_cm,
        age=req.age,
        sex=parse_gender(req.sex),
        activity_level=parse_activity(req.activity_level),
        ethnicity=req.ethnicity,
        has_injuries=req.has_injuries,
    )

    # Serialize
    days = []
    for s in program.daily_schedules:
        days.append({
            "day_number": s.day_number,
            "day_name": s.day_name,
            "breakfast": scored_recipe_to_dict(s.breakfast) if s.breakfast else None,
            "lunch": scored_recipe_to_dict(s.lunch) if s.lunch else None,
            "dinner": scored_recipe_to_dict(s.dinner) if s.dinner else None,
            "workout": workout_to_dict(s.workout),
            "total_calories_in": s.total_calories_in,
            "total_calories_burned": s.total_calories_burned,
            "net_calories": s.net_calories,
            "notes": s.notes,
        })

    h = program.health_analysis
    return {
        "health": {
            "current_bmi": h.current_bmi,
            "current_status": h.current_status,
            "target_bmi": h.target_bmi,
            "target_weight_kg": h.target_weight_kg,
            "weight_to_change_kg": h.weight_to_change_kg,
            "program_goal": h.program_goal.value,
            "bmi_standard": h.bmi_standard.value,
            "estimated_weeks_to_target": h.estimated_weeks_to_target,
            "tdee": h.tdee,
            "daily_calorie_target": h.daily_calorie_target,
            "calorie_floor_applied": h.calorie_floor_applied,
        },
        "days": days,
        "summary": {
            "total_week_calories": program.total_week_calories,
            "total_week_burn": program.total_week_burn,
            "workouts_count": program.workouts_count,
            "unique_recipes_count": program.unique_recipes_count,
            "unique_cuisines_used": program.unique_cuisines_used,
        },
        "warnings": program.warnings,
    }


@app.post("/api/substitute-food")
async def api_substitute_food(req: SubstituteFoodRequest):
    """Find food substitutes for a blocked ingredient."""
    subs = find_substitutes(
        blocked_food_id=req.blocked_food_id,
        original_quantity_g=req.original_quantity_g,
        country_id=req.country_id,
        user_dietary=req.user_dietary,
        count=req.count,
    )
    return {
        "substitutes": [
            {
                "food_id": s.food.food_id,
                "name": s.food.name,
                "nutrition_score": s.nutrition_score,
                "category_score": s.category_score,
                "cost_score": s.cost_score,
                "composite_score": s.composite_score,
                "quantity_g": s.quantity_g,
                "notes": s.notes,
            }
            for s in subs
        ]
    }


@app.post("/api/substitute-exercise")
async def api_substitute_exercise(req: SubstituteExerciseRequest):
    """Find exercise substitutes when user can't do an exercise."""
    subs = find_exercise_substitutes(
        blocked_exercise_id=req.blocked_exercise_id,
        is_obese=req.is_obese,
        is_elderly=req.is_elderly,
        max_difficulty=req.max_difficulty,
        count=req.count,
    )
    return {
        "substitutes": [
            {
                "exercise_id": s.exercise.id,
                "name": s.exercise.name,
                "muscle_groups": s.exercise.muscle_groups,
                "difficulty": s.exercise.difficulty,
                "met_value": s.exercise.met_value,
                "muscle_match_score": s.muscle_match_score,
                "difficulty_score": s.difficulty_score,
                "met_similarity_score": s.met_similarity_score,
                "composite_score": s.composite_score,
                "notes": s.notes,
            }
            for s in subs
        ]
    }


@app.post("/api/estimate-cost")
async def api_estimate_cost(req: CostRequest):
    """Estimate recipe cost from ingredients."""
    return estimate_recipe_cost(
        ingredient_quantities=req.ingredients,
        ppp_factor=req.ppp_factor,
        continent=req.continent,
        city_tier=req.city_tier,
        servings=req.servings,
    )


@app.post("/api/budget-check")
async def api_budget_check(req: BudgetCheckRequest):
    """Check if a meal fits within budget."""
    return check_meal_budget(
        meal_ingredients=req.ingredients,
        daily_budget_local=req.daily_budget_local,
        meal_ratio=req.meal_ratio,
        ppp_factor=req.ppp_factor,
        continent=req.continent,
        city_tier=req.city_tier,
    )


@app.post("/api/budget-swaps")
async def api_budget_swaps(req: BudgetCheckRequest):
    """Suggest cheaper alternatives if over budget."""
    return {
        "swaps": suggest_budget_swaps(
            meal_ingredients=req.ingredients,
            daily_budget_local=req.daily_budget_local,
            meal_ratio=req.meal_ratio,
            ppp_factor=req.ppp_factor,
            continent=req.continent,
            city_tier=req.city_tier,
        )
    }


@app.post("/api/calibrate-prices")
async def api_calibrate_prices(req: CalibrateRequest):
    """User reports local prices, get calibration factor."""
    factor = calibrate_from_user_prices(
        user_prices=req.user_prices,
        ppp_factor=req.ppp_factor,
        continent=req.continent,
        city_tier=req.city_tier,
    )
    return {
        "calibration_factor": factor,
        "interpretation": (
            "Prices are about right" if 0.85 <= factor <= 1.15
            else f"Your local prices are {'higher' if factor > 1 else 'lower'} than our estimates by {abs(factor-1)*100:.0f}%"
        ),
    }


@app.post("/api/progression")
async def api_progression(req: ProgressionRequest):
    """Get this week's exercise progression plan."""
    plan = generate_progression_plan(
        current_bmi=req.current_bmi,
        previous_bmi=req.previous_bmi,
        weeks_active=req.weeks_active,
        activity_level=req.activity_level,
        goal=req.goal,
    )
    return {
        "current_week": plan.current_week,
        "fitness_level": plan.fitness_level.value,
        "max_difficulty": plan.max_difficulty,
        "workout_days_per_week": plan.workout_days_per_week,
        "target_duration_mins": plan.target_duration_mins,
        "strength_sessions": plan.strength_sessions,
        "cardio_sessions": plan.cardio_sessions,
        "rest_days": plan.rest_days,
        "intensity_note": plan.intensity_note,
        "progression_from_last": plan.progression_from_last,
    }


# ==================================================================
# RUN
# ==================================================================

if __name__ == "__main__":
    import uvicorn
    print("\n" + "=" * 55)
    print("  VITAE API Server")
    print("=" * 55)
    print(f"  Frontend: {FRONTEND_DIR}")
    print(f"  API docs: http://localhost:8000/docs")
    print(f"  Dashboard: http://localhost:8000/dashboard.html")
    print("=" * 55 + "\n")
    uvicorn.run(app, host="0.0.0.0", port=8000)
