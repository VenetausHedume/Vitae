-- ============================================================
-- VITAE — recipe_nutrition table
-- Unified nutrition database for ALL 6,327 recipes.
-- Both per_serving and per_100g stored.
-- ============================================================

CREATE TABLE recipe_nutrition (
    id                      SERIAL PRIMARY KEY,
    recipe_id               INTEGER NOT NULL REFERENCES recipes(id) ON DELETE CASCADE UNIQUE,

    -- Per serving values
    calories_per_serving    NUMERIC(8,2),
    protein_per_serving     NUMERIC(8,3),
    carbs_per_serving       NUMERIC(8,3),
    fat_per_serving         NUMERIC(8,3),
    fibre_per_serving       NUMERIC(8,3),

    -- Per 100g values
    calories_per_100g       NUMERIC(8,2),
    protein_per_100g        NUMERIC(8,3),
    carbs_per_100g          NUMERIC(8,3),
    fat_per_100g            NUMERIC(8,3),
    fibre_per_100g          NUMERIC(8,3),

    -- Metadata
    calculation_method      TEXT NOT NULL DEFAULT 'pre_calculated',
        -- 'pre_calculated'       = from INDB or FNDDS (already verified)
        -- 'ingredient_calculation' = calculated from food_nutrition table
    data_completeness       TEXT,           -- e.g. "6/7_ingredients_matched"
    last_calculated         TIMESTAMPTZ DEFAULT NOW(),

    CONSTRAINT chk_method CHECK (
        calculation_method IN ('pre_calculated', 'ingredient_calculation')
    )
);

CREATE INDEX idx_recipe_nutrition_recipe ON recipe_nutrition(recipe_id);

-- RLS
ALTER TABLE recipe_nutrition ENABLE ROW LEVEL SECURITY;
CREATE POLICY "public read recipe_nutrition"
    ON recipe_nutrition FOR SELECT TO anon, authenticated USING (true);
