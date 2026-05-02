-- ============================================================
-- VITAE — Schema Addition v2.0
-- New tables: Recipes, Equipment, Meat Preferences,
--             Medical Conditions, Exercise Contraindications
-- Run AFTER the original schema.sql
-- ============================================================


-- ============================================================
-- SECTION 13: RECIPES
-- Actual dishes people eat — not raw ingredients.
-- Calories calculated from ingredients at import time.
-- Sources: USDA FNDDS + manually added regional dishes.
-- ============================================================

-- 13A. Cooking equipment reference
CREATE TABLE cooking_equipment (
    id          SERIAL PRIMARY KEY,
    code        TEXT NOT NULL UNIQUE,
    name        TEXT NOT NULL,
    description TEXT NOT NULL,
    is_common   BOOLEAN DEFAULT true   -- common = shown first in onboarding
);

INSERT INTO cooking_equipment (code, name, description, is_common) VALUES
('GAS_STOVE',   'Gas stove',        'Hob with gas burners. Most common in India and Asia.',              true),
('ELEC_STOVE',  'Electric stove',   'Electric or ceramic hob.',                                          true),
('INDUCTION',   'Induction cooktop','Induction-compatible cookware required.',                            true),
('MICROWAVE',   'Microwave',        'For reheating and simple cooking.',                                  true),
('OVEN',        'Oven',             'Baking, roasting, grilling.',                                        true),
('AIR_FRYER',   'Air fryer',        'Low-oil frying and roasting.',                                       false),
('PRESSURE',    'Pressure cooker',  'Fast cooking for dals, rice, meat.',                                 true),
('BLENDER',     'Blender/Mixie',    'Smoothies, chutneys, soups.',                                        true),
('NO_COOK',     'No cooking',       'Only ready-to-eat foods. Hostel, travel, or no kitchen access.',     true);


-- 13B. Master recipe library
CREATE TABLE recipes (
    id                  SERIAL PRIMARY KEY,
    source_id           INTEGER REFERENCES data_sources(id),
    source_recipe_id    TEXT,                       -- ID in source database if imported
    name                TEXT NOT NULL,
    name_local          JSONB DEFAULT '{}',         -- local language names
    description         TEXT,
    cuisine_type        TEXT,                       -- 'south_indian', 'east_african', 'mexican' etc.
    meal_type           TEXT[] DEFAULT '{}',        -- ['breakfast','lunch','dinner','snack']

    -- Difficulty
    difficulty          TEXT NOT NULL DEFAULT 'medium'
                            CHECK (difficulty IN ('easy','medium','hard')),
    -- Time
    prep_time_mins      INTEGER,
    cook_time_mins      INTEGER,
    total_time_mins     INTEGER GENERATED ALWAYS AS (
        COALESCE(prep_time_mins, 0) + COALESCE(cook_time_mins, 0)
    ) STORED,

    -- Serving
    servings            INTEGER NOT NULL DEFAULT 1,
    serving_size_g      INTEGER,                    -- grams per serving

    -- Nutrition per serving (pre-calculated from ingredients)
    calories_per_serving    NUMERIC(8,2),
    protein_per_serving     NUMERIC(8,3),
    carbs_per_serving       NUMERIC(8,3),
    fat_per_serving         NUMERIC(8,3),
    fibre_per_serving       NUMERIC(8,3),

    -- Cost estimate per serving (calculated from ingredient prices)
    estimated_cost_usd      NUMERIC(8,4),           -- base cost in USD

    -- Instructions
    instructions        TEXT,                       -- step by step cooking instructions

    -- Flags
    is_vegetarian       BOOLEAN DEFAULT false,
    is_vegan            BOOLEAN DEFAULT false,
    is_gluten_free      BOOLEAN DEFAULT false,
    is_active           BOOLEAN DEFAULT true,

    created_at          TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_recipes_cuisine ON recipes(cuisine_type);
CREATE INDEX idx_recipes_difficulty ON recipes(difficulty);
CREATE INDEX idx_recipes_meal_type ON recipes USING gin(meal_type);


-- 13C. Recipe ingredients
-- Links recipe → food with quantity
CREATE TABLE recipe_ingredients (
    id              SERIAL PRIMARY KEY,
    recipe_id       INTEGER NOT NULL REFERENCES recipes(id) ON DELETE CASCADE,
    food_id         INTEGER NOT NULL REFERENCES foods(id),
    quantity_g      NUMERIC(8,2) NOT NULL,          -- grams of this ingredient per recipe
    is_optional     BOOLEAN DEFAULT false,
    notes           TEXT,                           -- e.g. "finely chopped", "cooked"

    UNIQUE(recipe_id, food_id)
);

CREATE INDEX idx_recipe_ingr_recipe ON recipe_ingredients(recipe_id);
CREATE INDEX idx_recipe_ingr_food ON recipe_ingredients(food_id);


-- 13D. Required equipment per recipe
CREATE TABLE recipe_equipment (
    id              SERIAL PRIMARY KEY,
    recipe_id       INTEGER NOT NULL REFERENCES recipes(id) ON DELETE CASCADE,
    equipment_id    INTEGER NOT NULL REFERENCES cooking_equipment(id),
    is_required     BOOLEAN DEFAULT true,           -- false = helpful but not essential

    UNIQUE(recipe_id, equipment_id)
);


-- 13E. User's available equipment
CREATE TABLE user_equipment (
    id              SERIAL PRIMARY KEY,
    user_id         UUID NOT NULL REFERENCES user_profiles(id) ON DELETE CASCADE,
    equipment_id    INTEGER NOT NULL REFERENCES cooking_equipment(id),
    has_it          BOOLEAN DEFAULT true,

    UNIQUE(user_id, equipment_id)
);


-- Update meal_plan_items to support recipes
ALTER TABLE meal_plan_items
    ADD COLUMN IF NOT EXISTS recipe_id INTEGER REFERENCES recipes(id);


-- ============================================================
-- SECTION 14: DIETARY PREFERENCES (GRANULAR)
-- Beyond veg/non-veg — specific meat type preferences
-- and religious/personal restrictions.
-- ============================================================

-- 14A. Meat type preferences per user
-- Only relevant for non-vegetarian users.
-- Defaults to all allowed — user removes what they don't eat.
CREATE TABLE user_meat_preferences (
    id              SERIAL PRIMARY KEY,
    user_id         UUID NOT NULL REFERENCES user_profiles(id) ON DELETE CASCADE UNIQUE,

    -- Each boolean = user CAN eat this
    eats_beef       BOOLEAN DEFAULT true,
    eats_pork       BOOLEAN DEFAULT true,
    eats_chicken    BOOLEAN DEFAULT true,
    eats_mutton     BOOLEAN DEFAULT true,   -- lamb/goat
    eats_seafood    BOOLEAN DEFAULT true,
    eats_eggs       BOOLEAN DEFAULT true,
    eats_other_meat BOOLEAN DEFAULT true,   -- game, insects, etc.

    reason          TEXT,                   -- optional: "religious", "personal", "allergy"
    updated_at      TIMESTAMPTZ DEFAULT NOW()
);


-- Add meat_type to foods table so filters work per meat type
ALTER TABLE foods
    ADD COLUMN IF NOT EXISTS meat_type TEXT
        CHECK (meat_type IN ('beef','pork','chicken','mutton','seafood','egg','other_meat',NULL));


-- ============================================================
-- SECTION 15: MEDICAL CONDITIONS + EXERCISE SAFETY
-- Most safety-critical section in the entire app.
-- Sources: WHO ICD-11 + ACSM Exercise Contraindications Guide
-- ============================================================


-- 15A. Medical conditions reference table
-- Sourced from WHO ICD-11 + ACSM Guidelines for Exercise Testing and Prescription
CREATE TABLE medical_conditions (
    id              SERIAL PRIMARY KEY,
    code            TEXT NOT NULL UNIQUE,
    name            TEXT NOT NULL,
    category        TEXT NOT NULL,          -- 'cardiovascular','musculoskeletal','metabolic','respiratory','other'
    condition_type  TEXT NOT NULL,          -- 'chronic' or 'temporary'
    description     TEXT NOT NULL,
    who_icd11_code  TEXT,                   -- WHO ICD-11 reference code
    acsm_reference  TEXT,                   -- ACSM guideline reference
    requires_clearance BOOLEAN DEFAULT true -- does this need doctor clearance before exercise?
);

INSERT INTO medical_conditions (code, name, category, condition_type, description, who_icd11_code, requires_clearance) VALUES
-- Cardiovascular
('HEART_DISEASE',    'Heart disease / Coronary artery disease',   'cardiovascular',    'chronic',   'Reduces blood flow to heart. High-intensity exercise risky.',         'BA80',  true),
('HYPERTENSION',     'High blood pressure (Hypertension)',         'cardiovascular',    'chronic',   'Elevated blood pressure. Heavy lifting and high intensity risky.',   'BA00',  true),
('HEART_FAILURE',    'Heart failure',                              'cardiovascular',    'chronic',   'Heart cannot pump efficiently. Very limited exercise tolerance.',      'BD10',  true),
('ARRHYTHMIA',       'Cardiac arrhythmia',                         'cardiovascular',    'chronic',   'Irregular heartbeat. High-intensity cardio risky.',                   'BC80',  true),
-- Metabolic
('DIABETES_T1',      'Type 1 Diabetes',                            'metabolic',         'chronic',   'Blood sugar management during exercise critical.',                    '5A10',  true),
('DIABETES_T2',      'Type 2 Diabetes',                            'metabolic',         'chronic',   'Exercise beneficial but must monitor blood sugar.',                   '5A11',  false),
('OBESITY_3',        'Severe obesity (Class III)',                  'metabolic',         'chronic',   'BMI >40. High-impact exercise contraindicated.',                      '5B81',  true),
-- Respiratory
('ASTHMA',           'Asthma',                                     'respiratory',       'chronic',   'Exercise-induced bronchospasm possible. High intensity risky.',       'CA23',  false),
('COPD',             'COPD / Chronic obstructive pulmonary disease','respiratory',       'chronic',   'Severely limits aerobic capacity.',                                  'CA22',  true),
-- Musculoskeletal — Chronic
('ARTHRITIS',        'Arthritis (Osteoarthritis)',                  'musculoskeletal',   'chronic',   'Joint inflammation. High-impact exercise painful.',                   'FA00',  false),
('OSTEOPOROSIS',     'Osteoporosis',                               'musculoskeletal',   'chronic',   'Brittle bones. High-impact and heavy loading risky.',                 'FB83',  true),
('CHRONIC_BACK',     'Chronic back pain',                          'musculoskeletal',   'chronic',   'Persistent lower back pain. Certain movements contraindicated.',      'ME84',  false),
('CHRONIC_KNEE',     'Chronic knee pain',                          'musculoskeletal',   'chronic',   'Persistent knee pain. Squats and impact contraindicated.',            'ME84',  false),
-- Musculoskeletal — Temporary injuries
('MUSCLE_STRAIN',    'Muscle strain / Pull',                       'musculoskeletal',   'temporary', 'Overstretched muscle. Rest then gradual return.',                     'ND56',  false),
('SPRAIN',           'Ligament sprain',                            'musculoskeletal',   'temporary', 'Stretched or torn ligament. RICE protocol then return.',              'ND50',  false),
('FRACTURE_HEAL',    'Healing fracture',                           'musculoskeletal',   'temporary', 'Bone fracture in recovery. No weight-bearing on affected area.',      'ND40',  true),
('POST_SURGERY',     'Post-surgical recovery',                     'musculoskeletal',   'temporary', 'Recovery from surgery. Restrictions per surgeon instructions.',       'QA00',  true),
-- Other
('PREGNANCY',        'Pregnancy',                                  'other',             'temporary', 'Special exercise guidelines apply. Contact sport contraindicated.',   'JA00',  true),
('EPILEPSY',         'Epilepsy / Seizure disorder',                'other',             'chronic',   'Swimming and solo outdoor exercise risky without supervision.',       '8A60',  true);


-- 15B. Exercise contraindications
-- Links medical condition → exercise movement patterns that are unsafe
-- Severity: 'block' = never suggest | 'warn' = suggest with caution | 'modify' = suggest easier variant
CREATE TABLE exercise_contraindications (
    id                  SERIAL PRIMARY KEY,
    condition_id        INTEGER NOT NULL REFERENCES medical_conditions(id),
    movement_pattern    TEXT NOT NULL,              -- matches exercise_progressions.movement_pattern
    severity            TEXT NOT NULL DEFAULT 'warn'
                            CHECK (severity IN ('block','warn','modify')),
    applies_to_severity TEXT[] DEFAULT '{}',        -- ['mild','moderate','severe'] — which user severity levels this applies to
    notes               TEXT,
    source              TEXT NOT NULL               -- citation for this contraindication

);

-- Key contraindications — sourced from ACSM Guidelines 11th Edition
INSERT INTO exercise_contraindications (condition_id, movement_pattern, severity, applies_to_severity, notes, source) VALUES
-- Heart disease
(1, 'cardio_high',   'block',  '{"mild","moderate","severe"}', 'High intensity cardio contraindicated for heart disease', 'ACSM Guidelines 11th Ed, Chapter 9'),
(1, 'cardio_medium', 'warn',   '{"moderate","severe"}',        'Moderate cardio requires medical clearance',              'ACSM Guidelines 11th Ed, Chapter 9'),
-- Hypertension
(2, 'cardio_high',   'warn',   '{"moderate","severe"}',        'High intensity raises BP dangerously',                    'ACSM Guidelines 11th Ed, Chapter 10'),
(2, 'heavy_lift',    'block',  '{"moderate","severe"}',        'Heavy resistance training raises BP acutely',             'ACSM Guidelines 11th Ed, Chapter 10'),
-- Obesity Class III
(7, 'jump',          'block',  '{"mild","moderate","severe"}', 'High-impact contraindicated, joint stress too high',      'ACSM Guidelines 11th Ed, Chapter 11'),
(7, 'run',           'block',  '{"moderate","severe"}',        'Running contraindicated for severe obesity',              'ACSM Guidelines 11th Ed, Chapter 11'),
-- Chronic knee pain
(12,'squat',         'block',  '{"moderate","severe"}',        'Deep squats aggravate knee pain',                        'ACSM Guidelines 11th Ed, Chapter 7'),
(12,'lunge',         'block',  '{"moderate","severe"}',        'Lunges stress knee joint',                               'ACSM Guidelines 11th Ed, Chapter 7'),
(12,'run',           'warn',   '{"mild","moderate"}',          'Running may aggravate knee — low impact preferred',      'ACSM Guidelines 11th Ed, Chapter 7'),
-- Chronic back pain
(11,'deadlift',      'block',  '{"moderate","severe"}',        'Heavy hip hinge movements contraindicated',              'ACSM Guidelines 11th Ed, Chapter 7'),
(11,'situp',         'block',  '{"moderate","severe"}',        'Spinal flexion aggravates lower back',                   'ACSM Guidelines 11th Ed, Chapter 7'),
-- Osteoporosis
(10,'jump',          'block',  '{"moderate","severe"}',        'Impact contraindicated with severe osteoporosis',        'ACSM Guidelines 11th Ed, Chapter 12'),
-- Fracture healing
(16,'weight_bear',   'block',  '{"mild","moderate","severe"}', 'No weight bearing on fractured area',                   'Standard orthopaedic protocol'),
-- Post-surgery
(17,'full_body',     'warn',   '{"mild","moderate","severe"}', 'All exercise restricted until surgeon clears',           'Standard post-surgical protocol');


-- 15C. User medical profile
-- Stores user's declared conditions and injuries
CREATE TABLE user_medical_profile (
    id                  SERIAL PRIMARY KEY,
    user_id             UUID NOT NULL REFERENCES user_profiles(id) ON DELETE CASCADE,
    condition_id        INTEGER NOT NULL REFERENCES medical_conditions(id),

    -- Severity
    severity            TEXT NOT NULL DEFAULT 'mild'
                            CHECK (severity IN ('mild','moderate','severe')),

    -- For temporary injuries: recovery timeline
    injury_date         DATE,
    expected_recovery   DATE,                       -- estimated return to exercise
    is_recovered        BOOLEAN DEFAULT false,

    -- Doctor note (text description)
    doctor_note         TEXT,                       -- user types what doctor told them
    doctor_cleared      BOOLEAN DEFAULT false,      -- doctor has cleared for exercise
    clearance_note      TEXT,                       -- what doctor said is allowed

    -- App-generated restriction summary
    auto_restrictions   TEXT[],                     -- movement patterns auto-blocked based on condition + severity
    user_confirmed      BOOLEAN DEFAULT false,      -- user has reviewed and confirmed restrictions

    declared_at         TIMESTAMPTZ DEFAULT NOW(),
    updated_at          TIMESTAMPTZ DEFAULT NOW(),

    UNIQUE(user_id, condition_id)
);

CREATE INDEX idx_medical_user ON user_medical_profile(user_id);


-- ============================================================
-- END OF SCHEMA ADDITION v2.0
-- New tables: 10
-- Schema updates: 2 (meal_plan_items.recipe_id, foods.meat_type)
-- Total tables now: 44
-- ============================================================
