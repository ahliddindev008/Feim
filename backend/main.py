import os

from fastapi import FastAPI
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.middleware.sessions import SessionMiddleware

from .config import (
    BACKEND_ORIGIN,
    COOKIE_SECURE,
    CORS_ORIGINS,
    ENVIRONMENT,
    FRONTEND_ROOT,
    SESSION_SECRET,
)
from .database import init_db
from .security import normalize_origin
from .routes.admin import router as admin_router
from .routes.admin_teachers import router as admin_teachers_router
from .routes.exam_schedules import router as exam_schedules_router
from .routes.leadership import router as leadership_router
from .routes.posts import router as posts_router
from .routes.public import router as public_router
from .routes.schedule import router as schedule_router
from .routes.specialties import router as specialties_router
from .routes.teachers import router as teachers_router


app = FastAPI(title="Факултети соҳибкорӣ ва менеҷменти байналмилалӣ")
app.add_middleware(
    SessionMiddleware,
    secret_key=SESSION_SECRET or os.urandom(32).hex(),
    session_cookie="__Host-feim_session" if COOKIE_SECURE else "feim_session",
    same_site="none" if COOKIE_SECURE else "lax",
    https_only=COOKIE_SECURE,
    max_age=8 * 60 * 60,
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=bool(CORS_ORIGINS),
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["*"],
)


class SecurityHeadersMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request, call_next):
        response = None
        if request.method in {"POST", "PUT", "PATCH", "DELETE"}:
            origin = request.headers.get("origin")
            referer = request.headers.get("referer")
            source = origin if origin is not None else referer
            trusted_origins = {
                normalized
                for value in (*CORS_ORIGINS, BACKEND_ORIGIN)
                if (normalized := normalize_origin(value, origin_header=True))
            }
            source_origin = (
                normalize_origin(source, origin_header=origin is not None)
                if source is not None
                else None
            )
            if source is not None and (
                source_origin is None or source_origin not in trusted_origins
            ):
                response = JSONResponse(
                    status_code=403,
                    content={"detail": "Дархости байни-сомонаӣ рад шуд"},
                )
            elif source is None and ENVIRONMENT == "production":
                response = JSONResponse(
                    status_code=403,
                    content={"detail": "Сарлавҳаи Origin ё Referer талаб карда мешавад"},
                )

        if response is None:
            response = await call_next(request)
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        response.headers["Permissions-Policy"] = "camera=(), microphone=(), geolocation=()"
        response.headers["X-Permitted-Cross-Domain-Policies"] = "none"
        response.headers["Content-Security-Policy"] = (
            "default-src 'self'; img-src 'self' data:; object-src 'none'; "
            "style-src 'self' 'unsafe-inline'; script-src 'self'; "
            "font-src 'self'; frame-ancestors 'none'; base-uri 'self'; "
            f"connect-src 'self' {BACKEND_ORIGIN}; "
            f"form-action 'self' {BACKEND_ORIGIN}; "
            "upgrade-insecure-requests"
        )
        if (
            request.url.path.startswith("/admin")
            or request.url.path in {"/teachers/login", "/teachers/logout", "/teachers/dashboard"}
            or request.url.path.startswith("/teachers/articles/")
        ):
            response.headers["Cache-Control"] = "no-store"
        if ENVIRONMENT == "production":
            response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
        return response


app.add_middleware(SecurityHeadersMiddleware)
app.mount("/static", StaticFiles(directory=FRONTEND_ROOT), name="static")

init_db()

app.include_router(public_router)
app.include_router(teachers_router)
app.include_router(admin_teachers_router)
app.include_router(exam_schedules_router)
app.include_router(leadership_router)
app.include_router(specialties_router)
app.include_router(schedule_router)
app.include_router(posts_router)
app.include_router(admin_router)
