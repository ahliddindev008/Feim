import time
from typing import Annotated

from fastapi import APIRouter, File, Form, HTTPException, Request, UploadFile
from fastapi.responses import RedirectResponse, Response

from ..article_files import MAX_ARTICLE_FILE_SIZE, extract_article_text
from ..database import connect_db
from ..services import save_post_image, render
from ..teacher_auth import require_teacher, verify_password


router = APIRouter()
LOGIN_ATTEMPTS: dict[str, list[float]] = {}
MAX_LOGIN_ATTEMPTS = 5
LOGIN_WINDOW_SECONDS = 15 * 60


def _login_attempt_allowed(client_ip: str) -> bool:
    now = time.monotonic()
    attempts = [
        attempt
        for attempt in LOGIN_ATTEMPTS.get(client_ip, [])
        if now - attempt < LOGIN_WINDOW_SECONDS
    ]
    LOGIN_ATTEMPTS[client_ip] = attempts
    return len(attempts) < MAX_LOGIN_ATTEMPTS


def _record_login_attempt(client_ip: str) -> None:
    LOGIN_ATTEMPTS.setdefault(client_ip, []).append(time.monotonic())


@router.get("/teachers/login")
def teacher_login(request: Request):
    if request.session.get("user_type") == "teacher":
        try:
            require_teacher(request)
        except HTTPException as exc:
            if exc.status_code != 401:
                raise
        else:
            return RedirectResponse("/teachers/dashboard", status_code=303)
    return render(request, "teacher_login.html", error=None)


@router.post("/teachers/login")
def teacher_login_submit(
    request: Request,
    username: Annotated[str, Form()],
    password: Annotated[str, Form()],
):
    client_ip = request.client.host if request.client else "unknown"
    if not _login_attempt_allowed(client_ip):
        raise HTTPException(status_code=429, detail="Бисёр кӯшиши воридшавӣ. Баъдтар дубора кӯшиш кунед")
    with connect_db() as db:
        teacher = db.execute(
            """
            SELECT id, password_hash
            FROM teacher_accounts
            WHERE LOWER(username) = LOWER(?) AND is_active = TRUE
            """,
            (username.strip(),),
        ).fetchone()
    if teacher is None or not verify_password(password, teacher["password_hash"]):
        _record_login_attempt(client_ip)
        return render(
            request,
            "teacher_login.html",
            error="Номи корбар ё рамз нодуруст аст",
        )
    LOGIN_ATTEMPTS.pop(client_ip, None)
    request.session.clear()
    request.session["user_type"] = "teacher"
    request.session["teacher_id"] = teacher["id"]
    return RedirectResponse("/teachers/dashboard", status_code=303)


@router.post("/teachers/logout")
def teacher_logout(request: Request):
    request.session.clear()
    return RedirectResponse("/", status_code=303)


@router.get("/teachers/dashboard")
def teacher_dashboard(request: Request):
    teacher = require_teacher(request)
    with connect_db() as db:
        posts = db.execute(
            """
            SELECT id, title, summary, created_at
            FROM posts
            WHERE author_id = ?
            ORDER BY id DESC
            """,
            (teacher["id"],),
        ).fetchall()
    return render(request, "teacher_dashboard.html", teacher=teacher, posts=posts)


@router.post("/teachers/articles/create")
async def teacher_create_article(
    request: Request,
    title: Annotated[str, Form()],
    summary: Annotated[str, Form()],
    article_file: Annotated[UploadFile, File()],
    image: Annotated[UploadFile, File()],
):
    teacher = require_teacher(request)
    title = title.strip()
    summary = summary.strip()
    if not title or len(title) > 200:
        raise HTTPException(status_code=400, detail="Сарлавҳаро пур кунед (то 200 аломат)")
    if not summary or len(summary) > 500:
        raise HTTPException(status_code=400, detail="Хулосаро пур кунед (то 500 аломат)")
    if not article_file.filename:
        raise HTTPException(status_code=400, detail="Файли мақоларо интихоб кунед")

    article_content = await article_file.read(MAX_ARTICLE_FILE_SIZE + 1)
    body = extract_article_text(article_file.filename, article_content)
    image_result = await save_post_image(image)
    if image_result is None:
        raise HTTPException(status_code=400, detail="Расми мақоларо интихоб кунед")

    with connect_db() as db:
        post = db.execute(
            """
            INSERT INTO posts
                (category, title, summary, body, image_data, image_type, author_id)
            VALUES ('news', ?, ?, ?, ?, ?, ?)
            RETURNING id
            """,
            (
                title,
                summary,
                body,
                image_result[0],
                image_result[1],
                teacher["id"],
            ),
        ).fetchone()
    return RedirectResponse(f"/posts/{post['id']}", status_code=303)


@router.get("/teachers/{teacher_id}/image")
def teacher_profile_image(teacher_id: int):
    with connect_db() as db:
        teacher = db.execute(
            """
            SELECT profile_image_data, profile_image_type
            FROM teacher_accounts
            WHERE id = ?
            """,
            (teacher_id,),
        ).fetchone()
    if teacher is None:
        raise HTTPException(status_code=404, detail="Омӯзгор ёфт нашуд")
    return Response(
        content=bytes(teacher["profile_image_data"]),
        media_type=teacher["profile_image_type"],
        headers={"Cache-Control": "public, max-age=3600"},
    )
