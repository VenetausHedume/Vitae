"""
VITAE — Step 1: Import Countries
Populates the countries table with all major countries,
currencies, continents, and World Bank PPP factors.

Run first — other import scripts depend on this table.

Usage: python scripts/import_countries.py
"""

import os, sys, requests
from dotenv import load_dotenv

load_dotenv()

SUPABASE_URL = os.getenv("SUPABASE_URL")
SERVICE_KEY  = os.getenv("SUPABASE_SERVICE_KEY")

if not SERVICE_KEY:
    print("\n  ERROR: SUPABASE_SERVICE_KEY not found in .env")
    print("  Open your .env file and paste your service_role key.\n")
    sys.exit(1)

HEADERS = {
    "apikey": SERVICE_KEY,
    "Authorization": f"Bearer {SERVICE_KEY}",
    "Content-Type": "application/json",
    "Prefer": "resolution=merge-duplicates"
}

# ── Country data ─────────────────────────────────────────────────────────────
# Fields: iso2, iso3, name, continent, currency_code, currency_symbol,
#         ppp_factor (World Bank 2023), ppp_year
#
# PPP factors sourced from World Bank ICP 2023
# https://data.worldbank.org/indicator/PA.NUS.PPP
# PPP factor = local currency units per international dollar
# Example: India PPP = 24.13 means ₹24.13 = $1 in purchasing power

COUNTRIES = [
    # ── South Asia ────────────────────────────────────────────────────────────
    ("IN","IND","India",          "Asia",    "INR","₹",    24.13, 2023),
    ("PK","PAK","Pakistan",       "Asia",    "PKR","₨",   102.50, 2023),
    ("BD","BGD","Bangladesh",     "Asia",    "BDT","৳",    50.20, 2023),
    ("LK","LKA","Sri Lanka",      "Asia",    "LKR","Rs",  120.40, 2023),
    ("NP","NPL","Nepal",          "Asia",    "NPR","Rs",   47.60, 2023),

    # ── East Asia ─────────────────────────────────────────────────────────────
    ("CN","CHN","China",          "Asia",    "CNY","¥",     4.19, 2023),
    ("JP","JPN","Japan",          "Asia",    "JPY","¥",   101.40, 2023),
    ("KR","KOR","South Korea",    "Asia",    "KRW","₩",   874.20, 2023),
    ("TW","TWN","Taiwan",         "Asia",    "TWD","NT$",  15.60, 2023),

    # ── Southeast Asia ────────────────────────────────────────────────────────
    ("ID","IDN","Indonesia",      "Asia",    "IDR","Rp", 5012.00, 2023),
    ("TH","THA","Thailand",       "Asia",    "THB","฿",   13.80, 2023),
    ("VN","VNM","Vietnam",        "Asia",    "VND","₫", 8250.00, 2023),
    ("PH","PHL","Philippines",    "Asia",    "PHP","₱",   24.50, 2023),
    ("MY","MYS","Malaysia",       "Asia",    "MYR","RM",   1.79, 2023),
    ("SG","SGP","Singapore",      "Asia",    "SGD","S$",   0.86, 2023),
    ("MM","MMR","Myanmar",        "Asia",    "MMK","K",  830.00, 2023),
    ("KH","KHM","Cambodia",       "Asia",    "KHR","៛", 1840.00, 2023),

    # ── Middle East ───────────────────────────────────────────────────────────
    ("SA","SAU","Saudi Arabia",   "Asia",    "SAR","﷼",   1.84, 2023),
    ("AE","ARE","UAE",            "Asia",    "AED","د.إ",  1.62, 2023),
    ("TR","TUR","Turkey",         "Asia",    "TRY","₺",   11.20, 2023),
    ("IR","IRN","Iran",           "Asia",    "IRR","﷼", 42000.0, 2023),
    ("IQ","IRQ","Iraq",           "Asia",    "IQD","ع.د", 580.0, 2023),

    # ── Americas ──────────────────────────────────────────────────────────────
    ("US","USA","United States",  "Americas","USD","$",    1.00, 2023),
    ("CA","CAN","Canada",         "Americas","CAD","CA$",  1.28, 2023),
    ("MX","MEX","Mexico",         "Americas","MXN","$",    9.40, 2023),
    ("BR","BRA","Brazil",         "Americas","BRL","R$",   2.30, 2023),
    ("AR","ARG","Argentina",      "Americas","ARS","$",   80.20, 2023),
    ("CO","COL","Colombia",       "Americas","COP","$",  1240.0, 2023),
    ("PE","PER","Peru",           "Americas","PEN","S/",   1.90, 2023),
    ("CL","CHL","Chile",          "Americas","CLP","$",  470.00, 2023),
    ("VE","VEN","Venezuela",      "Americas","VES","Bs",   4.80, 2023),

    # ── Europe ────────────────────────────────────────────────────────────────
    ("DE","DEU","Germany",        "Europe",  "EUR","€",    0.77, 2023),
    ("FR","FRA","France",         "Europe",  "EUR","€",    0.77, 2023),
    ("GB","GBR","United Kingdom", "Europe",  "GBP","£",    0.68, 2023),
    ("IT","ITA","Italy",          "Europe",  "EUR","€",    0.77, 2023),
    ("ES","ESP","Spain",          "Europe",  "EUR","€",    0.77, 2023),
    ("PL","POL","Poland",         "Europe",  "PLN","zł",   2.10, 2023),
    ("RU","RUS","Russia",         "Europe",  "RUB","₽",   41.80, 2023),
    ("NL","NLD","Netherlands",    "Europe",  "EUR","€",    0.77, 2023),
    ("SE","SWE","Sweden",         "Europe",  "SEK","kr",   9.40, 2023),
    ("NO","NOR","Norway",         "Europe",  "NOK","kr",   9.80, 2023),
    ("CH","CHE","Switzerland",    "Europe",  "CHF","Fr",   0.92, 2023),
    ("UA","UKR","Ukraine",        "Europe",  "UAH","₴",   14.90, 2023),

    # ── Africa ────────────────────────────────────────────────────────────────
    ("NG","NGA","Nigeria",        "Africa",  "NGN","₦",  440.00, 2023),
    ("ET","ETH","Ethiopia",       "Africa",  "ETB","Br",   35.80, 2023),
    ("EG","EGY","Egypt",          "Africa",  "EGP","£",    9.80, 2023),
    ("ZA","ZAF","South Africa",   "Africa",  "ZAR","R",    8.40, 2023),
    ("KE","KEN","Kenya",          "Africa",  "KES","Ksh",  50.20, 2023),
    ("GH","GHA","Ghana",          "Africa",  "GHS","₵",    6.90, 2023),
    ("TZ","TZA","Tanzania",       "Africa",  "TZS","Sh", 1740.0, 2023),
    ("MA","MAR","Morocco",        "Africa",  "MAD","د.م.", 3.90, 2023),
    ("CI","CIV","Côte d'Ivoire",  "Africa",  "XOF","CFA", 340.0, 2023),

    # ── Oceania ───────────────────────────────────────────────────────────────
    ("AU","AUS","Australia",      "Oceania", "AUD","A$",   1.46, 2023),
    ("NZ","NZL","New Zealand",    "Oceania", "NZD","NZ$",  1.54, 2023),

    # ── Central Asia ──────────────────────────────────────────────────────────
    ("KZ","KAZ","Kazakhstan",     "Asia",    "KZT","₸",  220.00, 2023),
    ("UZ","UZB","Uzbekistan",     "Asia",    "UZS","so'm",2800.0, 2023),
]

def upsert_countries():
    payload = [
        {
            "iso2": c[0], "iso3": c[1], "name": c[2],
            "continent": c[3], "currency_code": c[4],
            "currency_symbol": c[5], "ppp_factor": c[6],
            "ppp_year": c[7], "is_active": True
        }
        for c in COUNTRIES
    ]

    r = requests.post(
        f"{SUPABASE_URL}/rest/v1/countries",
        headers=HEADERS,
        json=payload,
        timeout=30
    )

    if r.status_code in (200, 201):
        print(f"  [+] Inserted/updated {len(payload)} countries")
        return True
    else:
        print(f"  [X] Failed: {r.status_code} — {r.text[:200]}")
        return False

def set_asian_bmi_standards():
    """
    Set the WHO Asian BMI standard for all Asian countries.
    All others default to WHO_GLOBAL (already the default in schema).
    """
    asian_iso2 = [
        "IN","PK","BD","LK","NP",   # South Asia
        "CN","JP","KR","TW",         # East Asia
        "ID","TH","VN","PH","MY",    # Southeast Asia
        "SG","MM","KH",
    ]

    # First get country IDs for Asian countries
    iso2_list = ",".join(f'"{x}"' for x in asian_iso2)
    r = requests.get(
        f"{SUPABASE_URL}/rest/v1/countries?iso2=in.({','.join(asian_iso2)})&select=id,iso2",
        headers=HEADERS,
        timeout=15
    )

    if r.status_code != 200:
        print(f"  [X] Could not fetch Asian country IDs: {r.status_code}")
        return

    countries = r.json()
    if not countries:
        print("  [!] No Asian countries found — run countries import first")
        return

    payload = [
        {"country_id": c["id"], "bmi_standard_code": "WHO_ASIAN",
         "reason": "WHO Expert Consultation 2004 — Asian-adjusted thresholds apply"}
        for c in countries
    ]

    r2 = requests.post(
        f"{SUPABASE_URL}/rest/v1/country_bmi_standard",
        headers={**HEADERS, "Prefer": "resolution=merge-duplicates"},
        json=payload,
        timeout=30
    )

    if r2.status_code in (200, 201):
        print(f"  [+] Set WHO_ASIAN BMI standard for {len(payload)} countries")
    else:
        print(f"  [X] BMI standard insert failed: {r2.status_code} — {r2.text[:200]}")


# ── Run ───────────────────────────────────────────────────────────────────────
print("\n" + "=" * 50)
print("  VITAE — Importing Countries")
print("=" * 50 + "\n")

if upsert_countries():
    print("\n  Setting BMI standards...")
    set_asian_bmi_standards()
    print(f"\n  Done. {len(COUNTRIES)} countries ready.\n")
else:
    print("\n  Import failed. Check your service_role key in .env\n")
