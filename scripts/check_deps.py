import os, requests
from dotenv import load_dotenv
load_dotenv()
h = {"apikey": os.getenv("SUPABASE_SERVICE_KEY"),
     "Authorization": "Bearer " + os.getenv("SUPABASE_SERVICE_KEY")}
url = os.getenv("SUPABASE_URL")

# Quick check: do we have fastapi and uvicorn installed?
try:
    import fastapi
    print(f"FastAPI: {fastapi.__version__}")
except ImportError:
    print("FastAPI: NOT INSTALLED")

try:
    import uvicorn
    print(f"Uvicorn: installed")
except ImportError:
    print("Uvicorn: NOT INSTALLED")
