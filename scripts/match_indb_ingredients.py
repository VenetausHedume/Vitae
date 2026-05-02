"""
Match unmatched INDB food codes to existing foods in our database.

Strategy:
1. For each unmatched code, get the ingredient name from recipes.xlsx
2. Search our foods table by name similarity (ilike)
3. Pick the best match
4. Report what's matched and what still needs to be added
"""
import requests, os, openpyxl, json
from urllib.parse import quote
from dotenv import load_dotenv

load_dotenv()
URL = os.getenv("SUPABASE_URL")
KEY = os.getenv("SUPABASE_SERVICE_KEY")
HEADERS = {"apikey": KEY, "Authorization": f"Bearer {KEY}"}


def search_food(term):
    """Search foods table by name, return top 3 matches."""
    # Clean the search term — take first meaningful word(s)
    clean = term.strip()
    # Remove parenthetical info
    if "(" in clean:
        clean = clean[:clean.index("(")].strip()
    # Remove commas and take first part for broader search
    parts = [p.strip() for p in clean.split(",")]
    
    results = []
    
    # Try full first part
    search = parts[0][:30]
    encoded = quote(f"*{search}*")
    r = requests.get(
        f"{URL}/rest/v1/foods?name_en=ilike.{encoded}&select=id,name_en,source_food_id&limit=5",
        headers=HEADERS
    )
    if r.status_code == 200:
        results.extend(r.json())
    
    # If no results, try first word only
    if not results and len(search.split()) > 1:
        first_word = search.split()[0]
        if len(first_word) >= 3:
            encoded = quote(f"*{first_word}*")
            r = requests.get(
                f"{URL}/rest/v1/foods?name_en=ilike.{encoded}&select=id,name_en,source_food_id&limit=5",
                headers=HEADERS
            )
            if r.status_code == 200:
                results.extend(r.json())
    
    # Deduplicate
    seen_ids = set()
    unique = []
    for f in results:
        if f["id"] not in seen_ids:
            seen_ids.add(f["id"])
            unique.append(f)
    
    return unique[:3]


def main():
    # Load INDB ingredient names
    wb = openpyxl.load_workbook("data-sources/indb/recipes.xlsx", read_only=True)
    ws = wb.active
    rows = list(ws.iter_rows(values_only=True))[1:]
    
    code_names = {}
    for r in rows:
        code = str(r[9] or "").strip()
        name = str(r[8] or "").strip()
        if code and code not in code_names:
            code_names[code] = name
    
    # Get IFCT codes already in our DB
    r = requests.get(
        f"{URL}/rest/v1/foods?source_id=eq.2&select=id,source_food_id&limit=1000",
        headers=HEADERS
    )
    db_ifct_codes = {f["source_food_id"] for f in r.json()}
    
    # Find unmatched
    unmatched = {code: name for code, name in code_names.items() if code not in db_ifct_codes}
    
    print("=" * 70)
    print(f"  Matching {len(unmatched)} unmatched INDB codes to existing foods")
    print("=" * 70)
    
    auto_matched = {}  # code -> {food_id, food_name, confidence}
    no_match = {}      # code -> ingredient_name
    
    for i, (code, name) in enumerate(sorted(unmatched.items())):
        matches = search_food(name)
        
        if matches:
            best = matches[0]
            auto_matched[code] = {
                "indb_code": code,
                "indb_name": name,
                "matched_food_id": best["id"],
                "matched_name": best["name_en"],
                "matched_source_id": best["source_food_id"],
            }
        else:
            no_match[code] = name
        
        if (i + 1) % 20 == 0:
            print(f"  Processed {i+1}/{len(unmatched)}...")
    
    print(f"\n  Results:")
    print(f"    Auto-matched: {len(auto_matched)}")
    print(f"    No match:     {len(no_match)}")
    
    # Show auto-matches for review
    print(f"\n  AUTO-MATCHED (verify these make sense):\n")
    for code in sorted(auto_matched.keys()):
        m = auto_matched[code]
        print(f"    {code:12s} {m['indb_name'][:30]:32s} -> {m['matched_name'][:40]}")
    
    # Show no-matches
    if no_match:
        print(f"\n  NO MATCH FOUND (need to add these as new foods):\n")
        for code in sorted(no_match.keys()):
            print(f"    {code:12s} {no_match[code][:55]}")
    
    # Save mapping to JSON for the import script to use
    with open("scripts/indb_ingredient_map.json", "w") as f:
        json.dump({
            "auto_matched": auto_matched,
            "no_match": no_match,
        }, f, indent=2)
    
    print(f"\n  Mapping saved to scripts/indb_ingredient_map.json")
    
    # Count coverage
    total_rows = len(rows)
    matched_codes = db_ifct_codes | set(auto_matched.keys())
    covered_rows = sum(1 for r in rows if str(r[9] or "").strip() in matched_codes)
    print(f"\n  Ingredient row coverage: {covered_rows}/{total_rows} ({covered_rows*100//total_rows}%)")


if __name__ == "__main__":
    main()
