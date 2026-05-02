"""
VITAE — Exercise Library Seed Script
======================================
Seeds exercises, exercise_progressions tables.

MET values sourced from:
  Ainsworth BE, et al. 2011 Compendium of Physical Activities.
  Medicine & Science in Sports & Exercise, 43(8):1575-1581.
  (The gold standard for MET values — used by WHO, ACSM, CDC)

Calorie burn formula:
  calories_per_minute = MET × weight_kg × 3.5 / 200

Categories already in DB:
  1 = HOME, 2 = OUTDOOR, 3 = YOGA, 4 = CARDIO

Movement patterns used in exercise_contraindications:
  squat, lunge, push, pull, hinge, core, cardio_low,
  cardio_medium, cardio_high, jump, run, stretch, balance

Usage: python scripts/seed_exercises.py
"""

import os, sys, requests
from dotenv import load_dotenv

load_dotenv()

SUPABASE_URL = os.getenv("SUPABASE_URL")
SERVICE_KEY  = os.getenv("SUPABASE_SERVICE_KEY")

HEADERS = {
    "apikey": SERVICE_KEY,
    "Authorization": f"Bearer {SERVICE_KEY}",
    "Content-Type": "application/json",
    "Prefer": "resolution=merge-duplicates,return=representation"
}

def get_category_ids():
    r = requests.get(f"{SUPABASE_URL}/rest/v1/exercise_categories?select=id,code",
                     headers=HEADERS, timeout=10)
    return {row["code"]: row["id"] for row in r.json()} if r.status_code == 200 else {}

# ── EXERCISE LIBRARY ──────────────────────────────────────────────────────────
# Fields: name, category_code, movement_pattern, difficulty,
#         duration_type (reps/duration_seconds/distance_meters),
#         default_value, met_value, muscle_groups[],
#         suitable_for_obese, suitable_for_elderly,
#         instructions, lottie_url (placeholder)

EXERCISES = [

    # ══════════════════════════════════════════════════════
    # SQUAT PATTERN — 3 levels
    # ══════════════════════════════════════════════════════
    {
        "name": "Wall Sit",
        "category": "HOME", "pattern": "squat", "difficulty": "easy",
        "duration_type": "duration_seconds", "default_value": 20,
        "met": 3.5, "muscles": ["quadriceps", "glutes"],
        "obese": True, "elderly": True,
        "instructions": "Stand with back flat against wall. Slide down until thighs are parallel to floor. Hold position. Keep knees above ankles."
    },
    {
        "name": "Bodyweight Squat",
        "category": "HOME", "pattern": "squat", "difficulty": "medium",
        "duration_type": "reps", "default_value": 15,
        "met": 5.0, "muscles": ["quadriceps", "glutes", "hamstrings"],
        "obese": True, "elderly": False,
        "instructions": "Stand feet shoulder-width apart. Lower hips back and down until thighs parallel to floor. Keep chest up, knees tracking over toes. Push through heels to return."
    },
    {
        "name": "Bulgarian Split Squat",
        "category": "HOME", "pattern": "squat", "difficulty": "hard",
        "duration_type": "reps", "default_value": 10,
        "met": 6.0, "muscles": ["quadriceps", "glutes", "hip_flexors"],
        "obese": False, "elderly": False,
        "instructions": "Stand 2 feet in front of a chair. Rest rear foot on chair. Lower front knee toward floor keeping torso upright. Push through front heel to rise."
    },

    # ══════════════════════════════════════════════════════
    # LUNGE PATTERN — 3 levels
    # ══════════════════════════════════════════════════════
    {
        "name": "Standing Lunge Hold",
        "category": "HOME", "pattern": "lunge", "difficulty": "easy",
        "duration_type": "duration_seconds", "default_value": 15,
        "met": 3.0, "muscles": ["quadriceps", "glutes"],
        "obese": False, "elderly": True,
        "instructions": "Step one foot forward. Lower back knee toward ground until both knees at 90 degrees. Hold position. Keep front knee above ankle."
    },
    {
        "name": "Walking Lunge",
        "category": "HOME", "pattern": "lunge", "difficulty": "medium",
        "duration_type": "reps", "default_value": 12,
        "met": 4.5, "muscles": ["quadriceps", "glutes", "hamstrings"],
        "obese": False, "elderly": False,
        "instructions": "Step forward into lunge position. Instead of returning, bring rear foot forward past front foot into next lunge. Continue alternating legs across the room."
    },
    {
        "name": "Reverse Lunge with Knee Drive",
        "category": "HOME", "pattern": "lunge", "difficulty": "hard",
        "duration_type": "reps", "default_value": 10,
        "met": 5.5, "muscles": ["quadriceps", "glutes", "hip_flexors", "core"],
        "obese": False, "elderly": False,
        "instructions": "Step one foot back into lunge. As you rise, drive the rear knee forward and up toward chest explosively. Control the movement and step back."
    },

    # ══════════════════════════════════════════════════════
    # PUSH PATTERN — 3 levels
    # ══════════════════════════════════════════════════════
    {
        "name": "Wall Push-Up",
        "category": "HOME", "pattern": "push", "difficulty": "easy",
        "duration_type": "reps", "default_value": 15,
        "met": 3.5, "muscles": ["chest", "shoulders", "triceps"],
        "obese": True, "elderly": True,
        "instructions": "Stand arm's length from wall. Place palms flat on wall at shoulder height. Bend elbows to bring chest toward wall. Push back to start. Keep body straight throughout."
    },
    {
        "name": "Knee Push-Up",
        "category": "HOME", "pattern": "push", "difficulty": "medium",
        "duration_type": "reps", "default_value": 12,
        "met": 4.0, "muscles": ["chest", "shoulders", "triceps"],
        "obese": True, "elderly": False,
        "instructions": "Start on hands and knees. Hands shoulder-width apart. Lower chest toward floor bending elbows. Keep core tight. Push back up. Hips should not sag."
    },
    {
        "name": "Full Push-Up",
        "category": "HOME", "pattern": "push", "difficulty": "hard",
        "duration_type": "reps", "default_value": 15,
        "met": 5.0, "muscles": ["chest", "shoulders", "triceps", "core"],
        "obese": False, "elderly": False,
        "instructions": "Start in plank position, hands shoulder-width apart. Lower chest to floor by bending elbows at 45-degree angle. Push through palms to return. Keep body rigid throughout."
    },

    # ══════════════════════════════════════════════════════
    # PULL PATTERN — 3 levels (bodyweight)
    # ══════════════════════════════════════════════════════
    {
        "name": "Doorframe Row",
        "category": "HOME", "pattern": "pull", "difficulty": "easy",
        "duration_type": "reps", "default_value": 12,
        "met": 3.0, "muscles": ["back", "biceps"],
        "obese": True, "elderly": True,
        "instructions": "Stand in doorframe, grip both sides at hip height. Lean back with straight body. Pull chest toward doorframe squeezing shoulder blades. The more you lean, the harder it gets."
    },
    {
        "name": "Table Row",
        "category": "HOME", "pattern": "pull", "difficulty": "medium",
        "duration_type": "reps", "default_value": 10,
        "met": 4.0, "muscles": ["back", "biceps", "rear_deltoids"],
        "obese": False, "elderly": False,
        "instructions": "Lie under sturdy table. Grip edge with overhand grip. Keep body straight from head to heels. Pull chest up to table squeezing back. Lower with control."
    },
    {
        "name": "Inverted Row (Feet Elevated)",
        "category": "HOME", "pattern": "pull", "difficulty": "hard",
        "duration_type": "reps", "default_value": 10,
        "met": 5.0, "muscles": ["back", "biceps", "rear_deltoids", "core"],
        "obese": False, "elderly": False,
        "instructions": "Set up as table row but place feet on chair. Body is now more horizontal making it harder. Pull chest to table with full body rigid. The more horizontal, the more challenging."
    },

    # ══════════════════════════════════════════════════════
    # HINGE PATTERN (hip hinge / glute dominant)
    # ══════════════════════════════════════════════════════
    {
        "name": "Glute Bridge",
        "category": "HOME", "pattern": "hinge", "difficulty": "easy",
        "duration_type": "reps", "default_value": 15,
        "met": 3.0, "muscles": ["glutes", "hamstrings", "lower_back"],
        "obese": True, "elderly": True,
        "instructions": "Lie on back, knees bent, feet flat on floor. Push through heels to lift hips until body forms straight line from shoulders to knees. Squeeze glutes at top. Lower slowly."
    },
    {
        "name": "Single-Leg Glute Bridge",
        "category": "HOME", "pattern": "hinge", "difficulty": "medium",
        "duration_type": "reps", "default_value": 10,
        "met": 3.8, "muscles": ["glutes", "hamstrings", "core"],
        "obese": False, "elderly": False,
        "instructions": "Lie on back, one knee bent foot flat, other leg extended. Push through planted foot to raise hips. Keep hips level. Extended leg stays straight and parallel to thigh of bent leg."
    },
    {
        "name": "Romanian Deadlift (No Weight)",
        "category": "HOME", "pattern": "hinge", "difficulty": "hard",
        "duration_type": "reps", "default_value": 12,
        "met": 5.0, "muscles": ["hamstrings", "glutes", "lower_back"],
        "obese": False, "elderly": False,
        "instructions": "Stand with feet hip-width. Hinge at hips pushing them back while keeping back flat and knees slightly bent. Lower torso until you feel hamstring stretch. Drive hips forward to return upright."
    },

    # ══════════════════════════════════════════════════════
    # CORE PATTERN
    # ══════════════════════════════════════════════════════
    {
        "name": "Dead Bug",
        "category": "HOME", "pattern": "core", "difficulty": "easy",
        "duration_type": "reps", "default_value": 8,
        "met": 3.0, "muscles": ["core", "transverse_abdominis"],
        "obese": True, "elderly": True,
        "instructions": "Lie on back, arms extended to ceiling, knees bent 90 degrees above hips. Slowly lower opposite arm and leg toward floor while keeping lower back pressed into floor. Return and switch sides."
    },
    {
        "name": "Plank",
        "category": "HOME", "pattern": "core", "difficulty": "medium",
        "duration_type": "duration_seconds", "default_value": 30,
        "met": 4.0, "muscles": ["core", "shoulders", "glutes"],
        "obese": False, "elderly": False,
        "instructions": "Forearms on floor, elbows under shoulders. Toes on floor. Body forms straight line from head to heels. Brace core like bracing for a punch. Don't let hips sag or rise."
    },
    {
        "name": "Hollow Body Hold",
        "category": "HOME", "pattern": "core", "difficulty": "hard",
        "duration_type": "duration_seconds", "default_value": 20,
        "met": 4.5, "muscles": ["core", "hip_flexors", "transverse_abdominis"],
        "obese": False, "elderly": False,
        "instructions": "Lie on back, press lower back into floor. Lift shoulders and legs off floor. Arms extended overhead. Body forms a slight banana curve. Hold while breathing steadily."
    },

    # ══════════════════════════════════════════════════════
    # CARDIO — LOW INTENSITY
    # ══════════════════════════════════════════════════════
    {
        "name": "Slow Walk",
        "category": "OUTDOOR", "pattern": "cardio_low", "difficulty": "easy",
        "duration_type": "duration_seconds", "default_value": 1800,
        "met": 2.5, "muscles": ["legs", "cardiovascular"],
        "obese": True, "elderly": True,
        "instructions": "Walk at a slow, comfortable pace. Focus on posture — head up, shoulders back, arms swinging naturally. Aim for 30 minutes. Good conversation pace."
    },
    {
        "name": "Brisk Walk",
        "category": "OUTDOOR", "pattern": "cardio_low", "difficulty": "medium",
        "duration_type": "duration_seconds", "default_value": 1800,
        "met": 3.5, "muscles": ["legs", "cardiovascular"],
        "obese": True, "elderly": True,
        "instructions": "Walk at a pace where you can talk but feel slightly breathless. Aim for 100-120 steps per minute. Swing arms actively. Target 30 minutes."
    },
    {
        "name": "Power Walk",
        "category": "OUTDOOR", "pattern": "cardio_low", "difficulty": "hard",
        "duration_type": "duration_seconds", "default_value": 2400,
        "met": 4.5, "muscles": ["legs", "glutes", "cardiovascular"],
        "obese": False, "elderly": False,
        "instructions": "Walk as fast as possible without running. Exaggerate arm swing. Push off strongly with each step. Aim for 120-140 steps per minute. Target 40 minutes."
    },

    # ══════════════════════════════════════════════════════
    # CARDIO — MEDIUM INTENSITY
    # ══════════════════════════════════════════════════════
    {
        "name": "Walk-Jog Intervals",
        "category": "OUTDOOR", "pattern": "cardio_medium", "difficulty": "easy",
        "duration_type": "duration_seconds", "default_value": 1800,
        "met": 5.0, "muscles": ["legs", "cardiovascular"],
        "obese": False, "elderly": False,
        "instructions": "Alternate 2 minutes walking with 1 minute jogging. As fitness improves, increase jogging intervals and decrease walking. Total 30 minutes."
    },
    {
        "name": "Steady Jog",
        "category": "OUTDOOR", "pattern": "cardio_medium", "difficulty": "medium",
        "duration_type": "duration_seconds", "default_value": 1800,
        "met": 7.0, "muscles": ["legs", "cardiovascular", "core"],
        "obese": False, "elderly": False,
        "instructions": "Jog at a pace you can sustain for 20-30 minutes. Land midfoot not heel. Slight forward lean. Arms at 90 degrees. Breathe rhythmically — inhale 2 steps, exhale 2 steps."
    },
    {
        "name": "Cycling — Moderate",
        "category": "OUTDOOR", "pattern": "cardio_medium", "difficulty": "medium",
        "duration_type": "duration_seconds", "default_value": 2400,
        "met": 6.8, "muscles": ["quadriceps", "hamstrings", "glutes", "cardiovascular"],
        "obese": False, "elderly": False,
        "instructions": "Cycle at a moderate pace on flat terrain. Cadence around 80-90 RPM. Keep back straight, slight bend in elbows. 40 minutes at conversational intensity."
    },
    {
        "name": "Jump Rope — Moderate",
        "category": "HOME", "pattern": "cardio_medium", "difficulty": "medium",
        "duration_type": "duration_seconds", "default_value": 600,
        "met": 8.8, "muscles": ["calves", "shoulders", "cardiovascular"],
        "obese": False, "elderly": False,
        "instructions": "Jump with both feet together, turning rope with wrists not arms. Land softly on balls of feet. Jump only high enough to clear rope (2-3 cm). Start with 30 second intervals if needed."
    },

    # ══════════════════════════════════════════════════════
    # CARDIO — HIGH INTENSITY
    # ══════════════════════════════════════════════════════
    {
        "name": "Running",
        "category": "OUTDOOR", "pattern": "cardio_high", "difficulty": "medium",
        "duration_type": "duration_seconds", "default_value": 1800,
        "met": 9.8, "muscles": ["legs", "core", "cardiovascular"],
        "obese": False, "elderly": False,
        "instructions": "Run at a challenging but sustainable pace. Land midfoot. Lean slightly forward from ankles not waist. Relax shoulders and hands. Target 30 minutes or 5km."
    },
    {
        "name": "Interval Running (HIIT)",
        "category": "OUTDOOR", "pattern": "cardio_high", "difficulty": "hard",
        "duration_type": "duration_seconds", "default_value": 1200,
        "met": 12.0, "muscles": ["legs", "core", "cardiovascular"],
        "obese": False, "elderly": False,
        "instructions": "Sprint 30 seconds at maximum effort, walk 90 seconds to recover. Repeat 6-8 times. Total 20 minutes. Warm up 5 minutes walking before starting."
    },
    {
        "name": "Cycling — Fast",
        "category": "OUTDOOR", "pattern": "cardio_high", "difficulty": "hard",
        "duration_type": "duration_seconds", "default_value": 1800,
        "met": 10.0, "muscles": ["quadriceps", "hamstrings", "glutes", "cardiovascular"],
        "obese": False, "elderly": False,
        "instructions": "Cycle at high intensity — hills or fast flat pace. Cadence 90-100 RPM. Push yourself to the point where speaking full sentences is difficult. 30 minutes."
    },

    # ══════════════════════════════════════════════════════
    # JUMP PATTERN
    # ══════════════════════════════════════════════════════
    {
        "name": "Low Step Touch",
        "category": "HOME", "pattern": "jump", "difficulty": "easy",
        "duration_type": "duration_seconds", "default_value": 60,
        "met": 4.0, "muscles": ["legs", "cardiovascular"],
        "obese": False, "elderly": True,
        "instructions": "Step side to side touching floor with fingertips each time. No jumping — feet always have one on ground. Fast enough to elevate heart rate. Good low-impact alternative."
    },
    {
        "name": "Jumping Jacks",
        "category": "HOME", "pattern": "jump", "difficulty": "medium",
        "duration_type": "reps", "default_value": 30,
        "met": 8.0, "muscles": ["legs", "shoulders", "cardiovascular"],
        "obese": False, "elderly": False,
        "instructions": "Start feet together arms at sides. Jump feet out wide while raising arms overhead. Jump back to start. Land softly with slight knee bend. Keep rhythm consistent."
    },
    {
        "name": "Burpee",
        "category": "HOME", "pattern": "jump", "difficulty": "hard",
        "duration_type": "reps", "default_value": 10,
        "met": 12.0, "muscles": ["full_body", "cardiovascular"],
        "obese": False, "elderly": False,
        "instructions": "Stand, drop hands to floor, jump or step feet back to plank, do push-up, jump feet to hands, then jump up with arms overhead. One fluid movement. Scale by removing push-up or jump."
    },

    # ══════════════════════════════════════════════════════
    # STRETCH / MOBILITY
    # ══════════════════════════════════════════════════════
    {
        "name": "Standing Forward Fold",
        "category": "HOME", "pattern": "stretch", "difficulty": "easy",
        "duration_type": "duration_seconds", "default_value": 30,
        "met": 2.0, "muscles": ["hamstrings", "lower_back", "calves"],
        "obese": True, "elderly": True,
        "instructions": "Stand feet hip-width. Hinge at hips and let torso hang down toward floor. Grab elbows or let arms dangle. Bend knees slightly if needed. Breathe into the stretch."
    },
    {
        "name": "World's Greatest Stretch",
        "category": "HOME", "pattern": "stretch", "difficulty": "medium",
        "duration_type": "reps", "default_value": 5,
        "met": 2.5, "muscles": ["hip_flexors", "thoracic_spine", "hamstrings", "groin"],
        "obese": False, "elderly": False,
        "instructions": "Step into lunge. Place same-side hand inside front foot. Rotate thoracic spine reaching opposite arm to ceiling. Hold 2 seconds. Return and switch sides. Best full-body stretch."
    },
    {
        "name": "90/90 Hip Stretch",
        "category": "HOME", "pattern": "stretch", "difficulty": "hard",
        "duration_type": "duration_seconds", "default_value": 60,
        "met": 2.0, "muscles": ["hip_external_rotators", "hip_internal_rotators", "glutes"],
        "obese": False, "elderly": False,
        "instructions": "Sit with front leg at 90 degrees in front, rear leg at 90 degrees to side. Keep both knees at 90 degrees. Sit tall and lean over front shin. Switch sides."
    },

    # ══════════════════════════════════════════════════════
    # BALANCE
    # ══════════════════════════════════════════════════════
    {
        "name": "Single Leg Stand",
        "category": "HOME", "pattern": "balance", "difficulty": "easy",
        "duration_type": "duration_seconds", "default_value": 20,
        "met": 2.0, "muscles": ["ankle_stabilizers", "core"],
        "obese": True, "elderly": True,
        "instructions": "Stand on one leg near a wall for safety. Hold for 20-30 seconds. Progress by closing eyes or standing on a folded towel. Switch legs. Good for injury prevention and fall prevention."
    },
    {
        "name": "Single Leg Deadlift",
        "category": "HOME", "pattern": "balance", "difficulty": "medium",
        "duration_type": "reps", "default_value": 8,
        "met": 3.5, "muscles": ["hamstrings", "glutes", "core", "ankle_stabilizers"],
        "obese": False, "elderly": False,
        "instructions": "Stand on one leg, slight bend in knee. Hinge forward at hip raising rear leg behind you until torso and leg are parallel to floor. Return to standing. Keep hips square."
    },
    {
        "name": "Pistol Squat (Assisted)",
        "category": "HOME", "pattern": "balance", "difficulty": "hard",
        "duration_type": "reps", "default_value": 5,
        "met": 6.0, "muscles": ["quadriceps", "glutes", "core", "ankle_stabilizers"],
        "obese": False, "elderly": False,
        "instructions": "Hold doorframe or TRX for balance. Stand on one leg, other leg extended forward. Slowly lower on single leg as deep as possible. Push through heel to rise. Use support as needed."
    },

    # ══════════════════════════════════════════════════════
    # ADDITIONAL HOME EXERCISES
    # ══════════════════════════════════════════════════════
    {
        "name": "Calf Raise",
        "category": "HOME", "pattern": "squat", "difficulty": "easy",
        "duration_type": "reps", "default_value": 20,
        "met": 2.5, "muscles": ["calves"],
        "obese": True, "elderly": True,
        "instructions": "Stand with feet hip-width, hold wall lightly for balance. Rise up onto balls of feet as high as possible. Lower slowly. Full range of motion. Progress to single leg."
    },
    {
        "name": "Step-Up",
        "category": "HOME", "pattern": "squat", "difficulty": "medium",
        "duration_type": "reps", "default_value": 12,
        "met": 5.0, "muscles": ["quadriceps", "glutes", "hamstrings"],
        "obese": False, "elderly": False,
        "instructions": "Stand in front of sturdy chair or step. Step one foot up, push through that heel to bring both feet onto step. Step back down leading with same foot. Complete reps then switch."
    },
    {
        "name": "Tricep Dips",
        "category": "HOME", "pattern": "push", "difficulty": "medium",
        "duration_type": "reps", "default_value": 12,
        "met": 4.5, "muscles": ["triceps", "shoulders"],
        "obese": False, "elderly": False,
        "instructions": "Sit on edge of sturdy chair. Hands gripping seat beside hips. Slide off chair and lower body by bending elbows to 90 degrees. Push back up. Keep back close to chair."
    },
    {
        "name": "Superman Hold",
        "category": "HOME", "pattern": "hinge", "difficulty": "easy",
        "duration_type": "duration_seconds", "default_value": 15,
        "met": 2.5, "muscles": ["lower_back", "glutes", "hamstrings"],
        "obese": True, "elderly": True,
        "instructions": "Lie face down, arms extended overhead. Simultaneously lift arms, chest, and legs off floor. Hold for 2-3 seconds at top squeezing glutes. Lower slowly. Keep neck neutral."
    },
    {
        "name": "Bear Crawl",
        "category": "HOME", "pattern": "core", "difficulty": "hard",
        "duration_type": "duration_seconds", "default_value": 30,
        "met": 7.0, "muscles": ["core", "shoulders", "quadriceps", "cardiovascular"],
        "obese": False, "elderly": False,
        "instructions": "Start on hands and knees, lift knees 2 inches off floor. Move opposite hand and foot forward simultaneously keeping hips low and back flat. Move forward then backward."
    },
    {
        "name": "Mountain Climbers",
        "category": "HOME", "pattern": "cardio_medium", "difficulty": "hard",
        "duration_type": "duration_seconds", "default_value": 30,
        "met": 8.0, "muscles": ["core", "hip_flexors", "cardiovascular"],
        "obese": False, "elderly": False,
        "instructions": "Start in push-up position. Drive one knee toward chest, then quickly switch legs as if running horizontally. Keep hips level and core tight. The faster you go, the more cardio benefit."
    },
    {
        "name": "Lateral Band Walk (No Band)",
        "category": "HOME", "pattern": "squat", "difficulty": "easy",
        "duration_type": "reps", "default_value": 15,
        "met": 3.5, "muscles": ["glutes_medius", "abductors"],
        "obese": True, "elderly": True,
        "instructions": "Stand in slight squat position. Step sideways keeping feet parallel and maintaining squat depth. Take 10 steps right then 10 steps left. Keep tension in outer hips throughout."
    },
    {
        "name": "Inchworm",
        "category": "HOME", "pattern": "stretch", "difficulty": "medium",
        "duration_type": "reps", "default_value": 8,
        "met": 3.5, "muscles": ["hamstrings", "core", "shoulders"],
        "obese": False, "elderly": False,
        "instructions": "Stand tall, hinge at hips placing hands on floor. Walk hands forward to plank position. Do a push-up (optional). Walk hands back to feet. Stand. This is one rep."
    },
    {
        "name": "Hip Circle",
        "category": "HOME", "pattern": "stretch", "difficulty": "easy",
        "duration_type": "reps", "default_value": 10,
        "met": 2.0, "muscles": ["hip_flexors", "glutes", "lower_back"],
        "obese": True, "elderly": True,
        "instructions": "Stand feet shoulder-width, hands on hips. Make large slow circles with your hips — 10 clockwise, 10 counterclockwise. Great warm-up or cool-down movement."
    },
    {
        "name": "Donkey Kick",
        "category": "HOME", "pattern": "hinge", "difficulty": "easy",
        "duration_type": "reps", "default_value": 15,
        "met": 3.0, "muscles": ["glutes", "hamstrings"],
        "obese": True, "elderly": True,
        "instructions": "On hands and knees, back flat. Keeping knee bent 90 degrees, raise one leg pushing heel toward ceiling. Squeeze glute at top. Lower without touching floor. Complete all reps then switch."
    },
    {
        "name": "Fire Hydrant",
        "category": "HOME", "pattern": "hinge", "difficulty": "easy",
        "duration_type": "reps", "default_value": 15,
        "met": 3.0, "muscles": ["glutes_medius", "hip_abductors"],
        "obese": True, "elderly": True,
        "instructions": "On hands and knees, back flat. Keeping knee bent, raise one leg out to side like a dog at a fire hydrant. Keep hips level — don't tilt to the side. Squeeze at top."
    },
    {
        "name": "Pike Push-Up",
        "category": "HOME", "pattern": "push", "difficulty": "hard",
        "duration_type": "reps", "default_value": 8,
        "met": 4.5, "muscles": ["shoulders", "triceps", "upper_back"],
        "obese": False, "elderly": False,
        "instructions": "Start in downward dog position — hips high, forming inverted V. Bend elbows lowering crown of head toward floor between hands. Push back up. Targets shoulders like an overhead press."
    },
    {
        "name": "Side Plank",
        "category": "HOME", "pattern": "core", "difficulty": "medium",
        "duration_type": "duration_seconds", "default_value": 20,
        "met": 3.5, "muscles": ["obliques", "core", "glutes"],
        "obese": False, "elderly": False,
        "instructions": "Lie on side, forearm on floor elbow under shoulder. Stack feet. Lift hips until body forms straight line. Hold without letting hips drop. Can be done from knees to make easier."
    },
    {
        "name": "Lying Leg Raise",
        "category": "HOME", "pattern": "core", "difficulty": "medium",
        "duration_type": "reps", "default_value": 12,
        "met": 3.5, "muscles": ["lower_abs", "hip_flexors"],
        "obese": False, "elderly": False,
        "instructions": "Lie on back, hands under lower back for support. Keep legs straight and raise until vertical. Lower slowly without letting heels touch floor. Keep lower back pressed down."
    },
    {
        "name": "Outdoor Stair Climb",
        "category": "OUTDOOR", "pattern": "cardio_medium", "difficulty": "medium",
        "duration_type": "duration_seconds", "default_value": 900,
        "met": 8.0, "muscles": ["quadriceps", "glutes", "calves", "cardiovascular"],
        "obese": False, "elderly": False,
        "instructions": "Find outdoor stairs (park, stadium, building exterior). Walk or run up, walk down to recover. 15 minutes continuous. Excellent calorie burn and lower body strengthener."
    },
    {
        "name": "Cycling — Easy",
        "category": "OUTDOOR", "pattern": "cardio_low", "difficulty": "easy",
        "duration_type": "duration_seconds", "default_value": 1800,
        "met": 4.0, "muscles": ["quadriceps", "hamstrings", "cardiovascular"],
        "obese": True, "elderly": True,
        "instructions": "Cycle at a leisurely pace on flat terrain. Comfortable enough to hold a conversation. 30 minutes. Excellent low-impact option for those with joint issues."
    },
    {
        "name": "Yoga — Sun Salutation",
        "category": "HOME", "pattern": "stretch", "difficulty": "medium",
        "duration_type": "reps", "default_value": 5,
        "met": 3.0, "muscles": ["full_body", "cardiovascular"],
        "obese": False, "elderly": False,
        "instructions": "12-pose flowing sequence: Mountain pose → forward fold → halfway lift → plank → chaturanga → upward dog → downward dog → step forward → halfway lift → forward fold → mountain. 5 rounds."
    },
    {
        "name": "Cat-Cow Stretch",
        "category": "HOME", "pattern": "stretch", "difficulty": "easy",
        "duration_type": "reps", "default_value": 10,
        "met": 1.8, "muscles": ["spine", "lower_back", "core"],
        "obese": True, "elderly": True,
        "instructions": "On hands and knees. Inhale — drop belly toward floor, lift chest and tailbone (cow). Exhale — round spine toward ceiling, tuck chin and tailbone (cat). Flow slowly between positions."
    },
    {
        "name": "Child's Pose",
        "category": "HOME", "pattern": "stretch", "difficulty": "easy",
        "duration_type": "duration_seconds", "default_value": 30,
        "met": 1.5, "muscles": ["lower_back", "hips", "thoracic_spine"],
        "obese": True, "elderly": True,
        "instructions": "Kneel and sit back on heels. Fold forward stretching arms out in front or alongside body. Rest forehead on floor. Breathe deeply into lower back. Hold 30-60 seconds."
    },
    {
        "name": "Neck Rolls",
        "category": "HOME", "pattern": "stretch", "difficulty": "easy",
        "duration_type": "reps", "default_value": 5,
        "met": 1.5, "muscles": ["neck", "upper_trapezius"],
        "obese": True, "elderly": True,
        "instructions": "Sit or stand tall. Slowly drop chin to chest. Roll ear to shoulder, back, other shoulder, then chin to chest again. Make slow, controlled half circles front only (avoid full circles back)."
    },
    {
        "name": "Box Breathing / Breath Work",
        "category": "HOME", "pattern": "stretch", "difficulty": "easy",
        "duration_type": "duration_seconds", "default_value": 180,
        "met": 1.2, "muscles": ["diaphragm", "parasympathetic_nervous_system"],
        "obese": True, "elderly": True,
        "instructions": "Sit comfortably. Inhale 4 counts → hold 4 counts → exhale 4 counts → hold 4 counts. Repeat 5-10 cycles. Activates parasympathetic system, reduces cortisol. Good cool-down or morning practice."
    },
]

# ── PROGRESSIONS ──────────────────────────────────────────────────────────────
# Maps each movement pattern to easy/medium/hard exercise names
PROGRESSIONS = {
    "squat":        ("Wall Sit",              "Bodyweight Squat",            "Bulgarian Split Squat"),
    "lunge":        ("Standing Lunge Hold",   "Walking Lunge",               "Reverse Lunge with Knee Drive"),
    "push":         ("Wall Push-Up",          "Knee Push-Up",                "Full Push-Up"),
    "pull":         ("Doorframe Row",         "Table Row",                   "Inverted Row (Feet Elevated)"),
    "hinge":        ("Glute Bridge",          "Single-Leg Glute Bridge",     "Romanian Deadlift (No Weight)"),
    "core":         ("Dead Bug",              "Plank",                       "Hollow Body Hold"),
    "cardio_low":   ("Slow Walk",             "Brisk Walk",                  "Power Walk"),
    "cardio_medium":("Walk-Jog Intervals",    "Steady Jog",                  "Mountain Climbers"),
    "cardio_high":  ("Walk-Jog Intervals",    "Running",                     "Interval Running (HIIT)"),
    "jump":         ("Low Step Touch",        "Jumping Jacks",               "Burpee"),
    "stretch":      ("Cat-Cow Stretch",       "World's Greatest Stretch",    "90/90 Hip Stretch"),
    "balance":      ("Single Leg Stand",      "Single Leg Deadlift",         "Pistol Squat (Assisted)"),
}

def seed_exercises():
    cat_ids = get_category_ids()
    print(f"  Categories: {cat_ids}")

    # Insert all exercises
    exercise_rows = []
    for ex in EXERCISES:
        cat_id = cat_ids.get(ex["category"])
        if not cat_id:
            print(f"  [!] No category ID for {ex['category']}")
            continue
        exercise_rows.append({
            "name":              ex["name"],
            "category_id":      cat_id,
            "movement_pattern": ex["pattern"],
            "difficulty":       ex["difficulty"],
            "duration_type":    ex["duration_type"],
            "default_value":    ex["default_value"],
            "met_value":        ex["met"],
            "muscle_groups":    ex["muscles"],
            "suitable_for_obese":   ex["obese"],
            "suitable_for_elderly": ex["elderly"],
            "description":     ex["instructions"],
            "lottie_url":       None,
            "is_active":        True,
        })

    print(f"  Inserting {len(exercise_rows)} exercises...")
    BATCH = 20
    inserted = []
    for i in range(0, len(exercise_rows), BATCH):
        batch = exercise_rows[i:i+BATCH]
        r = requests.post(
            f"{SUPABASE_URL}/rest/v1/exercises",
            headers=HEADERS, json=batch, timeout=30
        )
        if r.status_code in (200, 201):
            inserted.extend(r.json())
            print(f"  Exercises: {min(i+BATCH, len(exercise_rows))}/{len(exercise_rows)}...", end="\r")
        else:
            print(f"\n  [X] {r.status_code}: {r.text[:200]}")

    print(f"\n  [+] {len(inserted)} exercises inserted")

    # Build name → id map
    name_to_id = {ex["name"]: ex["id"] for ex in inserted if "id" in ex}

    # Insert progressions
    prog_rows = []
    for pattern, (easy, medium, hard) in PROGRESSIONS.items():
        easy_id   = name_to_id.get(easy)
        medium_id = name_to_id.get(medium)
        hard_id   = name_to_id.get(hard)
        if not all([easy_id, medium_id, hard_id]):
            print(f"  [!] Missing exercise for pattern {pattern}: easy={easy_id}, medium={medium_id}, hard={hard_id}")
            continue
        # Get muscle groups from the easy exercise as representative
        muscle_map = {ex["name"]: ex["muscles"] for ex in EXERCISES}
        muscles = muscle_map.get(easy, ["full_body"])
        prog_rows.append({
            "movement_pattern":   pattern,
            "easy_exercise_id":   easy_id,
            "medium_exercise_id": medium_id,
            "hard_exercise_id":   hard_id,
            "muscle_groups":      muscles,
        })

    print(f"  Inserting {len(prog_rows)} progressions...")
    r = requests.post(
        f"{SUPABASE_URL}/rest/v1/exercise_progressions",
        headers=HEADERS, json=prog_rows, timeout=30
    )
    if r.status_code in (200, 201):
        print(f"  [+] {len(prog_rows)} progressions inserted")
    else:
        print(f"  [X] {r.status_code}: {r.text[:200]}")

    # Summary
    print("\n  Exercise library summary:")
    patterns = {}
    for ex in EXERCISES:
        p = ex["pattern"]
        patterns[p] = patterns.get(p, 0) + 1
    for p, count in sorted(patterns.items()):
        print(f"    {p:<20} {count} exercises")

print("\n" + "="*50)
print("  VITAE — Exercise Library Seed")
print("="*50 + "\n")
seed_exercises()
print("\n  Exercise seeding complete.\n")
