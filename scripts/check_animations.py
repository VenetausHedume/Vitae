import os, requests
from dotenv import load_dotenv
load_dotenv()
h = {"apikey": os.getenv("SUPABASE_SERVICE_KEY"),
     "Authorization": "Bearer " + os.getenv("SUPABASE_SERVICE_KEY")}
url = os.getenv("SUPABASE_URL")

# Get all exercise names
r = requests.get(url + "/rest/v1/exercises?is_active=eq.true&select=id,name,lottie_url,lottie_fallback_img&order=id", headers=h)
print(f"Exercises needing animations: {len(r.json())}")
has_lottie = sum(1 for e in r.json() if e.get("lottie_url"))
print(f"Already have Lottie URL: {has_lottie}")
print(f"Need animation: {len(r.json()) - has_lottie}")
print("\nAll exercises:")
for e in r.json():
    print(f"  id={e['id']:>3}: {e['name']}")
