import os
from pathlib import Path

from dotenv import load_dotenv


ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")

DATABASE_URL = os.getenv("DATABASE_URL", "").strip()
ENVIRONMENT = os.getenv("ENVIRONMENT", "development").strip().lower()
COOKIE_SECURE = os.getenv("COOKIE_SECURE", "false").strip().lower() == "true"
SESSION_SECRET = os.getenv("SESSION_SECRET", "").strip()
ADMIN_USERNAME = os.getenv("ADMIN_USERNAME", "").strip()
ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "").strip()
FRONTEND_ORIGIN = "https://feim.netlify.app"
BACKEND_ORIGIN = "https://feim-l041.onrender.com"
CORS_ORIGINS = [
    origin.strip()
    for origin in os.getenv("CORS_ORIGINS", FRONTEND_ORIGIN).split(",")
    if origin.strip()
]

WEAK_SECRETS = {
    "",
    "change-this-development-secret",
    "replace-this-development-session-secret",
    "12345678",
    "Ali",
}

if ENVIRONMENT == "production":
    if len(SESSION_SECRET) < 32 or SESSION_SECRET in WEAK_SECRETS:
        raise RuntimeError("SESSION_SECRET must contain at least 32 random characters in production")
    if not ADMIN_USERNAME or not ADMIN_PASSWORD or ADMIN_PASSWORD in WEAK_SECRETS:
        raise RuntimeError("Set strong ADMIN_USERNAME and ADMIN_PASSWORD in production")
    if not COOKIE_SECURE:
        raise RuntimeError("COOKIE_SECURE=true is required in production")
FRONTEND_ROOT = ROOT / "frontend"
WEEK_LABELS = {"odd": "Ҳафтаи тоқ", "even": "Ҳафтаи ҷуфт"}
DAYS = ["Душанбе", "Сешанбе", "Чоршанбе", "Панҷшанбе", "Ҷумъа", "Шанбе"]
ALLOWED_IMAGE_TYPES = {
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".png": "image/png",
    ".webp": "image/webp",
}
