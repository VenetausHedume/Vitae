import os
from dotenv import load_dotenv
load_dotenv()

# Get the anon key
anon_key = os.getenv("SUPABASE_ANON_KEY") or os.getenv("ANON_KEY")
print(f"Anon key found: {bool(anon_key)}")
if anon_key:
    print(f"Anon key starts with: {anon_key[:20]}...")
    print(f"Anon key length: {len(anon_key)}")

# Get URL
url = os.getenv("SUPABASE_URL")
print(f"URL: {url}")
