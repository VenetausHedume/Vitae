import os, requests, json
from dotenv import load_dotenv
load_dotenv()
h = {"apikey": os.getenv("SUPABASE_SERVICE_KEY"),
     "Authorization": "Bearer " + os.getenv("SUPABASE_SERVICE_KEY")}
url = os.getenv("SUPABASE_URL")

# My hand-picked candidate food_ids for each ingredient
# (pre-selected from earlier search - clean raw versions)
CANDIDATES = {
    "chicken": [324, 325, 296], "pork": [109, 65], "beef": [69, 71, 70],
    "lamb": [], "mutton": [], "fish": [], "prawn": [],
    "egg": [14, 44], "tofu": [21451, 21452, 2481],
    "rice": [291], "wheat flour": [], "rice flour": [157],
    "rice noodles": [], "black bean": [], "chickpea": [], "lentil": [],
    "onion": [161, 170, 160], "garlic": [164, 600],
    "ginger": [], "tomato": [], "potato": [], "carrot": [],
    "cabbage": [], "spinach": [193, 194], "pepper": [],
    "lettuce": [], "cucumber": [], "eggplant": [], "mushroom": [],
    "coconut": [1162], "peanut": [301], "sesame": [],
    "sugar": [], "oil": [], "butter": [], "cheese": [], "milk": [2],
    "yogurt": [], "lemon": [], "banana": [], "mango": [], "pineapple": [],
    "pumpkin": [], "broccoli": [], "sweet corn": [], "bean sprouts": [],
    "zucchini": [], "cream": [], "chocolate": [], "honey": [],
    "cinnamon": [], "coffee": [], "almond": [], "salt": [], "pea": [],
    "sweet potato": [], "turnip": [], "orange": [], "pear": [],
}

# For each candidate, check if it has nutrition data
print("Validating candidates (only those with nutrition):\n")
valid = {}
for ing, cands in CANDIDATES.items():
    for fid in cands:
        rn = requests.get(url + f"/rest/v1/food_nutrition?food_id=eq.{fid}&select=food_id&limit=1", headers=h)
        if rn.json():
            valid[ing] = fid
            rf = requests.get(url + f"/rest/v1/foods?id=eq.{fid}&select=name_en", headers=h)
            nm = rf.json()[0]["name_en"][:50] if rf.json() else "?"
            print(f"  [{ing:<15}] -> id={fid}: {nm}")
            break
    if ing not in valid:
        print(f"  [{ing:<15}] -> NONE (need to find)")

print(f"\n{len(valid)}/{len(CANDIDATES)} ingredients have nutrition-verified food_ids")
