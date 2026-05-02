import os, requests, re
from dotenv import load_dotenv
load_dotenv()
h = {"apikey": os.getenv("SUPABASE_SERVICE_KEY"),
     "Authorization": "Bearer " + os.getenv("SUPABASE_SERVICE_KEY")}
url = os.getenv("SUPABASE_URL")

# Get all nutrition-bearing food_ids
print("Loading foods with nutrition...")
nutri_ids = set()
offset = 0
while True:
    r = requests.get(url + f"/rest/v1/food_nutrition?select=food_id&limit=1000&offset={offset}", headers=h)
    batch = r.json()
    if not batch: break
    for row in batch: nutri_ids.add(row["food_id"])
    if len(batch) < 1000: break
    offset += 1000
print(f"  {len(nutri_ids)} foods with nutrition\n")

# Better matcher: score candidates by quality
# Priority: (1) starts with ingredient word, (2) has "raw", (3) is short (less processed)
def find_best(search_term, must_include=None, must_exclude=None):
    r = requests.get(url + f"/rest/v1/foods?name_en=ilike.*{search_term}*&select=id,name_en&limit=100", headers=h)
    data = r.json() if isinstance(r.json(), list) else []
    best = None
    best_score = -9999
    for f in data:
        if f["id"] not in nutri_ids: continue
        name = f["name_en"].lower()
        if must_include and not all(w in name for w in must_include): continue
        if must_exclude and any(w in name for w in must_exclude): continue
        score = 0
        if name.startswith(search_term.lower()): score += 100
        if "raw" in name: score += 50
        if "cooked" in name: score += 20
        score -= len(name) // 10  # prefer shorter names
        if "butter" in name and "butter" not in search_term.lower(): score -= 200
        if score > best_score:
            best_score = score
            best = f
    return best

# Manual high-quality mappings with filters
TARGETS = [
    ("chicken",      "chicken",      ["chicken"], ["sausage","frankfurter"]),
    ("pork",         "pork",         ["pork"], ["sausage","sweet and sour"]),
    ("beef",         "beef",         ["beef"], ["sausage","frankfurter","hot dog"]),
    ("lamb",         "lamb",         ["lamb"], []),
    ("mutton",       "mutton",       ["mutton"], []),
    ("fish",         "fish",         ["fish"], []),
    ("prawn",        "prawn",        ["prawn"], []),
    ("egg",          "egg",          ["egg"], ["nog"]),
    ("tofu",         "tofu",         ["tofu"], []),
    ("rice",         "rice, white",  ["rice"], ["liquorice","flour","noodle","pudding"]),
    ("wheat flour",  "wheat flour",  ["wheat","flour"], []),
    ("rice flour",   "rice flour",   ["rice","flour"], []),
    ("rice noodles", "rice noodle",  ["rice","noodle"], []),
    ("black bean",   "black bean",   ["black","bean"], []),
    ("chickpea",     "chickpea",     ["chickpea"], []),
    ("lentil",       "lentil",       ["lentil"], []),
    ("onion",        "onion",        ["onion"], ["ring","soup"]),
    ("garlic",       "garlic",       ["garlic"], []),
    ("ginger",       "ginger",       ["ginger"], ["bread","ale","tea"]),
    ("tomato",       "tomato",       ["tomato"], ["sauce","paste","juice"]),
    ("potato",       "potato",       ["potato"], ["flour","chip","crisp"]),
    ("carrot",       "carrot",       ["carrot"], ["juice","cake"]),
    ("cabbage",      "cabbage",      ["cabbage"], []),
    ("spinach",      "spinach",      ["spinach"], []),
    ("pepper",       "pepper",       ["pepper"], ["sauce","powder","black","white"]),
    ("lettuce",      "lettuce",      ["lettuce"], []),
    ("cucumber",     "cucumber",     ["cucumber"], ["pickle"]),
    ("eggplant",     "eggplant",     ["eggplant"], []),
    ("mushroom",     "mushroom",     ["mushroom"], ["soup","sauce"]),
    ("coconut",      "coconut milk", ["coconut"], ["oil","flour"]),
    ("peanut",       "peanut",       ["peanut"], ["butter","oil"]),
    ("sesame",       "sesame seed",  ["sesame"], ["oil","butter"]),
    ("sugar",        "sugar",        ["sugar"], []),
    ("oil",          "vegetable oil",["oil"], ["coconut oil","olive oil"]),
    ("butter",       "butter",       ["butter"], ["peanut","almond"]),
    ("cheese",       "cheese",       ["cheese"], ["cake","sauce"]),
    ("milk",         "milk",         ["milk"], ["coconut","soy"]),
    ("yogurt",       "yogurt",       ["yogurt"], []),
    ("lemon",        "lemon",        ["lemon"], ["cake","pie"]),
    ("banana",       "banana",       ["banana"], ["bread","chip"]),
    ("mango",        "mango",        ["mango"], ["juice","chutney"]),
    ("pineapple",    "pineapple",    ["pineapple"], ["juice"]),
    ("pumpkin",      "pumpkin",      ["pumpkin"], ["seed","pie","bread"]),
    ("broccoli",     "broccoli",     ["broccoli"], []),
    ("sweet corn",   "corn",         ["corn"], ["flake","chip","syrup","oil","starch","flour","bread"]),
    ("bean sprouts", "sprout",       ["sprout"], []),
    ("zucchini",     "zucchini",     ["zucchini"], []),
    ("cream",        "cream",        ["cream"], ["butter","cheese","ice","peanut"]),
    ("chocolate",    "chocolate",    ["chocolate"], ["cake","pudding","syrup","bar"]),
    ("honey",        "honey",        ["honey"], ["crisp","dew","apple","comb"]),
    ("cinnamon",     "cinnamon",     ["cinnamon"], ["bread","roll"]),
    ("coffee",       "coffee",       ["coffee"], ["cake"]),
    ("almond",       "almond",       ["almond"], ["butter","oil","milk","flour"]),
    ("salt",         "salt",         ["salt"], []),
    ("pea",          "green pea",    ["pea"], ["peanut","peach","pear","pecan"]),
    ("sweet potato", "sweet potato", ["sweet","potato"], []),
    ("turnip",       "turnip",       ["turnip"], []),
    ("orange",       "orange",       ["orange"], ["juice","cake"]),
    ("pear",         "pear",         ["pear"], ["juice","peanut"]),
]

result = {}
for ing, search, include, exclude in TARGETS:
    best = find_best(search, include, exclude)
    if best:
        result[ing] = (best["id"], best["name_en"])
        print(f"  [{ing:<15}] -> id={best['id']:>5}: {best['name_en'][:55]}")
    else:
        print(f"  [{ing:<15}] -> NOT FOUND")

print(f"\n{len(result)}/{len(TARGETS)} mapped")

with open("scripts/ingredient_map.py", "w", encoding="utf-8") as fp:
    fp.write("INGREDIENT_FOOD_IDS = {\n")
    for ing, (fid, nm) in result.items():
        fp.write(f'    "{ing}": {fid},  # {nm[:50]}\n')
    fp.write("}\n")
print("Saved to scripts/ingredient_map.py")
