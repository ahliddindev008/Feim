from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import Response

from ..database import connect_db
from ..services import get_post, render


router = APIRouter()


@router.get("/news")
def news_page(request: Request):
    with connect_db() as db:
        posts = db.execute(
            """
            SELECT *, CASE WHEN image_data IS NOT NULL
                THEN '/posts/' || id || '/image' ELSE NULL END AS image_url
            FROM posts WHERE category = 'news' ORDER BY id DESC
            """
        ).fetchall()
    return render(request, "posts.html", posts=posts, page_title="Хабарҳо", category="news")


@router.get("/announcements")
def announcements_page(request: Request):
    with connect_db() as db:
        posts = db.execute(
            """
            SELECT *, CASE WHEN image_data IS NOT NULL
                THEN '/posts/' || id || '/image' ELSE NULL END AS image_url
            FROM posts WHERE category = 'announcements' ORDER BY id DESC
            """
        ).fetchall()
    return render(request, "posts.html", posts=posts, page_title="Эълонҳо", category="announcements")


@router.get("/posts/{post_id}")
def post_detail(request: Request, post_id: int):
    return render(request, "post_detail.html", post=get_post(post_id))


@router.get("/posts/{post_id}/image")
def post_image(post_id: int):
    post = get_post(post_id)
    if post.get("image_data"):
        return Response(
            content=bytes(post["image_data"]),
            media_type=post.get("image_type") or "application/octet-stream",
            headers={"Cache-Control": "public, max-age=86400"},
        )
    raise HTTPException(status_code=404, detail="Расм ёфт нашуд")
