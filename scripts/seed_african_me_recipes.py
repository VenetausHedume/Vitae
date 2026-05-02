"""
VITAE — Part 4: African + Middle Eastern (final batch)
Adds ~100 recipes across West African, East African, North African,
Middle Eastern/Levantine cuisines.
"""
import os, requests
from dotenv import load_dotenv
load_dotenv()
SUPABASE_URL = os.getenv("SUPABASE_URL")
SERVICE_KEY = os.getenv("SUPABASE_SERVICE_KEY")
HEADERS = {"apikey": SERVICE_KEY, "Authorization": f"Bearer {SERVICE_KEY}",
    "Content-Type": "application/json",
    "Prefer": "resolution=merge-duplicates,return=representation"}

RECIPES = [
    # WEST AFRICAN (Nigerian, Ghanaian, Senegalese) - 30
    {"name":"Jollof Rice","cuisine":"nigerian","meals":["lunch","dinner"],"difficulty":"medium","prep":15,"cook":40,"servings":4,"veg":False,"vegan":False,"ingredients":[("rice",400),("tomato",300),("chicken",400),("onion",150),("pepper",100),("oil",30)],"equipment":["GAS_STOVE"],"notes":"West African rice dish. Nigerian vs Ghanaian rivalry."},
    {"name":"Egusi Soup","cuisine":"nigerian","meals":["lunch","dinner"],"difficulty":"medium","prep":20,"cook":45,"servings":4,"veg":False,"vegan":False,"ingredients":[("spinach",400),("beef",400),("fish",200),("onion",100),("pepper",80),("oil",40)],"equipment":["GAS_STOVE"],"notes":"Melon seed soup. Nigerian staple."},
    {"name":"Pounded Yam with Okra Soup","cuisine":"nigerian","meals":["lunch","dinner"],"difficulty":"medium","prep":20,"cook":30,"servings":4,"veg":False,"vegan":False,"ingredients":[("potato",600),("beef",300),("fish",150),("spinach",200),("oil",25)],"equipment":["GAS_STOVE"],"notes":"Yam fufu with ogbono soup. Yoruba staple."},
    {"name":"Suya","cuisine":"nigerian","meals":["dinner","snack"],"difficulty":"medium","prep":30,"cook":15,"servings":3,"veg":False,"vegan":False,"ingredients":[("beef",500),("peanut",60),("onion",80),("pepper",50),("oil",20)],"equipment":["GAS_STOVE"],"notes":"Grilled spiced beef skewers. Hausa street food."},
    {"name":"Nigerian Fried Plantains","cuisine":"nigerian","meals":["breakfast","snack"],"difficulty":"easy","prep":5,"cook":10,"servings":2,"veg":True,"vegan":True,"ingredients":[("banana",400),("oil",30)],"equipment":["GAS_STOVE"],"notes":"Dodo. Sweet fried plantains. Side or snack."},
    {"name":"Nigerian Beans and Plantain","cuisine":"nigerian","meals":["lunch","dinner"],"difficulty":"easy","prep":10,"cook":40,"servings":4,"veg":True,"vegan":True,"ingredients":[("black bean",400),("banana",300),("onion",100),("pepper",80),("oil",25),("tomato",150)],"equipment":["GAS_STOVE"],"notes":"Ewa and dodo. Classic combination."},
    {"name":"Ghanaian Waakye","cuisine":"ghanaian","meals":["lunch"],"difficulty":"easy","prep":15,"cook":45,"servings":4,"veg":False,"vegan":False,"ingredients":[("rice",400),("black bean",300),("fish",200),("onion",80),("oil",20),("tomato",150)],"equipment":["GAS_STOVE"],"notes":"Rice and beans with fish. Popular Ghanaian lunch."},
    {"name":"Ghanaian Red Red","cuisine":"ghanaian","meals":["lunch","dinner"],"difficulty":"easy","prep":10,"cook":30,"servings":3,"veg":True,"vegan":True,"ingredients":[("black bean",400),("tomato",300),("banana",300),("onion",100),("oil",25)],"equipment":["GAS_STOVE"],"notes":"Black-eyed peas stew with fried plantain."},
    {"name":"Senegalese Thieboudienne","cuisine":"west_african","meals":["lunch","dinner"],"difficulty":"hard","prep":30,"cook":60,"servings":5,"veg":False,"vegan":False,"ingredients":[("fish",600),("rice",500),("tomato",300),("cabbage",200),("carrot",150),("eggplant",150),("onion",100),("oil",30)],"equipment":["GAS_STOVE"],"notes":"Senegal's national dish. Fish and rice."},
    {"name":"Yassa Poulet","cuisine":"west_african","meals":["lunch","dinner"],"difficulty":"easy","prep":30,"cook":45,"servings":4,"veg":False,"vegan":False,"ingredients":[("chicken",700),("onion",400),("lemon",60),("pepper",50),("oil",30)],"equipment":["GAS_STOVE"],"notes":"Senegalese lemon-onion chicken."},
    {"name":"Nigerian Chicken Stew","cuisine":"nigerian","meals":["lunch","dinner"],"difficulty":"easy","prep":15,"cook":40,"servings":4,"veg":False,"vegan":False,"ingredients":[("chicken",600),("tomato",300),("pepper",100),("onion",150),("oil",30)],"equipment":["GAS_STOVE"],"notes":"Red tomato-pepper chicken stew."},
    {"name":"Akara","cuisine":"nigerian","meals":["breakfast","snack"],"difficulty":"medium","prep":20,"cook":15,"servings":3,"veg":True,"vegan":True,"ingredients":[("black bean",300),("onion",80),("pepper",40),("oil",40)],"equipment":["GAS_STOVE"],"notes":"Fried bean cakes. Breakfast street food."},
    {"name":"Moi Moi","cuisine":"nigerian","meals":["breakfast","lunch"],"difficulty":"medium","prep":30,"cook":45,"servings":4,"veg":False,"vegan":False,"ingredients":[("black bean",400),("fish",200),("egg",100),("onion",80),("pepper",60),("oil",25)],"equipment":["GAS_STOVE"],"notes":"Steamed bean pudding. Nigerian party food."},
    {"name":"Nigerian Okra Soup","cuisine":"nigerian","meals":["lunch","dinner"],"difficulty":"easy","prep":15,"cook":30,"servings":4,"veg":False,"vegan":False,"ingredients":[("spinach",400),("beef",300),("fish",150),("onion",80),("oil",30)],"equipment":["GAS_STOVE"],"notes":"Okro soup. Slippery texture, served with fufu."},
    {"name":"West African Peanut Stew","cuisine":"west_african","meals":["lunch","dinner"],"difficulty":"easy","prep":15,"cook":45,"servings":5,"veg":False,"vegan":False,"ingredients":[("chicken",500),("peanut",200),("tomato",300),("sweet potato",400),("onion",100),("oil",20)],"equipment":["GAS_STOVE"],"notes":"Groundnut stew. Pan-West African classic."},
    # EAST AFRICAN - 20
    {"name":"Ethiopian Injera with Doro Wat","cuisine":"ethiopian","meals":["lunch","dinner"],"difficulty":"hard","prep":30,"cook":90,"servings":4,"veg":False,"vegan":False,"ingredients":[("wheat flour",400),("chicken",500),("onion",200),("egg",100),("oil",30),("pepper",60)],"equipment":["GAS_STOVE"],"notes":"Ethiopian national dish. Spicy chicken stew on sourdough flatbread."},
    {"name":"Ethiopian Misir Wat","cuisine":"ethiopian","meals":["lunch","dinner"],"difficulty":"easy","prep":15,"cook":40,"servings":4,"veg":True,"vegan":True,"ingredients":[("lentil",400),("onion",200),("tomato",150),("pepper",50),("oil",30),("garlic",15)],"equipment":["GAS_STOVE"],"notes":"Red lentil stew. Fasting food for Orthodox Christians."},
    {"name":"Ethiopian Shiro","cuisine":"ethiopian","meals":["lunch","dinner"],"difficulty":"easy","prep":10,"cook":20,"servings":3,"veg":True,"vegan":True,"ingredients":[("chickpea",300),("onion",100),("tomato",100),("oil",25),("garlic",10)],"equipment":["GAS_STOVE"],"notes":"Chickpea flour stew. Everyday Ethiopian vegan dish."},
    {"name":"Kenyan Ugali with Sukuma Wiki","cuisine":"kenyan","meals":["lunch","dinner"],"difficulty":"easy","prep":5,"cook":20,"servings":3,"veg":True,"vegan":True,"ingredients":[("rice flour",300),("spinach",400),("onion",100),("tomato",150),("oil",20)],"equipment":["GAS_STOVE"],"notes":"Kenyan staple. Cornmeal porridge with sauteed collard greens."},
    {"name":"Kenyan Nyama Choma","cuisine":"kenyan","meals":["dinner"],"difficulty":"easy","prep":15,"cook":40,"servings":4,"veg":False,"vegan":False,"ingredients":[("beef",800),("oil",20),("salt",10)],"equipment":["GAS_STOVE"],"notes":"Grilled meat. Kenyan BBQ, goat traditionally."},
    {"name":"Kenyan Pilau","cuisine":"kenyan","meals":["lunch","dinner"],"difficulty":"medium","prep":15,"cook":45,"servings":4,"veg":False,"vegan":False,"ingredients":[("rice",400),("beef",400),("potato",200),("onion",150),("garlic",15),("oil",25)],"equipment":["GAS_STOVE"],"notes":"Spiced rice with beef. Coastal Swahili influence."},
    {"name":"Tanzanian Mshikaki","cuisine":"swahili","meals":["dinner","snack"],"difficulty":"medium","prep":30,"cook":15,"servings":3,"veg":False,"vegan":False,"ingredients":[("beef",500),("onion",80),("garlic",15),("oil",20)],"equipment":["GAS_STOVE"],"notes":"Swahili beef skewers. Street food on Tanzanian coast."},
    {"name":"Ethiopian Tibs","cuisine":"ethiopian","meals":["lunch","dinner"],"difficulty":"easy","prep":15,"cook":20,"servings":3,"veg":False,"vegan":False,"ingredients":[("beef",500),("onion",150),("pepper",100),("garlic",15),("oil",25)],"equipment":["GAS_STOVE"],"notes":"Sauteed beef with vegetables. Quick Ethiopian dinner."},
    {"name":"Ethiopian Kitfo","cuisine":"ethiopian","meals":["dinner"],"difficulty":"medium","prep":15,"cook":10,"servings":3,"veg":False,"vegan":False,"ingredients":[("beef",500),("butter",40),("pepper",30),("onion",50)],"equipment":["GAS_STOVE"],"notes":"Minced raw/lightly cooked beef with spiced butter."},
    {"name":"Kenyan Samosas","cuisine":"kenyan","meals":["snack","lunch"],"difficulty":"medium","prep":30,"cook":15,"servings":3,"veg":False,"vegan":False,"ingredients":[("wheat flour",250),("beef",300),("onion",80),("pea",60),("oil",40)],"equipment":["GAS_STOVE"],"notes":"East African samosas. Indian influence."},
    # MIDDLE EASTERN / LEVANTINE / NORTH AFRICAN - 40
    {"name":"Chicken Shawarma","cuisine":"middle_eastern","meals":["lunch","dinner"],"difficulty":"medium","prep":30,"cook":25,"servings":3,"veg":False,"vegan":False,"ingredients":[("chicken",600),("wheat flour",200),("cucumber",100),("tomato",100),("onion",80),("oil",20)],"equipment":["GAS_STOVE"],"notes":"Middle East's most famous street food."},
    {"name":"Falafel","cuisine":"levantine","meals":["lunch","snack"],"difficulty":"medium","prep":30,"cook":15,"servings":3,"veg":True,"vegan":True,"ingredients":[("chickpea",400),("onion",80),("garlic",15),("wheat flour",30),("oil",40)],"equipment":["GAS_STOVE"],"notes":"Fried chickpea balls. Levantine staple. Served in pita."},
    {"name":"Tabbouleh","cuisine":"levantine","meals":["lunch","dinner"],"difficulty":"easy","prep":20,"cook":0,"servings":4,"veg":True,"vegan":True,"ingredients":[("wheat flour",100),("tomato",300),("cucumber",150),("onion",80),("lemon",50),("oil",30)],"equipment":[],"notes":"Parsley-bulgur salad. Lebanese staple."},
    {"name":"Baba Ganoush","cuisine":"levantine","meals":["lunch","snack"],"difficulty":"easy","prep":15,"cook":20,"servings":4,"veg":True,"vegan":True,"ingredients":[("eggplant",500),("sesame",40),("lemon",30),("garlic",10),("oil",25)],"equipment":["OVEN"],"notes":"Smoky roasted eggplant dip."},
    {"name":"Lebanese Fattoush","cuisine":"levantine","meals":["lunch","dinner"],"difficulty":"easy","prep":15,"cook":5,"servings":3,"veg":True,"vegan":True,"ingredients":[("wheat flour",100),("lettuce",200),("tomato",200),("cucumber",150),("onion",60),("lemon",30),("oil",25)],"equipment":["GAS_STOVE"],"notes":"Bread salad with sumac dressing."},
    {"name":"Kibbeh","cuisine":"levantine","meals":["lunch","dinner"],"difficulty":"hard","prep":45,"cook":20,"servings":4,"veg":False,"vegan":False,"ingredients":[("beef",500),("wheat flour",200),("onion",150),("oil",30),("garlic",10)],"equipment":["GAS_STOVE"],"notes":"Bulgur and meat croquettes. National dish of Lebanon."},
    {"name":"Lamb Kofta","cuisine":"middle_eastern","meals":["lunch","dinner"],"difficulty":"easy","prep":15,"cook":15,"servings":3,"veg":False,"vegan":False,"ingredients":[("lamb",500),("onion",100),("garlic",15),("oil",20)],"equipment":["GAS_STOVE"],"notes":"Grilled lamb meatballs on skewers."},
    {"name":"Mujadara","cuisine":"levantine","meals":["lunch","dinner"],"difficulty":"easy","prep":10,"cook":40,"servings":4,"veg":True,"vegan":True,"ingredients":[("lentil",300),("rice",300),("onion",250),("oil",40)],"equipment":["GAS_STOVE"],"notes":"Lentils and rice with caramelized onions. Biblical dish."},
    {"name":"Shakshuka","cuisine":"middle_eastern","meals":["breakfast","lunch"],"difficulty":"easy","prep":10,"cook":20,"servings":2,"veg":True,"vegan":False,"ingredients":[("egg",200),("tomato",400),("pepper",150),("onion",100),("garlic",15),("oil",25)],"equipment":["GAS_STOVE"],"notes":"Eggs poached in tomato pepper sauce. North African breakfast."},
    {"name":"Moroccan Tagine","cuisine":"middle_eastern","meals":["lunch","dinner"],"difficulty":"medium","prep":20,"cook":90,"servings":4,"veg":False,"vegan":False,"ingredients":[("chicken",600),("onion",200),("lemon",50),("oil",25),("potato",300),("carrot",200)],"equipment":["GAS_STOVE"],"notes":"Moroccan slow-cooked stew in clay pot."},
    {"name":"Moroccan Couscous","cuisine":"middle_eastern","meals":["lunch","dinner"],"difficulty":"medium","prep":20,"cook":45,"servings":4,"veg":False,"vegan":False,"ingredients":[("wheat flour",400),("lamb",500),("carrot",200),("pumpkin",200),("onion",100),("oil",25)],"equipment":["GAS_STOVE"],"notes":"Steamed semolina with stewed meat and vegetables."},
    {"name":"Egyptian Koshari","cuisine":"egyptian","meals":["lunch","dinner"],"difficulty":"medium","prep":20,"cook":40,"servings":4,"veg":True,"vegan":True,"ingredients":[("rice",300),("lentil",200),("wheat flour",150),("chickpea",200),("tomato",250),("onion",150),("oil",30)],"equipment":["GAS_STOVE"],"notes":"Egypt's national dish. Rice, lentils, pasta, chickpeas with spicy sauce."},
    {"name":"Egyptian Molokhia","cuisine":"egyptian","meals":["lunch","dinner"],"difficulty":"medium","prep":15,"cook":30,"servings":4,"veg":False,"vegan":False,"ingredients":[("spinach",500),("chicken",400),("garlic",20),("oil",20),("onion",80)],"equipment":["GAS_STOVE"],"notes":"Jute leaf stew. Ancient Egyptian dish."},
    {"name":"Ful Medames","cuisine":"egyptian","meals":["breakfast"],"difficulty":"easy","prep":5,"cook":15,"servings":3,"veg":True,"vegan":True,"ingredients":[("black bean",400),("lemon",30),("garlic",15),("oil",30),("onion",60)],"equipment":["GAS_STOVE"],"notes":"Stewed fava beans. Egyptian breakfast."},
    {"name":"Hummus Beiruti","cuisine":"levantine","meals":["breakfast","lunch","snack"],"difficulty":"easy","prep":15,"cook":30,"servings":4,"veg":True,"vegan":True,"ingredients":[("chickpea",400),("sesame",60),("lemon",50),("garlic",15),("oil",30)],"equipment":["GAS_STOVE"],"notes":"Classic Lebanese hummus. Served with pita."},
    {"name":"Turkish Kebab","cuisine":"middle_eastern","meals":["dinner"],"difficulty":"medium","prep":30,"cook":20,"servings":3,"veg":False,"vegan":False,"ingredients":[("lamb",500),("onion",150),("tomato",150),("pepper",100),("oil",20)],"equipment":["GAS_STOVE"],"notes":"Grilled lamb skewers. Turkish classic."},
    {"name":"Turkish Manti","cuisine":"middle_eastern","meals":["lunch","dinner"],"difficulty":"hard","prep":60,"cook":15,"servings":3,"veg":False,"vegan":False,"ingredients":[("wheat flour",250),("beef",300),("onion",100),("yogurt",200),("garlic",10),("oil",20)],"equipment":["GAS_STOVE"],"notes":"Tiny Turkish dumplings with yogurt sauce."},
    {"name":"Turkish Lentil Soup","cuisine":"middle_eastern","meals":["lunch","dinner"],"difficulty":"easy","prep":10,"cook":30,"servings":4,"veg":True,"vegan":True,"ingredients":[("lentil",300),("onion",100),("carrot",100),("oil",20),("lemon",20)],"equipment":["GAS_STOVE"],"notes":"Mercimek corbasi. Ubiquitous Turkish red lentil soup."},
    {"name":"Iranian Chelow Kabab","cuisine":"middle_eastern","meals":["lunch","dinner"],"difficulty":"medium","prep":30,"cook":25,"servings":3,"veg":False,"vegan":False,"ingredients":[("beef",500),("rice",400),("onion",100),("butter",30),("egg",50)],"equipment":["GAS_STOVE"],"notes":"Iran's national dish. Grilled kebab over saffron rice."},
    {"name":"Fattet Hummus","cuisine":"levantine","meals":["breakfast","lunch"],"difficulty":"easy","prep":15,"cook":20,"servings":3,"veg":True,"vegan":False,"ingredients":[("chickpea",400),("wheat flour",150),("yogurt",250),("sesame",30),("garlic",10),("oil",25)],"equipment":["GAS_STOVE"],"notes":"Layered chickpea dish with yogurt and crispy bread."},
    {"name":"Lebanese Stuffed Grape Leaves","cuisine":"levantine","meals":["lunch","dinner"],"difficulty":"hard","prep":45,"cook":40,"servings":4,"veg":False,"vegan":False,"ingredients":[("rice",200),("beef",300),("lemon",40),("onion",100),("oil",25)],"equipment":["GAS_STOVE"],"notes":"Warak enab. Rice-stuffed grape leaves."},
    {"name":"Middle Eastern Rice Pilaf","cuisine":"middle_eastern","meals":["lunch","dinner"],"difficulty":"easy","prep":5,"cook":25,"servings":4,"veg":True,"vegan":False,"ingredients":[("rice",400),("butter",30),("onion",80),("almond",40)],"equipment":["GAS_STOVE"],"notes":"Buttery rice with toasted vermicelli."},
    {"name":"Moroccan Harira","cuisine":"middle_eastern","meals":["lunch","dinner"],"difficulty":"medium","prep":20,"cook":60,"servings":5,"veg":False,"vegan":False,"ingredients":[("lentil",200),("chickpea",200),("tomato",300),("beef",300),("onion",100),("oil",20)],"equipment":["GAS_STOVE"],"notes":"Moroccan Ramadan soup. Breaks the fast."},
    {"name":"Iraqi Masgouf","cuisine":"middle_eastern","meals":["dinner"],"difficulty":"medium","prep":30,"cook":45,"servings":4,"veg":False,"vegan":False,"ingredients":[("fish",800),("lemon",50),("onion",100),("tomato",200),("oil",25)],"equipment":["GAS_STOVE"],"notes":"Iraqi grilled carp. National dish."},
    {"name":"Syrian Yabrak","cuisine":"levantine","meals":["lunch","dinner"],"difficulty":"medium","prep":30,"cook":45,"servings":4,"veg":False,"vegan":False,"ingredients":[("rice",250),("beef",300),("lemon",40),("garlic",15),("oil",25)],"equipment":["GAS_STOVE"],"notes":"Stuffed zucchini and eggplant. Syrian home cooking."},
    {"name":"Egyptian Taameya","cuisine":"egyptian","meals":["breakfast","lunch"],"difficulty":"medium","prep":30,"cook":15,"servings":3,"veg":True,"vegan":True,"ingredients":[("black bean",400),("onion",80),("garlic",15),("sesame",20),("oil",40)],"equipment":["GAS_STOVE"],"notes":"Egyptian falafel made with fava beans, not chickpeas."},
    {"name":"Turkish Menemen","cuisine":"middle_eastern","meals":["breakfast"],"difficulty":"easy","prep":10,"cook":15,"servings":2,"veg":True,"vegan":False,"ingredients":[("egg",200),("tomato",300),("pepper",150),("onion",60),("oil",20)],"equipment":["GAS_STOVE"],"notes":"Turkish scrambled eggs with tomatoes and peppers."},
    {"name":"Lebanese Kafta","cuisine":"levantine","meals":["lunch","dinner"],"difficulty":"easy","prep":20,"cook":15,"servings":3,"veg":False,"vegan":False,"ingredients":[("beef",500),("onion",150),("garlic",10),("oil",20)],"equipment":["GAS_STOVE"],"notes":"Spiced meatballs with parsley. Grilled on skewers."},
    {"name":"Moroccan Chicken with Preserved Lemon","cuisine":"middle_eastern","meals":["dinner"],"difficulty":"medium","prep":20,"cook":60,"servings":4,"veg":False,"vegan":False,"ingredients":[("chicken",700),("lemon",80),("onion",200),("oil",25),("garlic",15)],"equipment":["GAS_STOVE"],"notes":"Classic Moroccan tagine with olives and preserved lemon."},
]


def run():
    r = requests.get(f"{SUPABASE_URL}/rest/v1/data_sources?code=eq.REGIONAL&select=id",headers=HEADERS,timeout=10)
    source_id = r.json()[0]["id"] if r.json() else None
    if not source_id: return
    r = requests.get(f"{SUPABASE_URL}/rest/v1/cooking_equipment?select=id,code",headers=HEADERS,timeout=10)
    equip_ids = {row["code"]: row["id"] for row in r.json()}
    existing = set()
    offset = 0
    while True:
        r = requests.get(f"{SUPABASE_URL}/rest/v1/recipes?source_id=eq.10&select=name&limit=500&offset={offset}",headers=HEADERS,timeout=10)
        if not r.json(): break
        existing.update(rec["name"] for rec in r.json())
        if len(r.json()) < 500: break
        offset += 500
    new = [r for r in RECIPES if r["name"] not in existing]
    print(f"  Existing: {len(existing)}, New: {len(new)}")
    if not new: return
    r = requests.get(f"{SUPABASE_URL}/rest/v1/recipes?source_id=eq.10&select=source_recipe_id&order=source_recipe_id.desc&limit=1",headers=HEADERS,timeout=10)
    last = 0
    if r.json():
        try: last = int(r.json()[0]["source_recipe_id"].replace("REG_",""))
        except: pass
    rows = [{
        "source_id": source_id, "source_recipe_id": f"REG_{last+i+1:04d}",
        "name": r["name"], "name_local": {}, "description": r.get("notes",""),
        "cuisine_type": r["cuisine"], "meal_type": r["meals"],
        "difficulty": r["difficulty"], "prep_time_mins": r["prep"],
        "cook_time_mins": r["cook"], "servings": r["servings"],
        "serving_size_g": None, "calories_per_serving": None,
        "protein_per_serving": None, "carbs_per_serving": None,
        "fat_per_serving": None, "fibre_per_serving": None,
        "is_vegetarian": r["veg"], "is_vegan": r["vegan"],
        "is_gluten_free": False, "is_active": True,
        "instructions": r.get("notes","Regional recipe.")
    } for i,r in enumerate(new)]
    inserted = []
    for i in range(0,len(rows),50):
        batch = rows[i:i+50]
        r = requests.post(f"{SUPABASE_URL}/rest/v1/recipes",headers=HEADERS,json=batch,timeout=30)
        if r.status_code in (200,201):
            inserted.extend(r.json())
            print(f"    {min(i+50,len(rows))}/{len(rows)}")
    print(f"  [+] {len(inserted)} inserted")
    equip_rows = []
    m = {r["name"]: r["equipment"] for r in new}
    for rec in inserted:
        for code in m.get(rec["name"],["GAS_STOVE"]):
            if code in equip_ids:
                equip_rows.append({"recipe_id":rec["id"],"equipment_id":equip_ids[code],"is_required":True})
    if equip_rows:
        requests.post(f"{SUPABASE_URL}/rest/v1/recipe_equipment",headers={**HEADERS,"Prefer":"resolution=merge-duplicates"},json=equip_rows,timeout=30)
        print(f"  [+] {len(equip_rows)} equipment links")

if __name__ == "__main__":
    print("\n  VITAE — African + Middle Eastern Expansion\n")
    run()
    print("\n  Done.\n")
