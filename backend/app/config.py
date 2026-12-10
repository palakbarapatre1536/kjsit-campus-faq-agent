import os
from pathlib import Path
from dotenv import load_dotenv

BASE = Path(__file__).resolve().parent.parent
load_dotenv(BASE / ".env")

DATA_DIR = BASE / "data"
SEED_FILE = DATA_DIR / "seed" / "seed_pages.json"
CRAWLED_FILE = DATA_DIR / "pages.jsonl"

GROQ_API_KEY = os.getenv("GROQ_API_KEY", "").strip()
GROQ_MODEL = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "").strip()
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.0-flash")

TOP_K = int(os.getenv("TOP_K", "5"))
MIN_COVERAGE = float(os.getenv("MIN_COVERAGE", "0.55"))
MIN_BM25 = float(os.getenv("MIN_BM25", "2.0"))
MAX_UNSEEN = float(os.getenv("MAX_UNSEEN", "0.30"))

IDK = "I don't know. That isn't covered in the KJSIT information I have."
