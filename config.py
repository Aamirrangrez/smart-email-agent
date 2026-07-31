import os
from pathlib import Path
from dotenv import load_dotenv

# Load .env file
BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
GOOGLE_SHEET_NAME = os.getenv("GOOGLE_SHEET_NAME", "Smart Inbox Expenses")
POLL_INTERVAL_SECONDS = int(os.getenv("POLL_INTERVAL_SECONDS", "300"))
FOLLOWUP_CHECK_DAYS = int(os.getenv("FOLLOWUP_CHECK_DAYS", "3"))

CREDENTIALS_PATH = BASE_DIR / "credentials.json"
TOKEN_PATH = BASE_DIR / "token.json"
DATA_DIR = BASE_DIR / "data"

STATE_FILE = DATA_DIR / "state.json"
FOLLOWUPS_FILE = DATA_DIR / "followups.json"

SCOPES = [
    "https://www.googleapis.com/auth/gmail.modify",
    "https://www.googleapis.com/auth/gmail.compose",
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive.file"
]

LABELS = {
    "URGENT": "⚡ Urgent",
    "ACTION_REQUIRED": "📋 Action Required",
    "INVOICE": "📄 Invoice/Receipt",
    "NEWSLETTER": "📰 Newsletter",
    "PERSONAL": "👤 Personal",
    "FYI": "ℹ️ FYI"
}
