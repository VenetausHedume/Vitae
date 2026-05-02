-- ============================================================
-- VITAE — RLS Policies v2.0
-- Run after schema_v2.sql
-- ============================================================

-- Enable RLS on all new tables
ALTER TABLE cooking_equipment          ENABLE ROW LEVEL SECURITY;
ALTER TABLE recipes                    ENABLE ROW LEVEL SECURITY;
ALTER TABLE recipe_ingredients         ENABLE ROW LEVEL SECURITY;
ALTER TABLE recipe_equipment           ENABLE ROW LEVEL SECURITY;
ALTER TABLE user_equipment             ENABLE ROW LEVEL SECURITY;
ALTER TABLE user_meat_preferences      ENABLE ROW LEVEL SECURITY;
ALTER TABLE medical_conditions         ENABLE ROW LEVEL SECURITY;
ALTER TABLE exercise_contraindications ENABLE ROW LEVEL SECURITY;
ALTER TABLE user_medical_profile       ENABLE ROW LEVEL SECURITY;

-- Public read — reference tables
CREATE POLICY "public read cooking_equipment"
    ON cooking_equipment FOR SELECT TO anon, authenticated USING (true);

CREATE POLICY "public read recipes"
    ON recipes FOR SELECT TO anon, authenticated USING (is_active = true);

CREATE POLICY "public read recipe_ingredients"
    ON recipe_ingredients FOR SELECT TO anon, authenticated USING (true);

CREATE POLICY "public read recipe_equipment"
    ON recipe_equipment FOR SELECT TO anon, authenticated USING (true);

CREATE POLICY "public read medical_conditions"
    ON medical_conditions FOR SELECT TO anon, authenticated USING (true);

CREATE POLICY "public read exercise_contraindications"
    ON exercise_contraindications FOR SELECT TO anon, authenticated USING (true);

-- Owner only — user tables
CREATE POLICY "users manage own equipment"
    ON user_equipment FOR ALL TO authenticated
    USING (auth.uid() = user_id)
    WITH CHECK (auth.uid() = user_id);

CREATE POLICY "users manage own meat preferences"
    ON user_meat_preferences FOR ALL TO authenticated
    USING (auth.uid() = user_id)
    WITH CHECK (auth.uid() = user_id);

CREATE POLICY "users manage own medical profile"
    ON user_medical_profile FOR ALL TO authenticated
    USING (auth.uid() = user_id)
    WITH CHECK (auth.uid() = user_id);
