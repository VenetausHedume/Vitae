-- ============================================================
-- VITAE — Row Level Security Policies
-- Version: 1.0.0  |  Day 2, Week 1
-- Run this IMMEDIATELY after schema.sql
-- ============================================================
-- Three security profiles used:
--   PUBLIC READ   — anyone can read, only service_role can write
--   OWNER ONLY    — user can only see/edit their own rows
--   WRITE PUBLIC  — anyone can insert, reading is restricted
-- ============================================================


-- ============================================================
-- STEP 1: Enable RLS on every table
-- This locks every table. Without a policy, nobody can access
-- anything — not even authenticated users.
-- ============================================================

ALTER TABLE data_sources               ENABLE ROW LEVEL SECURITY;
ALTER TABLE culinary_roles             ENABLE ROW LEVEL SECURITY;
ALTER TABLE allergens                  ENABLE ROW LEVEL SECURITY;
ALTER TABLE dietary_restrictions       ENABLE ROW LEVEL SECURITY;
ALTER TABLE foods                      ENABLE ROW LEVEL SECURITY;
ALTER TABLE food_nutrition             ENABLE ROW LEVEL SECURITY;
ALTER TABLE food_allergens             ENABLE ROW LEVEL SECURITY;
ALTER TABLE food_dietary               ENABLE ROW LEVEL SECURITY;
ALTER TABLE countries                  ENABLE ROW LEVEL SECURITY;
ALTER TABLE food_availability          ENABLE ROW LEVEL SECURITY;
ALTER TABLE food_prices_base           ENABLE ROW LEVEL SECURITY;
ALTER TABLE food_prices_country        ENABLE ROW LEVEL SECURITY;
ALTER TABLE food_substitutions         ENABLE ROW LEVEL SECURITY;
ALTER TABLE bmi_standards              ENABLE ROW LEVEL SECURITY;
ALTER TABLE ethnicity_bmi_map          ENABLE ROW LEVEL SECURITY;
ALTER TABLE country_bmi_standard       ENABLE ROW LEVEL SECURITY;
ALTER TABLE exercise_categories        ENABLE ROW LEVEL SECURITY;
ALTER TABLE exercises                  ENABLE ROW LEVEL SECURITY;
ALTER TABLE exercise_progressions      ENABLE ROW LEVEL SECURITY;
ALTER TABLE user_profiles              ENABLE ROW LEVEL SECURITY;
ALTER TABLE user_allergens             ENABLE ROW LEVEL SECURITY;
ALTER TABLE user_dietary_restrictions  ENABLE ROW LEVEL SECURITY;
ALTER TABLE user_food_overrides        ENABLE ROW LEVEL SECURITY;
ALTER TABLE user_custom_foods          ENABLE ROW LEVEL SECURITY;
ALTER TABLE user_notification_prefs    ENABLE ROW LEVEL SECURITY;
ALTER TABLE community_price_reports    ENABLE ROW LEVEL SECURITY;
ALTER TABLE food_submissions           ENABLE ROW LEVEL SECURITY;
ALTER TABLE meal_plans                 ENABLE ROW LEVEL SECURITY;
ALTER TABLE meal_plan_items            ENABLE ROW LEVEL SECURITY;
ALTER TABLE daily_schedules            ENABLE ROW LEVEL SECURITY;
ALTER TABLE schedule_items             ENABLE ROW LEVEL SECURITY;
ALTER TABLE user_progress              ENABLE ROW LEVEL SECURITY;
ALTER TABLE user_exercise_prefs        ENABLE ROW LEVEL SECURITY;
ALTER TABLE audit_log                  ENABLE ROW LEVEL SECURITY;


-- ============================================================
-- STEP 2: PUBLIC READ tables
-- Static reference data. Anyone can read.
-- Only service_role (our import scripts) can write.
-- ============================================================

-- data_sources
CREATE POLICY "public can read data_sources"
    ON data_sources FOR SELECT
    TO anon, authenticated
    USING (true);

-- culinary_roles
CREATE POLICY "public can read culinary_roles"
    ON culinary_roles FOR SELECT
    TO anon, authenticated
    USING (true);

-- allergens
CREATE POLICY "public can read allergens"
    ON allergens FOR SELECT
    TO anon, authenticated
    USING (true);

-- dietary_restrictions
CREATE POLICY "public can read dietary_restrictions"
    ON dietary_restrictions FOR SELECT
    TO anon, authenticated
    USING (true);

-- foods
CREATE POLICY "public can read foods"
    ON foods FOR SELECT
    TO anon, authenticated
    USING (is_active = true);

-- food_nutrition
CREATE POLICY "public can read food_nutrition"
    ON food_nutrition FOR SELECT
    TO anon, authenticated
    USING (true);

-- food_allergens
CREATE POLICY "public can read food_allergens"
    ON food_allergens FOR SELECT
    TO anon, authenticated
    USING (true);

-- food_dietary
CREATE POLICY "public can read food_dietary"
    ON food_dietary FOR SELECT
    TO anon, authenticated
    USING (true);

-- countries
CREATE POLICY "public can read countries"
    ON countries FOR SELECT
    TO anon, authenticated
    USING (is_active = true);

-- food_availability
CREATE POLICY "public can read food_availability"
    ON food_availability FOR SELECT
    TO anon, authenticated
    USING (true);

-- food_prices_base
CREATE POLICY "public can read food_prices_base"
    ON food_prices_base FOR SELECT
    TO anon, authenticated
    USING (true);

-- food_prices_country
CREATE POLICY "public can read food_prices_country"
    ON food_prices_country FOR SELECT
    TO anon, authenticated
    USING (true);

-- food_substitutions
CREATE POLICY "public can read food_substitutions"
    ON food_substitutions FOR SELECT
    TO anon, authenticated
    USING (role_compatible = true);   -- only show valid substitutions

-- bmi_standards
CREATE POLICY "public can read bmi_standards"
    ON bmi_standards FOR SELECT
    TO anon, authenticated
    USING (true);

-- ethnicity_bmi_map
CREATE POLICY "public can read ethnicity_bmi_map"
    ON ethnicity_bmi_map FOR SELECT
    TO anon, authenticated
    USING (true);

-- country_bmi_standard
CREATE POLICY "public can read country_bmi_standard"
    ON country_bmi_standard FOR SELECT
    TO anon, authenticated
    USING (true);

-- exercise_categories
CREATE POLICY "public can read exercise_categories"
    ON exercise_categories FOR SELECT
    TO anon, authenticated
    USING (true);

-- exercises
CREATE POLICY "public can read exercises"
    ON exercises FOR SELECT
    TO anon, authenticated
    USING (is_active = true);

-- exercise_progressions
CREATE POLICY "public can read exercise_progressions"
    ON exercise_progressions FOR SELECT
    TO anon, authenticated
    USING (true);


-- ============================================================
-- STEP 3: OWNER ONLY tables
-- Authenticated users can only see and edit their own rows.
-- auth.uid() is Supabase's built-in function that returns
-- the ID of the currently logged-in user.
-- ============================================================

-- user_profiles
CREATE POLICY "users can read own profile"
    ON user_profiles FOR SELECT
    TO authenticated
    USING (auth.uid() = id);

CREATE POLICY "users can update own profile"
    ON user_profiles FOR UPDATE
    TO authenticated
    USING (auth.uid() = id)
    WITH CHECK (auth.uid() = id);

CREATE POLICY "users can insert own profile"
    ON user_profiles FOR INSERT
    TO authenticated
    WITH CHECK (auth.uid() = id);

-- user_allergens
CREATE POLICY "users can manage own allergens"
    ON user_allergens FOR ALL
    TO authenticated
    USING (auth.uid() = user_id)
    WITH CHECK (auth.uid() = user_id);

-- user_dietary_restrictions
CREATE POLICY "users can manage own dietary restrictions"
    ON user_dietary_restrictions FOR ALL
    TO authenticated
    USING (auth.uid() = user_id)
    WITH CHECK (auth.uid() = user_id);

-- user_food_overrides
CREATE POLICY "users can manage own food overrides"
    ON user_food_overrides FOR ALL
    TO authenticated
    USING (auth.uid() = user_id)
    WITH CHECK (auth.uid() = user_id);

-- user_custom_foods
CREATE POLICY "users can manage own custom foods"
    ON user_custom_foods FOR ALL
    TO authenticated
    USING (auth.uid() = user_id)
    WITH CHECK (auth.uid() = user_id);

-- user_notification_prefs
CREATE POLICY "users can manage own notification prefs"
    ON user_notification_prefs FOR ALL
    TO authenticated
    USING (auth.uid() = user_id)
    WITH CHECK (auth.uid() = user_id);

-- meal_plans
CREATE POLICY "users can manage own meal plans"
    ON meal_plans FOR ALL
    TO authenticated
    USING (auth.uid() = user_id)
    WITH CHECK (auth.uid() = user_id);

-- meal_plan_items — access via meal_plan ownership
CREATE POLICY "users can manage own meal plan items"
    ON meal_plan_items FOR ALL
    TO authenticated
    USING (
        EXISTS (
            SELECT 1 FROM meal_plans
            WHERE meal_plans.id = meal_plan_items.meal_plan_id
            AND meal_plans.user_id = auth.uid()
        )
    );

-- daily_schedules
CREATE POLICY "users can manage own daily schedules"
    ON daily_schedules FOR ALL
    TO authenticated
    USING (auth.uid() = user_id)
    WITH CHECK (auth.uid() = user_id);

-- schedule_items — access via schedule ownership
CREATE POLICY "users can manage own schedule items"
    ON schedule_items FOR ALL
    TO authenticated
    USING (
        EXISTS (
            SELECT 1 FROM daily_schedules
            WHERE daily_schedules.id = schedule_items.schedule_id
            AND daily_schedules.user_id = auth.uid()
        )
    );

-- user_progress
CREATE POLICY "users can manage own progress"
    ON user_progress FOR ALL
    TO authenticated
    USING (auth.uid() = user_id)
    WITH CHECK (auth.uid() = user_id);

-- user_exercise_prefs
CREATE POLICY "users can manage own exercise prefs"
    ON user_exercise_prefs FOR ALL
    TO authenticated
    USING (auth.uid() = user_id)
    WITH CHECK (auth.uid() = user_id);


-- ============================================================
-- STEP 4: SPECIAL CASE tables
-- ============================================================

-- community_price_reports
-- Anyone logged in can submit a price report.
-- Nobody can read other users' raw reports (only aggregated medians
-- in food_prices_country are public — that aggregation runs server-side).
CREATE POLICY "authenticated users can submit price reports"
    ON community_price_reports FOR INSERT
    TO authenticated
    WITH CHECK (auth.uid() = user_id);

CREATE POLICY "users can read own price reports"
    ON community_price_reports FOR SELECT
    TO authenticated
    USING (auth.uid() = user_id);

-- food_submissions
-- Users can submit and read their own submissions.
-- Only service_role can approve or reject (no policy needed — service_role bypasses RLS).
CREATE POLICY "users can submit foods"
    ON food_submissions FOR INSERT
    TO authenticated
    WITH CHECK (auth.uid() = submitted_by);

CREATE POLICY "users can read own submissions"
    ON food_submissions FOR SELECT
    TO authenticated
    USING (auth.uid() = submitted_by);

-- audit_log
-- Nobody can read or write the audit log via the API.
-- Only service_role (backend) writes to it.
-- This protects the integrity of the audit trail.
-- (No policy created = total block for anon and authenticated roles)


-- ============================================================
-- STEP 5: Verify RLS is active
-- Run this query after applying policies to confirm.
-- Every table should show rowsecurity = true.
-- ============================================================

-- SELECT tablename, rowsecurity
-- FROM pg_tables
-- WHERE schemaname = 'public'
-- ORDER BY tablename;

-- ============================================================
-- END OF RLS POLICIES
-- ============================================================
