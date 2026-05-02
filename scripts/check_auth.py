import os, requests
from dotenv import load_dotenv
load_dotenv()
url = os.getenv("SUPABASE_URL")
key = os.getenv("SUPABASE_SERVICE_KEY")

# Check if there's also an anon key in .env
with open(".env", "r") as f:
    env_content = f.read()
    has_anon = "SUPABASE_ANON_KEY" in env_content or "ANON_KEY" in env_content
    print(f"Has anon key in .env: {has_anon}")

# Test auth endpoint
r = requests.post(url + "/auth/v1/signup", 
    headers={"apikey": key, "Content-Type": "application/json"},
    json={"email": "test@vitae-check.com", "password": "testpass123456"})
print(f"Auth signup test: {r.status_code}")
print(f"Response: {r.json() if r.status_code < 500 else r.text[:200]}")

# Check if we need the anon key
print(f"\nSupabase URL: {url}")
print(f"Key starts with: {key[:20]}...")
