from fastapi import APIRouter, Request
from fastapi.responses import RedirectResponse

from ..database import connect_db
from ..faculty_data import FACULTY_INFO
from ..services import render


router = APIRouter()


@router.get("/")
def home(request: Request):
    with connect_db() as db:
        news = db.execute(
            """
            SELECT *, CASE WHEN image_data IS NOT NULL
                THEN '/posts/' || id || '/image' ELSE NULL END AS image_url
            FROM posts WHERE category = 'news' AND author_id IS NULL
            ORDER BY id DESC LIMIT 3
            """
        ).fetchall()
        announcements = db.execute(
            """
            SELECT *, CASE WHEN image_data IS NOT NULL
                THEN '/posts/' || id || '/image' ELSE NULL END AS image_url
            FROM posts WHERE category = 'announcements' AND author_id IS NULL
            ORDER BY id DESC LIMIT 3
            """
        ).fetchall()
    return render(
        request,
        "home.html",
        news=news,
        announcements=announcements,
        faculty=FACULTY_INFO,
    )


@router.get("/about")
def about_faculty(request: Request):
    return render(request, "about.html", page_title="Дар бораи факултет")


@router.get("/login")
def unified_login(request: Request):
    if request.session.get("is_admin"):
        return RedirectResponse("/admin", status_code=303)
    if request.session.get("user_type") == "teacher" and request.session.get("teacher_id"):
        return RedirectResponse("/teachers/dashboard", status_code=303)
    return render(request, "unified_login.html", error=None)


@router.get("/api/home")
def home_api():
    with connect_db() as db:
        news = db.execute(
            """
            SELECT id, category, title, summary, body, created_at,
                CASE WHEN image_data IS NOT NULL
                    THEN '/posts/' || id || '/image' ELSE NULL END AS image_url
            FROM posts WHERE category = 'news' AND author_id IS NULL
            ORDER BY id DESC LIMIT 3
            """
        ).fetchall()
        announcements = db.execute(
            """
            SELECT id, category, title, summary, body, created_at,
                CASE WHEN image_data IS NOT NULL
                    THEN '/posts/' || id || '/image' ELSE NULL END AS image_url
            FROM posts WHERE category = 'announcements' AND author_id IS NULL
            ORDER BY id DESC LIMIT 3
            """
        ).fetchall()
    return {"faculty": FACULTY_INFO, "news": news, "announcements": announcements}
