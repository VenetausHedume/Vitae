"""
VITAE - Cuisine Mapping Helper
================================
Maps individual cuisine_type values to broader cuisine GROUPS,
and provides country-default cuisine preferences.

This is the foundation for cultural fit scoring in recommendation.py.
"""
from typing import Optional


# ──────────────────────────────────────────────────────────────
# Cuisine groups: maps individual cuisine_type → group label
# ──────────────────────────────────────────────────────────────
# Every cuisine_type in the database belongs to exactly ONE group.
# Recipes are scored against the user's preferred groups.

CUISINE_TO_GROUP = {
    # ─── Indian Subcontinent ───
    "indian":         "indian",
    "north_indian":   "indian",
    "pan_indian":     "indian",
    "south_indian":   "indian",
    "bengali":        "indian",
    "punjabi":        "indian",
    "gujarati":       "indian",

    # ─── Chinese ───
    "chinese":        "chinese",
    "cantonese":      "chinese",
    "sichuan":        "chinese",
    "hunan":          "chinese",
    "shandong":       "chinese",

    # ─── East Asian (non-Chinese) ───
    "japanese":       "japanese",
    "korean":         "korean",

    # ─── Southeast Asian ───
    "thai":           "southeast_asian",
    "vietnamese":     "southeast_asian",
    "filipino":       "southeast_asian",
    "indonesian":     "southeast_asian",
    "malaysian":      "southeast_asian",
    "singaporean":    "southeast_asian",
    "burmese":        "southeast_asian",
    "cambodian":      "southeast_asian",
    "laotian":        "southeast_asian",

    # ─── Latin American ───
    "mexican":        "latin_american",
    "brazilian":      "latin_american",
    "peruvian":       "latin_american",
    "colombian":      "latin_american",
    "venezuelan":     "latin_american",
    "argentine":      "latin_american",
    "chilean":        "latin_american",
    "ecuadorian":     "latin_american",
    "costa_rican":    "latin_american",
    "caribbean":      "latin_american",
    "cuban":          "latin_american",
    "puerto_rican":   "latin_american",
    "dominican":      "latin_american",
    "jamaican":       "latin_american",
    "latin_american": "latin_american",

    # ─── Middle Eastern / Levantine ───
    "middle_eastern": "middle_eastern",
    "levantine":      "middle_eastern",
    "lebanese":       "middle_eastern",
    "syrian":         "middle_eastern",
    "jordanian":      "middle_eastern",
    "egyptian":       "middle_eastern",
    "iraqi":          "middle_eastern",
    "iranian":        "middle_eastern",
    "turkish":        "middle_eastern",
    "moroccan":       "middle_eastern",
    "tunisian":       "middle_eastern",

    # ─── African ───
    "nigerian":       "african",
    "ghanaian":       "african",
    "senegalese":     "african",
    "kenyan":         "african",
    "ethiopian":      "african",
    "tanzanian":      "african",
    "ugandan":        "african",
    "south_african":  "african",
    "swahili":        "african",
    "west_african":   "african",
    "east_african":   "african",
    "north_african":  "african",
    "african":        "african",

    # ─── Western (American/European) ───
    "western":        "western",
    "american":       "western",
    "british":        "western",
    "french":         "western",
    "italian":        "western",
    "spanish":        "western",
    "german":         "western",
    "greek":          "western",
    "scandinavian":   "western",
    "russian":        "western",
    "polish":         "western",
}


def get_cuisine_group(cuisine_type: Optional[str]) -> str:
    """Get the broad group for a specific cuisine_type. Returns 'other' if unknown."""
    if not cuisine_type:
        return "other"
    return CUISINE_TO_GROUP.get(cuisine_type.lower().strip(), "other")


# ──────────────────────────────────────────────────────────────
# Country → preferred cuisine groups (defaults)
# ──────────────────────────────────────────────────────────────
# Each country maps to (primary_groups, secondary_groups)
# Primary = native cuisine, Secondary = familiar/diaspora cuisines
# Used when user hasn't manually set preferred_cuisines.

COUNTRY_DEFAULT_CUISINES = {
    # South Asia
    "IN": (["indian"], ["chinese", "western"]),       # India
    "PK": (["indian"], ["middle_eastern", "western"]), # Pakistan
    "BD": (["indian"], ["chinese", "western"]),       # Bangladesh
    "LK": (["indian"], ["chinese", "western"]),       # Sri Lanka
    "NP": (["indian"], ["chinese", "western"]),       # Nepal

    # East Asia
    "CN": (["chinese"], ["japanese", "korean"]),
    "TW": (["chinese"], ["japanese", "western"]),
    "HK": (["chinese"], ["western", "japanese"]),
    "JP": (["japanese"], ["chinese", "korean", "western"]),
    "KR": (["korean"], ["japanese", "chinese", "western"]),

    # Southeast Asia
    "TH": (["southeast_asian"], ["chinese", "indian", "western"]),
    "VN": (["southeast_asian"], ["chinese", "western", "french"]),
    "PH": (["southeast_asian"], ["western", "chinese", "spanish"]),
    "ID": (["southeast_asian"], ["chinese", "indian", "middle_eastern"]),
    "MY": (["southeast_asian"], ["chinese", "indian"]),
    "SG": (["southeast_asian"], ["chinese", "indian", "western"]),
    "MM": (["southeast_asian"], ["indian", "chinese"]),
    "KH": (["southeast_asian"], ["chinese", "french"]),
    "LA": (["southeast_asian"], ["thai", "chinese"]),

    # Latin America
    "MX": (["latin_american"], ["western"]),
    "BR": (["latin_american"], ["western", "japanese", "italian"]),
    "PE": (["latin_american"], ["chinese", "japanese", "western"]),
    "CO": (["latin_american"], ["western"]),
    "VE": (["latin_american"], ["western", "italian"]),
    "AR": (["latin_american"], ["italian", "spanish", "western"]),
    "CL": (["latin_american"], ["western"]),
    "EC": (["latin_american"], ["western"]),
    "CR": (["latin_american"], ["western"]),
    "CU": (["latin_american"], ["western"]),
    "DO": (["latin_american"], ["western"]),
    "JM": (["latin_american"], ["indian", "western", "african"]),

    # Middle East / North Africa
    "LB": (["middle_eastern"], ["western", "french"]),
    "SY": (["middle_eastern"], ["western"]),
    "JO": (["middle_eastern"], ["western"]),
    "EG": (["middle_eastern"], ["mediterranean", "western"]),
    "IQ": (["middle_eastern"], ["western"]),
    "IR": (["middle_eastern"], ["western", "indian"]),
    "TR": (["middle_eastern"], ["western", "greek"]),
    "MA": (["middle_eastern"], ["french", "western"]),
    "TN": (["middle_eastern"], ["french", "italian"]),
    "DZ": (["middle_eastern"], ["french", "western"]),
    "SA": (["middle_eastern"], ["western", "indian"]),
    "AE": (["middle_eastern"], ["indian", "western"]),
    "IL": (["middle_eastern"], ["western"]),

    # Africa
    "NG": (["african"], ["western", "indian"]),
    "GH": (["african"], ["western"]),
    "SN": (["african"], ["french", "western"]),
    "KE": (["african"], ["indian", "western"]),
    "ET": (["african"], ["middle_eastern", "western"]),
    "TZ": (["african"], ["indian", "western"]),
    "UG": (["african"], ["indian", "western"]),
    "ZA": (["african"], ["indian", "western"]),
    "CI": (["african"], ["french", "western"]),
    "CM": (["african"], ["french", "western"]),
    "ZW": (["african"], ["western", "indian"]),

    # Western (English-speaking)
    "US": (["western"], ["mexican", "italian", "chinese", "indian"]),
    "CA": (["western"], ["chinese", "indian", "italian", "mexican"]),
    "GB": (["western"], ["indian", "chinese", "italian"]),
    "AU": (["western"], ["chinese", "indian", "thai", "italian"]),
    "NZ": (["western"], ["chinese", "indian", "western"]),
    "IE": (["western"], ["indian", "chinese", "italian"]),

    # Western Europe
    "FR": (["western"], ["italian", "middle_eastern", "african"]),
    "DE": (["western"], ["italian", "turkish", "middle_eastern"]),
    "IT": (["western"], ["middle_eastern", "western"]),
    "ES": (["western"], ["latin_american", "italian"]),
    "PT": (["western"], ["latin_american", "western"]),
    "NL": (["western"], ["indonesian", "italian", "chinese"]),
    "BE": (["western"], ["italian", "french"]),
    "CH": (["western"], ["italian", "french", "german"]),
    "AT": (["western"], ["italian", "western"]),
    "GR": (["western"], ["middle_eastern", "italian"]),

    # Eastern Europe
    "PL": (["western"], ["italian", "western"]),
    "RU": (["western"], ["middle_eastern", "western"]),
    "UA": (["western"], ["western"]),
    "RO": (["western"], ["western"]),
    "HU": (["western"], ["western"]),

    # Nordic
    "SE": (["western"], ["italian", "middle_eastern", "thai"]),
    "NO": (["western"], ["italian", "thai"]),
    "DK": (["western"], ["italian", "thai", "middle_eastern"]),
    "FI": (["western"], ["italian", "western"]),
    "IS": (["western"], ["western"]),
}


# Continent fallback for unknown countries
CONTINENT_DEFAULT_CUISINES = {
    "Asia":          (["indian", "chinese"], ["japanese", "korean", "southeast_asian", "middle_eastern"]),
    "Africa":        (["african"], ["middle_eastern", "indian"]),
    "Europe":        (["western"], ["middle_eastern", "italian"]),
    "North America": (["western"], ["latin_american", "italian", "chinese"]),
    "South America": (["latin_american"], ["western"]),
    "Oceania":       (["western"], ["chinese", "southeast_asian", "indian"]),
    "Americas":      (["western", "latin_american"], ["italian", "chinese", "indian"]),
}


def get_default_cuisines(country_iso2: str, continent: str = "") -> tuple:
    """
    Get default (primary, secondary) cuisine groups for a country.
    Returns (['western'], ['mexican', 'italian']) as fallback for unknown countries.
    """
    if not country_iso2:
        # No country � use continent if provided, else neutral western
        if continent:
            return CONTINENT_DEFAULT_CUISINES.get(
                continent.strip(),
                (["western"], ["mexican", "italian"])
            )
        return (["western"], ["mexican", "italian"])

    # Try specific country first
    country_key = country_iso2.upper().strip()
    if country_key in COUNTRY_DEFAULT_CUISINES:
        return COUNTRY_DEFAULT_CUISINES[country_key]

    # Fall back to continent if provided
    if continent:
        return CONTINENT_DEFAULT_CUISINES.get(
            continent.strip(),
            (["western"], ["mexican", "italian"])
        )

    # Final fallback
    return (["western"], ["mexican", "italian"])


def get_user_cuisine_preference(
    country_iso2: str,
    cultural_background: Optional[list] = None,
    user_override: Optional[list] = None,
    continent: str = "",
) -> tuple:
    """
    Determine final cuisine preferences for a user.

    Args:
        country_iso2: User's country of residence
        cultural_background: Optional list of cultural cuisine groups (for diaspora users)
        user_override: Optional explicit user preference (overrides everything)

    Returns:
        (primary_groups, secondary_groups) tuple
    """
    # Explicit override wins
    if user_override:
        return (user_override, [])

    # Get country defaults (with continent fallback for unknown countries)
    country_primary, country_secondary = get_default_cuisines(country_iso2, continent)

    # If user has cultural background, merge with country
    if cultural_background:
        # Cultural background becomes PRIMARY (this is what feels like "home food")
        # Country of residence becomes SECONDARY (familiar, available locally)
        primary = list(set(cultural_background))
        secondary = list(set(country_primary + country_secondary))
        # Remove any items in primary from secondary
        secondary = [s for s in secondary if s not in primary]
        return (primary, secondary)

    return (country_primary, country_secondary)


# ──────────────────────────────────────────────────────────────
# Cultural fit scoring
# ──────────────────────────────────────────────────────────────

def score_cultural_fit(
    recipe_cuisine_type: str,
    primary_groups: list,
    secondary_groups: list,
) -> float:
    """
    Score 0-100 for how well a recipe fits the user's cultural preferences.

    Tier 1 (Primary cuisine):    100 points
    Tier 2 (Secondary cuisine):  70 points
    Tier 3 (Western/familiar):   50 points (if user is non-Western)
    Tier 4 (Other/exotic):       25 points (still some variety value)
    """
    recipe_group = get_cuisine_group(recipe_cuisine_type)

    # ALL override - user wants no cultural bias, flat score for everything
    if "ALL" in primary_groups:
        return 70.0

    if recipe_group in primary_groups:
        return 100.0
    if recipe_group in secondary_groups:
        return 70.0

    # Western recipes get a familiarity bonus for non-Western users
    if recipe_group == "western" and "western" not in primary_groups:
        return 50.0

    # Otherwise it's exploration territory
    return 25.0
