-- User profiles table linked to Supabase Auth
CREATE TABLE IF NOT EXISTS user_profiles (
    id UUID PRIMARY KEY REFERENCES auth.users(id) ON DELETE CASCADE,
    name TEXT,
    age INTEGER,
    weight_kg NUMERIC,
    height_cm NUMERIC,
    sex TEXT DEFAULT 'male',
    activity_level TEXT DEFAULT 'lightly_active',
    country_iso2 TEXT DEFAULT 'IN',
    country_id INTEGER DEFAULT 1,
    ppp_factor NUMERIC DEFAULT 24.13,
    currency_code TEXT DEFAULT 'INR',
    continent TEXT DEFAULT 'Asia',
    ethnicity TEXT,
    city_tier TEXT DEFAULT 'METRO',
    daily_budget_local NUMERIC,
    dietary_restrictions TEXT[] DEFAULT '{}',
    eats_beef BOOLEAN DEFAULT true,
    eats_pork BOOLEAN DEFAULT true,
    eats_chicken BOOLEAN DEFAULT true,
    eats_mutton BOOLEAN DEFAULT true,
    eats_seafood BOOLEAN DEFAULT true,
    eats_eggs BOOLEAN DEFAULT true,
    equipment TEXT[] DEFAULT ARRAY['GAS_STOVE'],
    region_label TEXT,
    created_at TIMESTAMPTZ DEFAULT now(),
    updated_at TIMESTAMPTZ DEFAULT now()
);

-- Enable RLS
ALTER TABLE user_profiles ENABLE ROW LEVEL SECURITY;

-- Users can only read/write their own profile
CREATE POLICY "Users can view own profile" ON user_profiles
    FOR SELECT USING (auth.uid() = id);
CREATE POLICY "Users can insert own profile" ON user_profiles
    FOR INSERT WITH CHECK (auth.uid() = id);
CREATE POLICY "Users can update own profile" ON user_profiles
    FOR UPDATE USING (auth.uid() = id);
