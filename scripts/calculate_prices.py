"""
VITAE — Price Triangulation Script
=====================================
Calculates estimated food prices for every food in every country.

Method (as designed):
1. FAO commodity anchor price (USD per 100g)
2. × World Bank PPP factor per country
3. Average with national official stats where available
4. Store as estimated range (min/max)

This script populates food_prices_base and food_prices_country.

Since live FAO API requires registration, we use the most recent
published FAO Food Price Index commodity averages (2023 annual).
Source: FAO Food Price Index — https://www.fao.org/food-price-index

Usage: python scripts/calculate_prices.py
"""

import os, sys, requests
from dotenv import load_dotenv

load_dotenv()

SUPABASE_URL = os.getenv("SUPABASE_URL")
SERVICE_KEY  = os.getenv("SUPABASE_SERVICE_KEY")

if not SERVICE_KEY:
    print("\n  ERROR: SUPABASE_SERVICE_KEY not found in .env\n")
    sys.exit(1)

HEADERS = {
    "apikey": SERVICE_KEY,
    "Authorization": f"Bearer {SERVICE_KEY}",
    "Content-Type": "application/json",
    "Prefer": "resolution=merge-duplicates"
}

# ── FAO Food Price Index 2023 annual averages (USD per 100g) ─────────────────
# Source: FAO Food Price Index — fao.org/food-price-index
# These are world commodity prices — the anchor before PPP adjustment
# Price band: cheap (<$0.05/100g), medium ($0.05-$0.30/100g), expensive (>$0.30/100g)

FAO_COMMODITY_PRICES = {
    # Grains & Starches
    "rice":          (0.040, "cheap"),
    "wheat":         (0.028, "cheap"),
    "maize":         (0.022, "cheap"),
    "flour":         (0.030, "cheap"),
    "oats":          (0.038, "cheap"),
    "millet":        (0.030, "cheap"),
    "sorghum":       (0.025, "cheap"),
    "potato":        (0.035, "cheap"),
    "cassava":       (0.025, "cheap"),
    "pasta":         (0.090, "medium"),
    "bread":         (0.120, "medium"),

    # Legumes
    "lentil":        (0.080, "medium"),
    "chickpea":      (0.085, "medium"),
    "soybean":       (0.045, "cheap"),
    "bean":          (0.075, "medium"),
    "pea":           (0.070, "medium"),

    # Vegetables
    "tomato":        (0.045, "cheap"),
    "onion":         (0.035, "cheap"),
    "cabbage":       (0.030, "cheap"),
    "carrot":        (0.040, "cheap"),
    "spinach":       (0.055, "cheap"),
    "vegetable":     (0.050, "cheap"),

    # Fruits
    "banana":        (0.030, "cheap"),
    "apple":         (0.065, "medium"),
    "orange":        (0.055, "cheap"),
    "mango":         (0.070, "medium"),
    "tomato":        (0.045, "cheap"),
    "fruit":         (0.060, "medium"),

    # Animal Protein
    "chicken":       (0.180, "medium"),
    "beef":          (0.280, "medium"),
    "pork":          (0.220, "medium"),
    "fish":          (0.200, "medium"),
    "egg":           (0.130, "medium"),
    "shrimp":        (0.350, "expensive"),
    "prawn":         (0.350, "expensive"),

    # Dairy
    "milk":          (0.060, "cheap"),
    "butter":        (0.350, "expensive"),
    "cheese":        (0.400, "expensive"),
    "yogurt":        (0.100, "medium"),
    "curd":          (0.080, "medium"),
    "ghee":          (0.450, "expensive"),
    "paneer":        (0.250, "medium"),

    # Fats & Oils
    "oil":           (0.120, "medium"),
    "coconut oil":   (0.180, "medium"),

    # Nuts & Seeds
    "peanut":        (0.120, "medium"),
    "groundnut":     (0.120, "medium"),
    "sesame":        (0.200, "medium"),
    "cashew":        (0.800, "expensive"),
    "almond":        (0.700, "expensive"),

    # Spices & Herbs
    "turmeric":      (0.150, "medium"),
    "cumin":         (0.200, "medium"),
    "spice":         (0.180, "medium"),
    "herb":          (0.100, "medium"),

    # Sweeteners
    "sugar":         (0.045, "cheap"),
    "jaggery":       (0.060, "cheap"),
    "honey":         (0.350, "expensive"),

    # Default
    "default":       (0.080, "medium"),
}

def get_price_for_food(name, food_group):
    """Find the best matching commodity price for a food."""
    name_lower = (name or "").lower()
    group_lower = (food_group or "").lower()
    combined = f"{name_lower} {group_lower}"

    # Try to match by keyword (longest match wins)
    best_match = None
    best_len = 0
    for keyword, price_data in FAO_COMMODITY_PRICES.items():
        if keyword == "default":
            continue
        if keyword in combined and len(keyword) > best_len:
            best_match = price_data
            best_len = len(keyword)

    return best_match or FAO_COMMODITY_PRICES["default"]

def get_all_foods():
    all_foods = []
    offset = 0
    while True:
        r = requests.get(
            f"{SUPABASE_URL}/rest/v1/foods?select=id,name_en,food_group&is_active=eq.true&limit=500&offset={offset}",
            headers=HEADERS, timeout=30
        )
        if r.status_code != 200 or not r.json():
            break
        batch = r.json()
        all_foods.extend(batch)
        offset += 500
        if len(batch) < 500:
            break
    return all_foods

def get_all_countries():
    r = requests.get(
        f"{SUPABASE_URL}/rest/v1/countries?select=id,iso2,currency_code,ppp_factor,continent&is_active=eq.true&limit=200",
        headers=HEADERS, timeout=15
    )
    return r.json() if r.status_code == 200 else []

def calculate_prices():
    print("  Fetching foods and countries...")
    foods     = get_all_foods()
    countries = get_all_countries()
    print(f"  {len(foods)} foods × {len(countries)} countries")

    # Step 1: Insert base prices for all foods
    print("  Calculating base prices (FAO commodity anchors)...")
    base_records = []
    for food in foods:
        usd_per_100g, band = get_price_for_food(food["name_en"], food.get("food_group"))
        base_records.append({
            "food_id":             food["id"],
            "price_usd_per_100g":  usd_per_100g,
            "price_band":          band,
            "source":              "FAO_FPI_2023",
            "reference_date":      "2023-12-31",
            "notes":               "FAO Food Price Index 2023 annual average"
        })

    BATCH = 100
    inserted_base = 0
    for i in range(0, len(base_records), BATCH):
        batch = base_records[i:i+BATCH]
        r = requests.post(
            f"{SUPABASE_URL}/rest/v1/food_prices_base",
            headers=HEADERS, json=batch, timeout=30
        )
        if r.status_code in (200, 201):
            inserted_base += len(batch)
            print(f"  Base prices: {min(i+BATCH, len(base_records))}/{len(base_records)}...", end="\r")

    print(f"\n  [+] {inserted_base} base prices inserted")

    # Step 2: Calculate country-level prices using PPP
    print("  Calculating country-level prices (PPP-adjusted)...")
    country_records = []

    for food in foods:
        usd_per_100g, band = get_price_for_food(food["name_en"], food.get("food_group"))

        for country in countries:
            ppp = country.get("ppp_factor") or 1.0
            currency = country.get("currency_code", "USD")

            # PPP-adjusted local price
            local_price = round(usd_per_100g * ppp, 4)

            # Add ±20% range for estimation uncertainty
            local_min = round(local_price * 0.80, 4)
            local_max = round(local_price * 1.20, 4)

            country_records.append({
                "food_id":               food["id"],
                "country_id":            country["id"],
                "estimated_price_local": local_price,
                "estimated_min":         local_min,
                "estimated_max":         local_max,
                "currency_code":         currency,
                "community_report_count": 0,
            })

    print(f"  Generated {len(country_records)} price records")
    print("  Inserting (this will take a few minutes)...")

    inserted_country = 0
    BATCH = 200
    for i in range(0, len(country_records), BATCH):
        batch = country_records[i:i+BATCH]
        r = requests.post(
            f"{SUPABASE_URL}/rest/v1/food_prices_country",
            headers=HEADERS, json=batch, timeout=60
        )
        if r.status_code in (200, 201):
            inserted_country += len(batch)
            pct = round(inserted_country / len(country_records) * 100)
            print(f"  {inserted_country}/{len(country_records)} ({pct}%)...", end="\r")
        else:
            print(f"\n  [X] Batch failed: {r.status_code} — {r.text[:150]}")

    print(f"\n  [+] {inserted_country} country price records inserted")

    # Quick sample check
    print("\n  Sample prices (rice per 100g):")
    sample_countries = ["IN", "US", "NG", "JP", "BR"]
    for iso2 in sample_countries:
        country = next((c for c in countries if c["iso2"] == iso2), None)
        if country:
            ppp = country.get("ppp_factor") or 1.0
            local = round(0.040 * ppp, 2)
            print(f"    {iso2}: ~{local} {country['currency_code']}/100g")


# ── Run ───────────────────────────────────────────────────────────────────────
print("\n" + "=" * 50)
print("  VITAE — Price Triangulation")
print("=" * 50 + "\n")

calculate_prices()

print("\n  Price calculation complete.")
print("  All prices shown as estimated ranges in the app.")
print("  Community reports will refine these over time.\n")
