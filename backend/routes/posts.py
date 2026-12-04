from fastapi import APIRouter, Request

from ..database import connect_db
from ..services import get_post, render


router = APIRouter()


@router.get("/news")
def news_page(request: Request):
    with connect_db() as db:
        posts = db.execute(
            "SELECT * FROM posts WHERE category = 'news' ORDER BY id DESC"
        ).fetchall()
    return render(request, "posts.html", posts=posts, page_title="Хабарҳо", category="news")


@router.get("/announcements")
def announcements_page(request: Request):
    with connect_db() as db:
        posts = db.execute(
            "SELECT * FROM posts WHERE category = 'announcements' ORDER BY id DESC"
        ).fetchall()
    return render(request, "posts.html", posts=posts, page_title="Эълонҳо", category="announcements")


@router.get("/posts/{post_id}")
def post_detail(request: Request, post_id: int):
    return render(request, "post_detail.html", post=get_post(post_id))
