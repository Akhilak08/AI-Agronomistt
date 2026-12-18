"""Backend configuration for AI Agronomist."""

import os
from pathlib import Path
from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parent.parent
ENV_PATH = PROJECT_ROOT / ".env"

# Load environment variables without ever printing or exposing secret values.
if ENV_PATH.exists():
    load_dotenv(ENV_PATH, override=False)

APP_TITLE = "AI Agronomist API"
APP_DESCRIPTION = "FastAPI wrapper around the AI Agronomist RAG engine for Telangana farmers."
APP_VERSION = "1.0.0"

DATA_DIR = PROJECT_ROOT / "data" / "agriculture"
MODEL_DIR = PROJECT_ROOT / "models"
INDEX_PATH = MODEL_DIR / "agriculture.index"
METADATA_PATH = MODEL_DIR / "agriculture_metadata.json"

DEFAULT_STATE = "Telangana"

CORS_ORIGINS = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    "http://localhost:4173",
    "http://127.0.0.1:4173",
    "http://localhost:3000",
    "http://127.0.0.1:3000",
    "http://localhost:5174",
    "http://127.0.0.1:5174",
    "https://ai-agronimist.vercel.app",
]


def is_gemini_configured() -> bool:
    """Return True if GEMINI_API_KEY is present and non-empty."""
    return bool(os.getenv("GEMINI_API_KEY", "").strip())
