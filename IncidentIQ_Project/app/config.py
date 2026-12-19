import os
from dotenv import load_dotenv
load_dotenv()
DEMO_MODE = os.getenv("DEMO_MODE", "true").lower() == "true"
DB_PATH = os.getenv("DATABASE_PATH", "./incidentiq.db")
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "").strip()
GROQ_MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")
HINDSIGHT_BASE_URL = os.getenv("HINDSIGHT_BASE_URL", "http://localhost:8888").rstrip("/")
HINDSIGHT_API_KEY = os.getenv("HINDSIGHT_API_KEY", "").strip()
HINDSIGHT_BANK_ID = os.getenv("HINDSIGHT_BANK_ID", "incident-response-agent")
