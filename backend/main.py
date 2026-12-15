import os

from fastapi import FastAPI
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.middleware.sessions import SessionMiddleware

from .config import COOKIE_SECURE, CORS_ORIGINS, ENVIRONMENT, FRONTEND_ROOT, SESSION_SECRET
from .database import init_db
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
        if request.method in {"POST", "PUT", "PATCH", "DELETE"}:
            origin = request.headers.get("origin")
            referer = request.headers.get("referer")
            source = origin or referer
            if source:
                from urllib.parse import urlsplit

                source_host = urlsplit(source).netloc
                allowed_hosts = {
                    urlsplit(origin).netloc
                    for origin in CORS_ORIGINS
                    if urlsplit(origin).netloc
                }
                allowed_hosts.add(request.url.netloc)
                if source_host and source_host not in allowed_hosts:
                    return JSONResponse(
                        status_code=403,
                        content={"detail": "Дархости байни-сомонаӣ рад шуд"},
                    )
            elif ENVIRONMENT == "production":
                return JSONResponse(
                    status_code=403,
                    content={"detail": "Сарлавҳаи Origin ё Referer талаб карда мешавад"},
                )

        response = await call_next(request)
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        response.headers["Permissions-Policy"] = "camera=(), microphone=(), geolocation=()"
        response.headers["Content-Security-Policy"] = (
            "default-src 'self'; img-src 'self' data:; "
            "style-src 'self' 'unsafe-inline'; script-src 'self'; "
            "font-src 'self'; frame-ancestors 'none'; base-uri 'self'; "
            "form-action 'self' https://feim-l041.onrender.com"
        )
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
