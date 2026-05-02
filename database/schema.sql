-- ============================================================
-- VITAE — Database Schema
-- Version: 1.0.0  |  Day 1, Week 1
-- Description: Complete schema for the VITAE nutrition app.
--              Covers foods, nutrients, allergens, availability,
--              pricing, substitutions, and user profiles.
-- ============================================================


-- ============================================================
-- SECTION 1: REFERENCE TABLES
-- These rarely change. They are the controlled vocabularies
-- that every other table references.
-- ============================================================


-- 1A. Data sources
-- Every food row traces back to one of these official sources.
CREATE TABLE data_sources (
    id              SERIAL PRIMARY KEY,
    code            TEXT NOT NULL UNIQUE,         -- e.g. 'USDA', 'IFCT', 'FAO'
    full_name       TEXT NOT NULL,                -- e.g. 'USDA FoodData Central'
    authority       TEXT NOT NULL,                -- e.g. 'U.S. Department of Agriculture'
    country         TEXT,                         -- NULL = international (UN/FAO)
    url             TEXT NOT NULL,
    license         TEXT NOT NULL,                -- e.g. 'CC0 Public Domain', 'ICMR Open Use'
    last_updated    DATE,
    notes           TEXT
);

-- Seed: the three primary sources we decided on
INSERT INTO data_sources (code, full_name, authority, country, url, license, last_updated) VALUES
('USDA',    'USDA FoodData Central',                      'U.S. Department of Agriculture',                  'US',    'https://fdc.nal.usda.gov',                    'CC0 - Public Domain',    '2024-04-01'),
('IFCT',    'Indian Food Composition Tables 2017',        'National Institute of Nutrition, ICMR, Govt India','IN',   'https://www.nin.res.in',                      'ICMR Open Use',          '2017-01-01'),
('FAO',     'FAO/INFOODS BioFoodComp',                    'Food and Agriculture Organization, United Nations', NULL,  'https://www.fao.org/infoods/infoods/en',      'FAO Open License',       '2023-01-01'),
('EUROFIR', 'EuroFIR Food Composition Network',           'European Food Information Resource',               NULL,  'https://www.eurofir.org',                     'Member Access',          '2023-01-01'),
('AFCD',    'Australian Food Composition Database',       'Food Standards Australia New Zealand',             'AU',  'https://www.foodstandards.gov.au',            'CC BY 3.0 AU',           '2023-01-01'),
('MEXT',    'Standard Tables of Food Composition Japan',  'Ministry of Education, Culture, Sports, Japan',    'JP',  'https://www.mext.go.jp',                      'Open Government Data',   '2020-01-01'),
('TACO',    'Tabela Brasileira de Composição de Alimentos','UNICAMP, Brazil',                                 'BR',  'https://www.unicamp.br/nepa/taco',            'Public Domain',          '2011-01-01');


-- 1B. Culinary roles
-- The 12 roles we defined. Every food has exactly one primary role.
-- Substitution engine uses this as the first hard gate.
CREATE TABLE culinary_roles (
    id          SERIAL PRIMARY KEY,
    code        TEXT NOT NULL UNIQUE,
    name        TEXT NOT NULL,
    description TEXT NOT NULL,
    examples    TEXT NOT NULL    -- comma-separated examples for reference
);

INSERT INTO culinary_roles (code, name, description, examples) VALUES
('GRAIN',       'Grain / Starch',       'Starchy staple carbohydrate crops and their flours',                   'rice, wheat, maize, millet, oats, quinoa, sorghum, potato, cassava'),
('LEGUME',      'Legume',               'Beans, lentils, peas — high protein plant foods',                     'lentils, chickpeas, kidney beans, black-eyed peas, soybean, moong dal'),
('LEAFY',       'Leafy Green',          'Dark leafy vegetables high in micronutrients',                        'spinach, kale, amaranth, fenugreek, moringa, cabbage, bok choy'),
('VEGETABLE',   'Vegetable',            'Non-leafy vegetables — roots, gourds, nightshades',                   'tomato, onion, carrot, brinjal, bitter gourd, pumpkin, beetroot'),
('FRUIT',       'Fruit',                'Fresh fruits — sweet and savoury',                                    'banana, mango, apple, papaya, orange, guava, jackfruit, avocado'),
('PROTEIN_A',   'Animal Protein',       'Meat, poultry, seafood, eggs',                                       'chicken, fish, mutton, egg, prawn, crab, beef, pork'),
('DAIRY',       'Dairy',                'Milk and milk-derived products',                                      'milk, curd, paneer, ghee, butter, cheese, yoghurt'),
('FAT_OIL',     'Fat / Oil',            'Cooking fats, oils, fat-rich foods',                                  'coconut oil, groundnut oil, sesame oil, mustard oil, ghee, coconut'),
('NUT_SEED',    'Nut / Seed',           'Calorie-dense nuts and seeds',                                       'peanut, sesame, sunflower seeds, cashew, almond, flaxseed, chia'),
('HERB_SPICE',  'Herb / Spice',         'Flavouring agents — low volume, high impact on cuisine',              'turmeric, cumin, coriander, chilli, garlic, ginger, curry leaf'),
('LIQUID',      'Liquid / Beverage',    'Drinkable foods including broths and plant milks',                    'coconut water, buttermilk, soup, plant milk, bone broth'),
('SWEETENER',   'Sweetener',            'Natural sweeteners and sugar sources',                                'jaggery, honey, coconut sugar, dates, sugar');


-- 1C. Allergens
-- Sourced from EU Reg 1169/2011 + FDA FALCPA/FASTER Act + FSSAI 2020.
-- Union of all three authorities — broadest protection.
CREATE TABLE allergens (
    id              SERIAL PRIMARY KEY,
    code            TEXT NOT NULL UNIQUE,
    name            TEXT NOT NULL,
    description     TEXT NOT NULL,
    common_names    TEXT NOT NULL,      -- other names this allergen appears under
    authority_eu    BOOLEAN DEFAULT false,
    authority_fda   BOOLEAN DEFAULT false,
    authority_fssai BOOLEAN DEFAULT false,
    source_url      TEXT NOT NULL
);

INSERT INTO allergens (code, name, description, common_names, authority_eu, authority_fda, authority_fssai, source_url) VALUES
('GLUTEN',      'Gluten (Cereals)',       'Wheat, rye, barley, oats, spelt, khorasan and their products',            'wheat flour, atta, maida, semolina, sooji, breadcrumbs, barley, oats',       true,  true,  true,  'https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:32011R1169'),
('MILK',        'Milk / Dairy',           'All ruminant milks and derivatives including lactose, casein, whey',      'milk, cream, butter, ghee, paneer, cheese, curd, yoghurt, lactose, whey',    true,  true,  true,  'https://www.fda.gov/food/food-allergens'),
('EGGS',        'Eggs',                   'Eggs of all poultry including derivatives',                               'egg, albumin, globulin, mayonnaise, meringue, lysozyme',                     true,  true,  true,  'https://www.fda.gov/food/food-allergens'),
('FISH',        'Fish',                   'All species of fish — type must be specified',                            'anchovy, cod, haddock, salmon, tuna, rohu, catla, tilapia, sardine',         true,  true,  true,  'https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:32011R1169'),
('CRUSTACEAN',  'Crustaceans',            'Crabs, prawns, lobsters, crayfish and their products',                   'prawn, shrimp, crab, lobster, crayfish, krill, barnacle',                    true,  true,  true,  'https://www.fda.gov/food/food-allergens'),
('PEANUT',      'Peanuts',                'Peanuts and peanut-derived products — a legume, not a tree nut',         'groundnut, peanut oil, peanut butter, groundnut chutney, satay sauce',       true,  true,  true,  'https://www.fda.gov/food/food-allergens'),
('SOYBEAN',     'Soybeans',               'Soybeans and products thereof',                                          'soy, soya, tofu, tempeh, miso, soy sauce, edamame, soy milk',                true,  true,  true,  'https://www.fda.gov/food/food-allergens'),
('TREENUT',     'Tree Nuts',              'Almonds, hazelnuts, walnuts, cashews, pecans, pistachios, macadamia',    'almond, cashew, walnut, pistachio, hazelnut, pecan, brazil nut, pine nut',   true,  true,  true,  'https://www.fda.gov/food/food-allergens'),
('SESAME',      'Sesame',                 'Sesame seeds and sesame-derived products including tahini and oil',       'sesame seeds, til, gingelly, tahini, sesame oil',                            true,  true,  true,  'https://www.fda.gov/food/food-allergens-sesame'),
('CELERY',      'Celery',                 'Celery stalks, leaves, seeds, root, and celery salt',                    'celery, celeriac, celery salt, celery seed',                                  true,  false, true,  'https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:32011R1169'),
('MUSTARD',     'Mustard',                'Mustard seeds, powder, paste, oil, and leaves',                          'mustard seeds, mustard oil, rai, sarso, mustard powder, mustard paste',      true,  false, true,  'https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:32011R1169'),
('SULPHITE',    'Sulphites / Sulphur dioxide', 'Preservatives present above 10mg/kg — trigger asthma and reactions', 'sulphur dioxide, sodium sulphite, sodium metabisulphite, dried fruit',        true,  false, true,  'https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:32011R1169'),
('LUPIN',       'Lupin',                  'Lupin flour and seeds used in breads, pasta, and pastries',              'lupin flour, lupin seeds, lupin protein',                                     true,  false, true,  'https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:32011R1169'),
('MOLLUSC',     'Molluscs',               'Oysters, clams, squid, octopus, snails and their products',             'oyster, clam, mussel, squid, octopus, snail, abalone, scallop',              true,  false, true,  'https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:32011R1169');


-- 1D. Dietary restrictions
-- Not allergens — but equally critical to exclude from meal plans.
CREATE TABLE dietary_restrictions (
    id          SERIAL PRIMARY KEY,
    code        TEXT NOT NULL UNIQUE,
    name        TEXT NOT NULL,
    description TEXT NOT NULL,
    authority   TEXT NOT NULL,   -- what standard defines this
    excludes    TEXT NOT NULL    -- plain language: what this restriction excludes
);

INSERT INTO dietary_restrictions (code, name, description, authority, excludes) VALUES
('VEG',     'Vegetarian',       'No meat, poultry, or seafood of any kind',                                     'FSSAI Green Dot Symbol Standard',             'meat, poultry, fish, seafood'),
('VEGAN',   'Vegan',            'No animal products including dairy, eggs, and honey',                          'Vegan Society International Standard',        'meat, dairy, eggs, honey, gelatin, all animal products'),
('HALAL',   'Halal',            'Permissible under Islamic law — no pork, no alcohol, correct slaughter method','OIC/SMIIC International Halal Standard',       'pork, alcohol, blood, improperly slaughtered meat'),
('KOSHER',  'Kosher',           'Permissible under Jewish law — no pork, no shellfish, no meat-dairy mixing',   'Orthodox Union (OU) Kosher Standard',         'pork, shellfish, meat-dairy combinations'),
('JAIN',    'Jain',             'No root vegetables, no meat. Unique to Jainism.',                              'Jain Community Dietary Standard',             'onion, garlic, potato, carrot, beetroot, all root vegetables, meat'),
('DIABETIC','Diabetic-friendly','Low glycaemic index foods. Limits high-sugar and refined carbohydrate foods.', 'WHO GI Classification + ADA Dietary Guidelines','refined sugar, high GI foods above 70, sweetened beverages');


-- ============================================================
-- SECTION 2: CORE FOOD TABLES
-- ============================================================


-- 2A. Foods — the central table
-- Every food item from every source lives here.
CREATE TABLE foods (
    id                  SERIAL PRIMARY KEY,
    source_id           INTEGER NOT NULL REFERENCES data_sources(id),
    source_food_id      TEXT,                    -- original ID in source database (e.g. USDA FDC ID)
    name_en             TEXT NOT NULL,           -- English name — canonical
    name_local          JSONB DEFAULT '{}',      -- { "te": "బియ్యం", "ta": "அரிசி", "hi": "चावल", ... }
    culinary_role_id    INTEGER NOT NULL REFERENCES culinary_roles(id),
    culinary_role_secondary INTEGER REFERENCES culinary_roles(id),  -- optional second role
    food_group          TEXT,                    -- broad group: 'cereal', 'vegetable', 'meat' etc.
    description         TEXT,
    is_raw              BOOLEAN DEFAULT true,    -- raw unprocessed ingredient vs processed
    is_active           BOOLEAN DEFAULT true,    -- soft delete
    created_at          TIMESTAMPTZ DEFAULT NOW(),
    updated_at          TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_foods_role ON foods(culinary_role_id);
CREATE INDEX idx_foods_source ON foods(source_id);
CREATE INDEX idx_foods_name ON foods(name_en);


-- 2B. Nutrition data per food
-- Per 100g values. 11 key nutrients + calorie.
-- Each value has a confidence field (high/medium/low) based on source quality.
CREATE TABLE food_nutrition (
    id              SERIAL PRIMARY KEY,
    food_id         INTEGER NOT NULL REFERENCES foods(id) ON DELETE CASCADE,
    per_grams       INTEGER NOT NULL DEFAULT 100,   -- always 100 in our system

    -- Energy
    calories_kcal       NUMERIC(8,2),
    calories_confidence TEXT DEFAULT 'high' CHECK (calories_confidence IN ('high','medium','low')),

    -- Macronutrients (grams)
    protein_g           NUMERIC(8,3),
    carbohydrate_g      NUMERIC(8,3),
    fat_g               NUMERIC(8,3),
    fibre_g             NUMERIC(8,3),

    -- Key micronutrients — chosen for dietary planning relevance
    iron_mg             NUMERIC(8,3),       -- critical for anaemia (huge issue in India)
    calcium_mg          NUMERIC(8,2),       -- bone health
    vitamin_c_mg        NUMERIC(8,3),       -- immunity
    vitamin_a_mcg       NUMERIC(8,3),       -- vision, immunity (mcg RAE)
    vitamin_b12_mcg     NUMERIC(8,4),       -- critical for vegans — only in animal foods
    folate_mcg          NUMERIC(8,3),       -- pregnancy, cell growth

    source_id           INTEGER REFERENCES data_sources(id),
    notes               TEXT,

    UNIQUE(food_id)
);

CREATE INDEX idx_nutrition_food ON food_nutrition(food_id);


-- 2C. Allergen tags per food
-- Two flags per allergen: "contains" (certain) and "may_contain" (trace risk).
-- Both stored — app treats them differently based on user severity setting.
CREATE TABLE food_allergens (
    id              SERIAL PRIMARY KEY,
    food_id         INTEGER NOT NULL REFERENCES foods(id) ON DELETE CASCADE,
    allergen_id     INTEGER NOT NULL REFERENCES allergens(id),
    contains        BOOLEAN NOT NULL DEFAULT false,     -- definitively contains this allergen
    may_contain     BOOLEAN NOT NULL DEFAULT false,     -- cross-contamination / trace risk
    notes           TEXT,                               -- e.g. "sesame oil used in processing"
    verified        BOOLEAN DEFAULT false,              -- manually verified vs auto-tagged
    source          TEXT,                               -- where this tag came from

    UNIQUE(food_id, allergen_id)
);

CREATE INDEX idx_food_allergens_food ON food_allergens(food_id);
CREATE INDEX idx_food_allergens_allergen ON food_allergens(allergen_id);


-- 2D. Dietary restriction tags per food
CREATE TABLE food_dietary (
    id                      SERIAL PRIMARY KEY,
    food_id                 INTEGER NOT NULL REFERENCES foods(id) ON DELETE CASCADE,
    restriction_id          INTEGER NOT NULL REFERENCES dietary_restrictions(id),
    is_compliant            BOOLEAN NOT NULL,           -- true = safe for this restriction
    notes                   TEXT,

    UNIQUE(food_id, restriction_id)
);

CREATE INDEX idx_food_dietary_food ON food_dietary(food_id);


-- ============================================================
-- SECTION 3: AVAILABILITY
-- Country-level + city tier availability per food.
-- ============================================================


-- 3A. Countries reference table
CREATE TABLE countries (
    id              SERIAL PRIMARY KEY,
    iso2            CHAR(2) NOT NULL UNIQUE,    -- e.g. 'IN', 'US', 'NG'
    iso3            CHAR(3) NOT NULL UNIQUE,    -- e.g. 'IND', 'USA', 'NGA'
    name            TEXT NOT NULL,
    continent       TEXT NOT NULL,              -- Africa, Asia, Europe, Americas, Oceania
    currency_code   CHAR(3) NOT NULL,           -- ISO 4217 e.g. 'INR', 'USD', 'NGN'
    currency_symbol TEXT NOT NULL,              -- '₹', '$', '₦'
    ppp_factor      NUMERIC(10,4),              -- World Bank PPP conversion factor vs USD
    ppp_year        INTEGER,                    -- year the PPP factor is from
    is_active       BOOLEAN DEFAULT true
);

CREATE INDEX idx_countries_iso2 ON countries(iso2);
CREATE INDEX idx_countries_continent ON countries(continent);


-- 3B. Food availability per country
-- Three states: COMMON (easy to find), SEASONAL (depends on time of year), RARE (hard to find)
CREATE TABLE food_availability (
    id                  SERIAL PRIMARY KEY,
    food_id             INTEGER NOT NULL REFERENCES foods(id) ON DELETE CASCADE,
    country_id          INTEGER NOT NULL REFERENCES countries(id),

    availability        TEXT NOT NULL DEFAULT 'COMMON'
                            CHECK (availability IN ('COMMON', 'SEASONAL', 'RARE', 'UNAVAILABLE')),

    city_tier_metro     TEXT DEFAULT 'COMMON'
                            CHECK (city_tier_metro IN ('COMMON','SEASONAL','RARE','UNAVAILABLE')),
    city_tier_midsize   TEXT DEFAULT 'COMMON'
                            CHECK (city_tier_midsize IN ('COMMON','SEASONAL','RARE','UNAVAILABLE')),
    city_tier_small     TEXT DEFAULT 'RARE'
                            CHECK (city_tier_small IN ('COMMON','SEASONAL','RARE','UNAVAILABLE')),
    city_tier_rural     TEXT DEFAULT 'UNAVAILABLE'
                            CHECK (city_tier_rural IN ('COMMON','SEASONAL','RARE','UNAVAILABLE')),

    seasonal_months     INTEGER[],              -- [3,4,5] = March, April, May
    notes               TEXT,
    source              TEXT DEFAULT 'auto',    -- 'auto', 'manual', 'user_report', 'fao_gift'
    last_reviewed       DATE,

    UNIQUE(food_id, country_id)
);

CREATE INDEX idx_availability_food ON food_availability(food_id);
CREATE INDEX idx_availability_country ON food_availability(country_id);
CREATE INDEX idx_availability_status ON food_availability(availability);


-- ============================================================
-- SECTION 4: PRICING
-- Multi-source triangulated pricing.
-- World Bank PPP + FAO anchor + community reports + user override.
-- ============================================================


-- 4A. Base prices per food (USD anchor, globally)
-- FAO commodity price or USDA retail average as starting point.
CREATE TABLE food_prices_base (
    id              SERIAL PRIMARY KEY,
    food_id         INTEGER NOT NULL REFERENCES foods(id) ON DELETE CASCADE,
    price_usd_per_100g  NUMERIC(10,5) NOT NULL,     -- anchor price in USD
    price_band          TEXT NOT NULL                -- 'cheap', 'medium', 'expensive'
                            CHECK (price_band IN ('cheap','medium','expensive')),
    source          TEXT NOT NULL,                  -- 'FAO_FPI', 'USDA_retail', 'manual'
    reference_date  DATE,
    notes           TEXT,

    UNIQUE(food_id)
);


-- 4B. Country-level estimated prices (PPP-adjusted)
-- Calculated: base_usd × ppp_factor × local_market_adjustment
CREATE TABLE food_prices_country (
    id                  SERIAL PRIMARY KEY,
    food_id             INTEGER NOT NULL REFERENCES foods(id) ON DELETE CASCADE,
    country_id          INTEGER NOT NULL REFERENCES countries(id),

    -- Estimated price (PPP calculated)
    estimated_price_local   NUMERIC(12,4),          -- in local currency per 100g
    estimated_min           NUMERIC(12,4),          -- lower bound of range
    estimated_max           NUMERIC(12,4),          -- upper bound of range
    currency_code           CHAR(3) NOT NULL,

    -- Community-reported price (median of user reports)
    community_price_local   NUMERIC(12,4),          -- null until 5+ reports
    community_report_count  INTEGER DEFAULT 0,
    community_last_updated  TIMESTAMPTZ,

    -- National stats cross-check (where official data exists)
    official_price_local    NUMERIC(12,4),          -- from MOSPI/BLS/ONS etc
    official_source         TEXT,                   -- e.g. 'India MOSPI CPI 2024'

    -- Final display price (community > official > estimated, in that priority)
    display_price_local     NUMERIC(12,4) GENERATED ALWAYS AS (
        COALESCE(community_price_local, official_price_local, estimated_price_local)
    ) STORED,

    last_updated    TIMESTAMPTZ DEFAULT NOW(),

    UNIQUE(food_id, country_id)
);

CREATE INDEX idx_prices_food ON food_prices_country(food_id);
CREATE INDEX idx_prices_country ON food_prices_country(country_id);


-- ============================================================
-- SECTION 5: SUBSTITUTION ENGINE
-- Pre-computed substitution scores stored here.
-- Recalculated when food data changes.
-- ============================================================

CREATE TABLE food_substitutions (
    id                  SERIAL PRIMARY KEY,
    original_food_id    INTEGER NOT NULL REFERENCES foods(id),
    substitute_food_id  INTEGER NOT NULL REFERENCES foods(id),

    -- Three scoring dimensions (0-100 each)
    nutrition_score     NUMERIC(5,2) NOT NULL,      -- 40% weight
    role_score          NUMERIC(5,2) NOT NULL,      -- 35% weight — 100 = same role, 0 = different
    cost_score          NUMERIC(5,2) NOT NULL,      -- 25% weight — 100 = cheaper, 0 = much more expensive

    -- Composite score: (nutrition × 0.40) + (role × 0.35) + (cost × 0.25)
    composite_score     NUMERIC(5,2) GENERATED ALWAYS AS (
        ROUND((nutrition_score * 0.40) + (role_score * 0.35) + (cost_score * 0.25), 2)
    ) STORED,

    -- Role gate: substitute is only valid if culinary roles are compatible
    role_compatible     BOOLEAN NOT NULL DEFAULT false,

    notes               TEXT,
    computed_at         TIMESTAMPTZ DEFAULT NOW(),

    UNIQUE(original_food_id, substitute_food_id),
    CHECK (original_food_id != substitute_food_id)
);

CREATE INDEX idx_subs_original ON food_substitutions(original_food_id);
CREATE INDEX idx_subs_composite ON food_substitutions(composite_score DESC);
CREATE INDEX idx_subs_role_gate ON food_substitutions(role_compatible);


-- ============================================================
-- SECTION 6: USER PROFILES
-- Stores all user-specific data — preferences, health metrics,
-- overrides, and meal history.
-- ============================================================


-- 6A. User profiles
-- Supabase Auth handles login. This extends auth.users.
CREATE TABLE user_profiles (
    id              UUID PRIMARY KEY REFERENCES auth.users(id) ON DELETE CASCADE,

    -- Basic info
    display_name    TEXT,
    country_id      INTEGER REFERENCES countries(id),
    city_tier       TEXT DEFAULT 'metro'
                        CHECK (city_tier IN ('metro','midsize','small','rural')),

    -- Language + units (Gap 3 fix)
    preferred_language  TEXT DEFAULT 'en',
    preferred_units     TEXT DEFAULT 'metric'
                            CHECK (preferred_units IN ('metric','imperial')),

    -- Ethnicity (optional — for BMI standard selection)
    ethnicity_group     TEXT,
    ethnicity_declared  BOOLEAN DEFAULT false,

    -- Body metrics (for BMI + calorie calculation)
    height_cm       NUMERIC(5,1),
    weight_kg       NUMERIC(5,1),
    age             INTEGER,
    gender          TEXT CHECK (gender IN ('male','female','other','prefer_not_to_say')),
    activity_level  TEXT DEFAULT 'moderate'
                        CHECK (activity_level IN ('sedentary','light','moderate','active','very_active')),

    -- Goal
    goal            TEXT DEFAULT 'maintain'
                        CHECK (goal IN ('lose','gain','maintain')),
    target_weight_kg NUMERIC(5,1),

    -- Budget
    daily_budget_local  NUMERIC(10,2),              -- in local currency
    currency_code       CHAR(3),

    -- Cooking
    cooking_skill   TEXT DEFAULT 'medium'
                        CHECK (cooking_skill IN ('minimal','medium','advanced')),
    max_cook_time_mins INTEGER DEFAULT 45,

    created_at      TIMESTAMPTZ DEFAULT NOW(),
    updated_at      TIMESTAMPTZ DEFAULT NOW()
);


-- 6B. User allergen declarations
-- Separate from preferences — this is safety-critical data.
CREATE TABLE user_allergens (
    id              SERIAL PRIMARY KEY,
    user_id         UUID NOT NULL REFERENCES user_profiles(id) ON DELETE CASCADE,
    allergen_id     INTEGER NOT NULL REFERENCES allergens(id),
    severity        TEXT NOT NULL DEFAULT 'allergy'
                        CHECK (severity IN ('allergy','intolerance')),
    -- allergy = hard block including "may contain"
    -- intolerance = hard block "contains", warning on "may contain"
    notes           TEXT,
    declared_at     TIMESTAMPTZ DEFAULT NOW(),

    UNIQUE(user_id, allergen_id)
);


-- 6C. User dietary restrictions
CREATE TABLE user_dietary_restrictions (
    id                  SERIAL PRIMARY KEY,
    user_id             UUID NOT NULL REFERENCES user_profiles(id) ON DELETE CASCADE,
    restriction_id      INTEGER NOT NULL REFERENCES dietary_restrictions(id),
    declared_at         TIMESTAMPTZ DEFAULT NOW(),

    UNIQUE(user_id, restriction_id)
);


-- 6D. User food overrides
-- Foods the user has personally marked as unavailable, disliked, or custom-priced.
CREATE TABLE user_food_overrides (
    id              SERIAL PRIMARY KEY,
    user_id         UUID NOT NULL REFERENCES user_profiles(id) ON DELETE CASCADE,
    food_id         INTEGER NOT NULL REFERENCES foods(id),

    is_unavailable  BOOLEAN DEFAULT false,          -- "I can't find this locally"
    is_disliked     BOOLEAN DEFAULT false,          -- "I don't want to eat this"
    custom_price    NUMERIC(10,4),                  -- user's own price per 100g in local currency
    notes           TEXT,

    created_at      TIMESTAMPTZ DEFAULT NOW(),
    updated_at      TIMESTAMPTZ DEFAULT NOW(),

    UNIQUE(user_id, food_id)
);


-- 6E. User custom foods
-- Foods added by the user that don't exist in our database.
CREATE TABLE user_custom_foods (
    id              SERIAL PRIMARY KEY,
    user_id         UUID NOT NULL REFERENCES user_profiles(id) ON DELETE CASCADE,
    name            TEXT NOT NULL,
    culinary_role_id INTEGER REFERENCES culinary_roles(id),
    calories_kcal   NUMERIC(8,2),
    protein_g       NUMERIC(8,3),
    carbohydrate_g  NUMERIC(8,3),
    fat_g           NUMERIC(8,3),
    price_local     NUMERIC(10,4),
    is_public       BOOLEAN DEFAULT false,          -- user can suggest for community review
    created_at      TIMESTAMPTZ DEFAULT NOW()
);


-- 6F. Community price reports
-- When a user reports a real price, it goes here.
-- We aggregate the median into food_prices_country.
CREATE TABLE community_price_reports (
    id              SERIAL PRIMARY KEY,
    food_id         INTEGER NOT NULL REFERENCES foods(id),
    country_id      INTEGER NOT NULL REFERENCES countries(id),
    user_id         UUID REFERENCES user_profiles(id) ON DELETE SET NULL,
    reported_price  NUMERIC(12,4) NOT NULL,
    currency_code   CHAR(3) NOT NULL,
    city_name       TEXT,
    store_type      TEXT CHECK (store_type IN ('local_market','supermarket','online','other')),
    reported_at     TIMESTAMPTZ DEFAULT NOW()
);


CREATE INDEX idx_community_prices ON community_price_reports(food_id, country_id);


-- 6G. User notification preferences (Gap 1 fix)
-- Stores how and when each user wants to be reminded about meals and exercises.
CREATE TABLE user_notification_prefs (
    id                  SERIAL PRIMARY KEY,
    user_id             UUID NOT NULL REFERENCES user_profiles(id) ON DELETE CASCADE UNIQUE,
    notifications_on    BOOLEAN DEFAULT true,
    meal_reminder_mins  INTEGER DEFAULT 15,         -- remind N minutes before meal time
    exercise_reminder_mins INTEGER DEFAULT 10,      -- remind N minutes before exercise
    quiet_hours_start   TIME DEFAULT '22:00',        -- no notifications after this time
    quiet_hours_end     TIME DEFAULT '07:00',        -- no notifications before this time
    channel             TEXT DEFAULT 'push'
                            CHECK (channel IN ('push','none')),
    updated_at          TIMESTAMPTZ DEFAULT NOW()
);


-- 6H. Community food submission queue (Gap 2 fix)
-- When a user submits a custom food as public (is_public = true),
-- it lands here for review before entering the main foods table.
CREATE TABLE food_submissions (
    id                  SERIAL PRIMARY KEY,
    submitted_by        UUID REFERENCES user_profiles(id) ON DELETE SET NULL,

    -- Submitted food data (mirrors user_custom_foods fields)
    name                TEXT NOT NULL,
    name_local          JSONB DEFAULT '{}',
    culinary_role_id    INTEGER REFERENCES culinary_roles(id),
    food_group          TEXT,
    calories_kcal       NUMERIC(8,2),
    protein_g           NUMERIC(8,3),
    carbohydrate_g      NUMERIC(8,3),
    fat_g               NUMERIC(8,3),
    fibre_g             NUMERIC(8,3),
    price_local         NUMERIC(10,4),
    currency_code       CHAR(3),
    country_id          INTEGER REFERENCES countries(id),
    region_notes        TEXT,                       -- where this food is found

    -- Review status
    status              TEXT DEFAULT 'pending'
                            CHECK (status IN ('pending','approved','rejected','needs_info')),
    reviewer_notes      TEXT,
    reviewed_at         TIMESTAMPTZ,
    approved_food_id    INTEGER REFERENCES foods(id),   -- set when approved + imported

    submitted_at        TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_submissions_status ON food_submissions(status);
CREATE INDEX idx_submissions_user ON food_submissions(submitted_by);


-- ============================================================
-- SECTION 7: MEAL PLANS
-- Generated plans and user feedback.
-- ============================================================


-- 7A. Meal plans
CREATE TABLE meal_plans (
    id              SERIAL PRIMARY KEY,
    user_id         UUID NOT NULL REFERENCES user_profiles(id) ON DELETE CASCADE,
    generated_at    TIMESTAMPTZ DEFAULT NOW(),
    week_start_date DATE NOT NULL,
    daily_calorie_target    INTEGER NOT NULL,
    daily_budget_local      NUMERIC(10,2),
    currency_code           CHAR(3),
    is_active               BOOLEAN DEFAULT true,   -- current active plan
    feedback_rating         INTEGER CHECK (feedback_rating BETWEEN 1 AND 5),
    notes                   TEXT
);


-- 7B. Meals within a plan
CREATE TABLE meal_plan_items (
    id              SERIAL PRIMARY KEY,
    meal_plan_id    INTEGER NOT NULL REFERENCES meal_plans(id) ON DELETE CASCADE,
    day_number      INTEGER NOT NULL CHECK (day_number BETWEEN 1 AND 7),
    meal_type       TEXT NOT NULL CHECK (meal_type IN ('breakfast','lunch','dinner','snack')),
    food_id         INTEGER REFERENCES foods(id),
    custom_food_id  INTEGER REFERENCES user_custom_foods(id),
    quantity_g      NUMERIC(8,1) NOT NULL,
    meal_name       TEXT,                           -- e.g. "Dal Tadka with Rice"
    recipe_notes    TEXT,
    estimated_cost  NUMERIC(10,2),
    was_substituted BOOLEAN DEFAULT false,
    original_food_id INTEGER REFERENCES foods(id),  -- if substituted, what was original
    user_eaten      BOOLEAN,                        -- did user actually eat this
    user_feedback   TEXT CHECK (user_feedback IN ('loved','ok','disliked'))
);

CREATE INDEX idx_meal_items_plan ON meal_plan_items(meal_plan_id);
CREATE INDEX idx_meal_items_day ON meal_plan_items(day_number);


-- ============================================================
-- SECTION 8: UTILITY
-- ============================================================

-- 8A. Audit log — track all data changes to allergen + food tables
CREATE TABLE audit_log (
    id          BIGSERIAL PRIMARY KEY,
    table_name  TEXT NOT NULL,
    record_id   INTEGER,
    action      TEXT NOT NULL CHECK (action IN ('INSERT','UPDATE','DELETE')),
    changed_by  TEXT DEFAULT 'system',
    changed_at  TIMESTAMPTZ DEFAULT NOW(),
    old_values  JSONB,
    new_values  JSONB
);

-- ============================================================
-- SECTION 9: BMI STANDARDS
-- Two official standards: WHO global + WHO Asian-adjusted.
-- Source: WHO Expert Consultation 2004, WHO Technical Report 894.
-- ============================================================


-- 9A. BMI standard definitions
CREATE TABLE bmi_standards (
    id              SERIAL PRIMARY KEY,
    standard_code   TEXT NOT NULL,          -- 'WHO_GLOBAL', 'WHO_ASIAN'
    category        TEXT NOT NULL,          -- 'underweight', 'normal', 'overweight', 'obese_1', 'obese_2'
    label           TEXT NOT NULL,          -- display label e.g. "Normal / Healthy"
    bmi_min         NUMERIC(5,2),           -- NULL = no lower bound (underweight)
    bmi_max         NUMERIC(5,2),           -- NULL = no upper bound (obese_2+)
    description     TEXT NOT NULL,
    health_risk     TEXT NOT NULL,          -- 'low', 'medium', 'high', 'very_high'
    source_url      TEXT NOT NULL,

    UNIQUE(standard_code, category)
);

-- WHO Global standard (WHO Technical Report Series 894, 2000)
INSERT INTO bmi_standards (standard_code, category, label, bmi_min, bmi_max, description, health_risk, source_url) VALUES
('WHO_GLOBAL', 'underweight',  'Underweight',        NULL,  18.49, 'Below healthy weight range. Risk of nutrient deficiency.',         'medium',    'https://www.who.int/publications/i/item/9241208945'),
('WHO_GLOBAL', 'normal',       'Normal / Healthy',   18.50, 24.99, 'Optimal weight range for most adults.',                            'low',        'https://www.who.int/publications/i/item/9241208945'),
('WHO_GLOBAL', 'overweight',   'Overweight',         25.00, 29.99, 'Above healthy range. Increased metabolic risk.',                   'medium',     'https://www.who.int/publications/i/item/9241208945'),
('WHO_GLOBAL', 'obese_1',      'Obese — Class I',    30.00, 34.99, 'Significantly above healthy range. High disease risk.',            'high',       'https://www.who.int/publications/i/item/9241208945'),
('WHO_GLOBAL', 'obese_2',      'Obese — Class II+',  35.00, NULL,  'Severely above healthy range. Very high disease risk.',            'very_high',  'https://www.who.int/publications/i/item/9241208945');

-- WHO Asian-adjusted standard (WHO Expert Consultation, Lancet 2004, Vol 363)
INSERT INTO bmi_standards (standard_code, category, label, bmi_min, bmi_max, description, health_risk, source_url) VALUES
('WHO_ASIAN',  'underweight',  'Underweight',        NULL,  18.49, 'Below healthy weight range. Risk of nutrient deficiency.',         'medium',    'https://doi.org/10.1016/S0140-6736(03)15268-3'),
('WHO_ASIAN',  'normal',       'Normal / Healthy',   18.50, 22.99, 'Optimal weight range for Asian body types.',                       'low',        'https://doi.org/10.1016/S0140-6736(03)15268-3'),
('WHO_ASIAN',  'overweight',   'Overweight',         23.00, 27.49, 'Above healthy range for Asian body types. Metabolic risk begins.', 'medium',     'https://doi.org/10.1016/S0140-6736(03)15268-3'),
('WHO_ASIAN',  'obese_1',      'Obese — Class I',    27.50, 32.49, 'Significantly above healthy range. High disease risk.',            'high',       'https://doi.org/10.1016/S0140-6736(03)15268-3'),
('WHO_ASIAN',  'obese_2',      'Obese — Class II+',  32.50, NULL,  'Severely above healthy range. Very high disease risk.',            'very_high',  'https://doi.org/10.1016/S0140-6736(03)15268-3');


-- 9B. Ethnicity to BMI standard mapping
-- Maps ethnicity groups to which standard applies.
-- Also maps countries to a default standard (used when ethnicity not declared).
CREATE TABLE ethnicity_bmi_map (
    id                  SERIAL PRIMARY KEY,
    ethnicity_group     TEXT NOT NULL UNIQUE,   -- broad group label shown to user
    bmi_standard_code   TEXT NOT NULL,          -- 'WHO_GLOBAL' or 'WHO_ASIAN'
    includes            TEXT NOT NULL,          -- which populations this covers
    notes               TEXT
);

INSERT INTO ethnicity_bmi_map (ethnicity_group, bmi_standard_code, includes, notes) VALUES
('South Asian',     'WHO_ASIAN',   'Indian, Pakistani, Bangladeshi, Sri Lankan, Nepali',          'ICMR + WHO Expert Consultation 2004 both confirm Asian-adjusted threshold for South Asia'),
('East Asian',      'WHO_ASIAN',   'Chinese, Japanese, Korean, Taiwanese',                        'Japan, China, Singapore all use national thresholds aligned with WHO Asian-adjusted'),
('Southeast Asian', 'WHO_ASIAN',   'Thai, Vietnamese, Indonesian, Malaysian, Filipino',           'WHO SEARO guidelines recommend Asian thresholds for this region'),
('Caucasian',       'WHO_GLOBAL',  'European, North American, Australian of European descent',   'Standard WHO global thresholds apply'),
('African',         'WHO_GLOBAL',  'Sub-Saharan African, African American, Afro-Caribbean',      'WHO global standard — research ongoing on African-specific adjustments'),
('Latino/Hispanic', 'WHO_GLOBAL',  'Latin American, Hispanic',                                   'WHO global standard applied — some research suggests intermediate thresholds'),
('Middle Eastern',  'WHO_GLOBAL',  'Arab, Persian, Turkish',                                     'WHO global standard — regional research ongoing'),
('Mixed/Other',     'WHO_GLOBAL',  'Mixed ethnicity or prefer not to specify',                   'Default to WHO global — user can override in settings');

-- Country-to-standard inference table (used when ethnicity is skipped)
CREATE TABLE country_bmi_standard (
    id              SERIAL PRIMARY KEY,
    country_id      INTEGER NOT NULL REFERENCES countries(id) UNIQUE,
    bmi_standard_code TEXT NOT NULL DEFAULT 'WHO_GLOBAL',
    reason          TEXT
);
-- Populated by import script for Asian countries — not hardcoded here


-- ============================================================
-- SECTION 10: EXERCISES
-- Master exercise library with progression chains,
-- MET values for calorie calculation, and Lottie animations.
-- ============================================================


-- 10A. Exercise categories
CREATE TABLE exercise_categories (
    id          SERIAL PRIMARY KEY,
    code        TEXT NOT NULL UNIQUE,
    name        TEXT NOT NULL,
    description TEXT NOT NULL,
    icon        TEXT             -- Lottie icon name for the category
);

INSERT INTO exercise_categories (code, name, description) VALUES
('HOME',    'Home workout',         'No equipment needed. Can be done in any room.'),
('OUTDOOR', 'Outdoor',              'Walking, running, cycling. Requires outdoor space.'),
('YOGA',    'Yoga / Stretching',    'Flexibility, balance, mindfulness. Mat optional.'),
('CARDIO',  'Cardio',               'Heart rate elevation. Can overlap with outdoor.');


-- 10B. Master exercise library
CREATE TABLE exercises (
    id                  SERIAL PRIMARY KEY,
    category_id         INTEGER NOT NULL REFERENCES exercise_categories(id),
    name                TEXT NOT NULL,
    name_local          JSONB DEFAULT '{}',     -- local language names
    muscle_groups       TEXT[] NOT NULL,        -- e.g. ['chest','triceps','shoulders']
    movement_pattern    TEXT NOT NULL,          -- e.g. 'push', 'squat', 'hinge', 'walk', 'stretch'

    -- Difficulty
    difficulty          TEXT NOT NULL CHECK (difficulty IN ('easy','medium','hard')),

    -- Instructions
    description         TEXT NOT NULL,          -- how to perform
    duration_type       TEXT NOT NULL CHECK (duration_type IN ('reps','duration_seconds','distance_meters')),
    default_value       INTEGER NOT NULL,        -- default reps, seconds, or meters for this difficulty
    rest_seconds        INTEGER DEFAULT 30,      -- rest between sets

    -- Calorie burn
    met_value           NUMERIC(4,2) NOT NULL,   -- Metabolic Equivalent of Task
    -- Calories burned = MET × weight_kg × duration_hours
    -- Source: Compendium of Physical Activities (Ainsworth et al. 2011)

    -- Animation
    lottie_url          TEXT,                   -- LottieFiles.com animation URL
    lottie_fallback_img TEXT,                   -- static image if Lottie fails to load

    -- Flags
    suitable_for_obese  BOOLEAN DEFAULT true,   -- safe for high BMI users
    suitable_for_elderly BOOLEAN DEFAULT true,
    is_active           BOOLEAN DEFAULT true,

    created_at          TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_exercises_category ON exercises(category_id);
CREATE INDEX idx_exercises_difficulty ON exercises(difficulty);
CREATE INDEX idx_exercises_movement ON exercises(movement_pattern);


-- 10C. Exercise progression chains
-- Links easy → medium → hard for the same movement pattern.
-- This is what powers the "step up / step down" feature.
CREATE TABLE exercise_progressions (
    id                  SERIAL PRIMARY KEY,
    movement_pattern    TEXT NOT NULL,          -- e.g. 'push', 'squat', 'walk'
    muscle_groups       TEXT[] NOT NULL,
    easy_exercise_id    INTEGER NOT NULL REFERENCES exercises(id),
    medium_exercise_id  INTEGER NOT NULL REFERENCES exercises(id),
    hard_exercise_id    INTEGER NOT NULL REFERENCES exercises(id),
    notes               TEXT,

    UNIQUE(movement_pattern)
);

CREATE INDEX idx_progressions_pattern ON exercise_progressions(movement_pattern);


-- ============================================================
-- SECTION 11: DAILY SCHEDULE
-- Combined meal + exercise schedule per day.
-- Week 1–2: fixed. Week 3+: adaptive.
-- ============================================================


-- 11A. Daily schedules (one per day per user)
CREATE TABLE daily_schedules (
    id              SERIAL PRIMARY KEY,
    user_id         UUID NOT NULL REFERENCES user_profiles(id) ON DELETE CASCADE,
    meal_plan_id    INTEGER REFERENCES meal_plans(id),
    schedule_date   DATE NOT NULL,
    day_number      INTEGER NOT NULL CHECK (day_number BETWEEN 1 AND 7),

    -- Calorie accounting
    calorie_target      INTEGER NOT NULL,           -- base target for the day
    calorie_from_food   INTEGER,                    -- sum of all meal items
    calorie_from_exercise INTEGER,                  -- sum of all exercise burns (subtracted)
    calorie_net         INTEGER GENERATED ALWAYS AS (
        COALESCE(calorie_from_food, 0) - COALESCE(calorie_from_exercise, 0)
    ) STORED,

    -- Adaptive flags
    is_adaptive         BOOLEAN DEFAULT false,      -- false = fixed (weeks 1-2), true = adapted
    adaptation_reason   TEXT,                       -- why this day was adapted

    -- Completion tracking
    is_completed        BOOLEAN DEFAULT false,
    completion_score    INTEGER,                    -- 0-100, % of schedule completed
    user_notes          TEXT,

    UNIQUE(user_id, schedule_date)
);

CREATE INDEX idx_schedules_user ON daily_schedules(user_id);
CREATE INDEX idx_schedules_date ON daily_schedules(schedule_date);


-- 11B. Individual schedule items (meals + exercises + rest)
CREATE TABLE schedule_items (
    id                  SERIAL PRIMARY KEY,
    schedule_id         INTEGER NOT NULL REFERENCES daily_schedules(id) ON DELETE CASCADE,

    -- Timing
    scheduled_time      TIME NOT NULL,              -- e.g. 08:00:00
    duration_minutes    INTEGER NOT NULL,

    -- Type — exactly one of food/exercise will be non-null
    item_type           TEXT NOT NULL CHECK (item_type IN ('meal','exercise','rest','water','sleep')),
    meal_plan_item_id   INTEGER REFERENCES meal_plan_items(id),    -- if meal
    exercise_id         INTEGER REFERENCES exercises(id),          -- if exercise

    -- For exercises
    sets                INTEGER,
    reps_or_duration    INTEGER,                    -- reps, seconds, or meters
    calories_burned     INTEGER,                    -- calculated from MET formula

    -- For meals
    calories_consumed   INTEGER,

    -- Completion
    is_completed        BOOLEAN DEFAULT false,
    completed_at        TIMESTAMPTZ,
    user_feedback       TEXT CHECK (user_feedback IN ('too_easy','just_right','too_hard','skipped')),

    display_order       INTEGER NOT NULL            -- sort order within the day
);

CREATE INDEX idx_schedule_items_schedule ON schedule_items(schedule_id);
CREATE INDEX idx_schedule_items_type ON schedule_items(item_type);


-- ============================================================
-- SECTION 12: USER PROGRESS + ADAPTIVE ENGINE
-- Tracks weight, BMI, exercise completion over time.
-- Powers the adaptive schedule from week 3 onwards.
-- ============================================================


-- 12A. User weekly progress check-ins
CREATE TABLE user_progress (
    id                  SERIAL PRIMARY KEY,
    user_id             UUID NOT NULL REFERENCES user_profiles(id) ON DELETE CASCADE,
    check_in_date       DATE NOT NULL,
    week_number         INTEGER NOT NULL,           -- week 1, 2, 3... from start date

    -- Body metrics
    weight_kg           NUMERIC(5,1) NOT NULL,
    bmi_value           NUMERIC(5,2) NOT NULL,      -- calculated from weight + height
    bmi_category        TEXT NOT NULL,              -- 'underweight','normal','overweight','obese_1','obese_2'
    bmi_standard_used   TEXT NOT NULL,              -- 'WHO_GLOBAL' or 'WHO_ASIAN'

    -- Progress vs target
    weight_change_kg    NUMERIC(5,2),               -- vs previous check-in (negative = lost)
    target_weight_kg    NUMERIC(5,1),
    distance_to_target  NUMERIC(5,2),               -- kg remaining to target

    -- Weekly compliance
    meals_completed_pct INTEGER,                    -- % of scheduled meals eaten
    exercises_completed_pct INTEGER,                -- % of scheduled exercises done

    -- Adaptive trigger flags
    trigger_increase_exercise   BOOLEAN DEFAULT false,  -- progress slower than expected
    trigger_decrease_exercise   BOOLEAN DEFAULT false,  -- user struggling with current load
    trigger_adjust_calories     BOOLEAN DEFAULT false,  -- calorie adjustment needed

    notes               TEXT,
    created_at          TIMESTAMPTZ DEFAULT NOW(),

    UNIQUE(user_id, check_in_date)
);

CREATE INDEX idx_progress_user ON user_progress(user_id);
CREATE INDEX idx_progress_date ON user_progress(check_in_date);


-- 12B. User exercise preferences (per movement pattern)
-- Tracks current difficulty and user feedback per exercise type.
CREATE TABLE user_exercise_prefs (
    id                      SERIAL PRIMARY KEY,
    user_id                 UUID NOT NULL REFERENCES user_profiles(id) ON DELETE CASCADE,
    movement_pattern        TEXT NOT NULL,              -- matches exercise_progressions.movement_pattern
    current_difficulty      TEXT NOT NULL DEFAULT 'easy'
                                CHECK (current_difficulty IN ('easy','medium','hard')),

    -- Feedback counters (reset each week)
    too_easy_count          INTEGER DEFAULT 0,          -- marked too easy N times this week
    too_hard_count          INTEGER DEFAULT 0,          -- marked too hard N times this week

    -- Upgrade/downgrade history
    last_upgraded_at        TIMESTAMPTZ,
    last_downgraded_at      TIMESTAMPTZ,

    -- User consent for auto-suggestions
    allow_suggestions       BOOLEAN DEFAULT true,       -- can we suggest difficulty changes

    updated_at              TIMESTAMPTZ DEFAULT NOW(),

    UNIQUE(user_id, movement_pattern)
);

CREATE INDEX idx_ex_prefs_user ON user_exercise_prefs(user_id);


-- ============================================================
-- END OF SCHEMA — COMPLETE
-- Total tables: 30
-- Sections:
--   1. Reference (data_sources, culinary_roles, allergens, dietary_restrictions)
--   2. Foods (foods, food_nutrition, food_allergens, food_dietary)
--   3. Availability (countries, food_availability)
--   4. Pricing (food_prices_base, food_prices_country)
--   5. Substitution (food_substitutions)
--   6. Users (user_profiles, user_allergens, user_dietary_restrictions,
--             user_food_overrides, user_custom_foods, community_price_reports)
--   7. Meal Plans (meal_plans, meal_plan_items)
--   8. Audit (audit_log)
--   9. BMI Standards (bmi_standards, ethnicity_bmi_map, country_bmi_standard)
--  10. Exercises (exercise_categories, exercises, exercise_progressions)
--  11. Daily Schedule (daily_schedules, schedule_items)
--  12. User Progress + Adaptive Engine (user_progress, user_exercise_prefs)
-- ============================================================
