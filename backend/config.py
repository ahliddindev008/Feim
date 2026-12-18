import os
from pathlib import Path

from dotenv import load_dotenv

from .security import normalize_origin


ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")

DATABASE_URL = os.getenv("DATABASE_URL", "").strip()
ENVIRONMENT = os.getenv("ENVIRONMENT", "development").strip().lower()
COOKIE_SECURE = os.getenv("COOKIE_SECURE", "false").strip().lower() == "true"
SESSION_SECRET = os.getenv("SESSION_SECRET", "").strip()
ADMIN_USERNAME = os.getenv("ADMIN_USERNAME", "").strip()
ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "").strip()
FRONTEND_ORIGIN = "https://feim.netlify.app"
BACKEND_ORIGIN = os.getenv(
    "BACKEND_ORIGIN", "https://feim-l041.onrender.com"
).strip().rstrip("/")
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
    if (
        len(SESSION_SECRET) < 32
        or SESSION_SECRET in WEAK_SECRETS
        or SESSION_SECRET.lower().startswith(("replace-", "change-"))
    ):
        raise RuntimeError("SESSION_SECRET must contain at least 32 random characters in production")
    if (
        not ADMIN_USERNAME
        or ADMIN_USERNAME.lower().startswith("replace-")
        or len(ADMIN_PASSWORD) < 16
        or ADMIN_PASSWORD in WEAK_SECRETS
        or ADMIN_PASSWORD.lower().startswith(("replace-", "change-"))
    ):
        raise RuntimeError("Set ADMIN_USERNAME and an ADMIN_PASSWORD of at least 16 characters in production")
    if not COOKIE_SECURE:
        raise RuntimeError("COOKIE_SECURE=true is required in production")
    if not CORS_ORIGINS or any(
        normalize_origin(origin, origin_header=True) is None
        or not normalize_origin(origin, origin_header=True).startswith("https://")
        for origin in CORS_ORIGINS
    ):
        raise RuntimeError("CORS_ORIGINS must contain only HTTPS origins in production")
    if (
        normalize_origin(BACKEND_ORIGIN, origin_header=True) is None
        or not normalize_origin(BACKEND_ORIGIN, origin_header=True).startswith("https://")
    ):
        raise RuntimeError("BACKEND_ORIGIN must be an HTTPS origin in production")
FRONTEND_ROOT = ROOT / "frontend"
WEEK_LABELS = {"odd": "Ҳафтаи тоқ", "even": "Ҳафтаи ҷуфт"}
DAYS = ["Душанбе", "Сешанбе", "Чоршанбе", "Панҷшанбе", "Ҷумъа", "Шанбе"]
ALLOWED_IMAGE_TYPES = {
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".png": "image/png",
    ".webp": "image/webp",
}
