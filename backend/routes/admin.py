import os
import secrets
import time
import uuid
from typing import Annotated

from fastapi import APIRouter, File, Form, HTTPException, Request, UploadFile
from fastapi.responses import RedirectResponse

from ..config import DAYS, WEEK_LABELS
from ..database import connect_db
from ..faculty_data import DEPARTMENTS
from ..services import (
    find_department,
    render,
    require_admin,
    save_post_image,
    validate_post,
    validate_schedule,
    validate_schedule_values,
)


router = APIRouter()
LOGIN_ATTEMPTS: dict[str, list[float]] = {}
MAX_LOGIN_ATTEMPTS = 5
LOGIN_WINDOW_SECONDS = 15 * 60


def login_attempt_allowed(client_ip: str) -> bool:
    now = time.monotonic()
    attempts = [attempt for attempt in LOGIN_ATTEMPTS.get(client_ip, []) if now - attempt < LOGIN_WINDOW_SECONDS]
    LOGIN_ATTEMPTS[client_ip] = attempts
    return len(attempts) < MAX_LOGIN_ATTEMPTS


def record_login_attempt(client_ip: str) -> None:
    LOGIN_ATTEMPTS.setdefault(client_ip, []).append(time.monotonic())


@router.get("/admin/login")
def admin_login(request: Request):
    if request.session.get("is_admin"):
        return RedirectResponse("/admin", status_code=303)
    return render(request, "login.html", error=None)


@router.post("/admin/login")
def admin_login_submit(
    request: Request,
    username: Annotated[str, Form()],
    password: Annotated[str, Form()],
):
    client_ip = request.client.host if request.client else "unknown"
    if not login_attempt_allowed(client_ip):
        raise HTTPException(status_code=429, detail="Бисёр кӯшиши воридшавӣ. Баъд аз чанд дақиқа дубора кӯшиш кунед")

    expected_user = os.getenv("ADMIN_USERNAME", "").strip()
    expected_password = os.getenv("ADMIN_PASSWORD", "").strip()
    if not expected_user or not expected_password:
        raise HTTPException(status_code=503, detail="Маълумоти воридшавии админ танзим нашудааст")

    if secrets.compare_digest(username, expected_user) and secrets.compare_digest(password, expected_password):
        LOGIN_ATTEMPTS.pop(client_ip, None)
        request.session.clear()
        request.session["is_admin"] = True
        return RedirectResponse("/admin", status_code=303)
    record_login_attempt(client_ip)
    return render(request, "login.html", error="Логин ё рамз нодуруст аст")


@router.post("/admin/logout")
def admin_logout(request: Request):
    request.session.clear()
    return RedirectResponse("/", status_code=303)


@router.get("/admin")
def admin_dashboard(request: Request):
    require_admin(request)
    with connect_db() as db:
        schedule_specialties = db.execute(
            "SELECT * FROM schedule_specialties ORDER BY name"
        ).fetchall()
        schedule_rows = db.execute(
            """
            SELECT r.*, s.name AS specialty_name, s.study_language, s.group_mode
            FROM schedule r
            LEFT JOIN schedule_specialties s ON s.specialty_slug = r.specialty_slug
            ORDER BY r.id DESC
            """
        ).fetchall()
        posts = db.execute(
            """
            SELECT *, CASE WHEN image_data IS NOT NULL
                THEN '/posts/' || id || '/image' ELSE NULL END AS image_url
            FROM posts ORDER BY id DESC
            """
        ).fetchall()
        exam_schedules = db.execute(
            """
            SELECT * FROM exam_rating_schedules
            WHERE schedule_type = 'exam'
            ORDER BY exam_date, start_time, id
            """
        ).fetchall()
        rating_schedules = db.execute(
            """
            SELECT * FROM exam_rating_schedules
            WHERE schedule_type = 'rating'
            ORDER BY exam_date, start_time, id
            """
        ).fetchall()
        teachers = db.execute(
            """
            SELECT id, full_name, username, is_active,
                   profile_image_data IS NOT NULL AS has_image
            FROM teacher_accounts
            ORDER BY full_name, id
            """
        ).fetchall()
    return render(
        request,
        "admin.html",
        departments=DEPARTMENTS,
        schedule_rows=schedule_rows,
        schedule_specialties=schedule_specialties,
        posts=posts,
        exam_schedules=exam_schedules,
        rating_schedules=rating_schedules,
        teachers=teachers,
        days=DAYS,
        week_labels=WEEK_LABELS,
    )


@router.post("/admin/schedule/create")
def create_schedule(
    request: Request,
    department_slug: Annotated[str, Form()],
    specialty_name: Annotated[str, Form()],
    study_language: Annotated[str, Form()],
    group_mode: Annotated[str, Form()],
    group_name: Annotated[str, Form()],
    week_type: Annotated[str, Form()],
    day: Annotated[str, Form()],
    start_time: Annotated[str, Form()],
    end_time: Annotated[str, Form()],
    subject: Annotated[str, Form()],
    room: Annotated[str, Form()],
    teacher: Annotated[str, Form()],
):
    require_admin(request)
    find_department(department_slug)
    if not specialty_name.strip() or not study_language.strip() or group_mode not in {"single", "ab"}:
        raise HTTPException(status_code=400, detail="Маълумоти ихтисос, забон ё гурӯҳ нодуруст аст")
    validate_schedule_values(
        group_name, group_mode, week_type, day, start_time, end_time,
        subject, room, teacher,
    )
    with connect_db() as db:
        specialty = db.execute(
            """
            SELECT specialty_slug, group_mode FROM schedule_specialties
            WHERE department_slug = ? AND LOWER(name) = LOWER(?)
            """,
            (department_slug, specialty_name.strip()),
        ).fetchone()
        if specialty is None:
            specialty_slug = f"schedule-{uuid.uuid4().hex}"
            db.execute(
                """
                INSERT INTO schedule_specialties
                    (specialty_slug, department_slug, name, study_language, group_mode)
                VALUES (?, ?, ?, ?, ?)
                """,
                (specialty_slug, department_slug, specialty_name.strip(), study_language.strip(), group_mode),
            )
        else:
            specialty_slug = specialty["specialty_slug"]
            schedule_count = db.execute(
                "SELECT COUNT(*) AS count FROM schedule WHERE specialty_slug = ?",
                (specialty_slug,),
            ).fetchone()["count"]
            if schedule_count and specialty["group_mode"] != group_mode:
                raise HTTPException(
                    status_code=409,
                    detail="Барои ин ихтисос аллакай дарс ҳаст. Навъи гурӯҳро тағйир дода намешавад.",
                )
            db.execute(
                """
                UPDATE schedule_specialties
                SET study_language = ?, group_mode = ?
                WHERE specialty_slug = ?
                """,
                (study_language.strip(), group_mode, specialty_slug),
            )
        db.execute(
            """INSERT INTO schedule
               (department_slug, specialty_slug, group_name, week_type, day,
                start_time, end_time, subject, room, teacher)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (department_slug, specialty_slug, group_name, week_type, day, start_time, end_time, subject, room, teacher),
        )
    return RedirectResponse("/admin#schedule", status_code=303)


@router.post("/admin/schedule/{row_id}/update")
def update_schedule(
    request: Request,
    row_id: int,
    department_slug: Annotated[str, Form()],
    specialty_slug: Annotated[str, Form()],
    group_name: Annotated[str, Form()],
    week_type: Annotated[str, Form()],
    day: Annotated[str, Form()],
    start_time: Annotated[str, Form()],
    end_time: Annotated[str, Form()],
    subject: Annotated[str, Form()],
    room: Annotated[str, Form()],
    teacher: Annotated[str, Form()],
):
    require_admin(request)
    validate_schedule(
        department_slug, specialty_slug, group_name, week_type, day,
        start_time, end_time, subject, room, teacher,
    )
    with connect_db() as db:
        result = db.execute(
            """UPDATE schedule SET department_slug=?, specialty_slug=?, group_name=?,
               week_type=?, day=?, start_time=?, end_time=?, subject=?, room=?, teacher=?
               WHERE id=?""",
            (department_slug, specialty_slug, group_name, week_type, day, start_time, end_time, subject, room, teacher, row_id),
        )
        if result.rowcount == 0:
            raise HTTPException(status_code=404, detail="Дарси ҷадвал ёфт нашуд")
    return RedirectResponse("/admin#schedule", status_code=303)


@router.post("/admin/schedule/{row_id}/delete")
def delete_schedule(request: Request, row_id: int):
    require_admin(request)
    with connect_db() as db:
        db.execute("DELETE FROM schedule WHERE id = ?", (row_id,))
    return RedirectResponse("/admin#schedule", status_code=303)


@router.post("/admin/posts/create")
async def create_post(
    request: Request,
    category: Annotated[str, Form()],
    title: Annotated[str, Form()],
    body: Annotated[str, Form()],
    summary: Annotated[str, Form()] = "",
    image: Annotated[UploadFile | None, File()] = None,
):
    require_admin(request)
    validate_post(category, title, body)
    if len(summary.strip()) > 500:
        raise HTTPException(status_code=400, detail="Хулоса набояд аз 500 аломат зиёд бошад")
    image_result = await save_post_image(image)
    with connect_db() as db:
        db.execute(
            """
            INSERT INTO posts (category, title, summary, body, image_data, image_type)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                category,
                title,
                summary.strip(),
                body,
                image_result[0] if image_result else None,
                image_result[1] if image_result else None,
            ),
        )
    return RedirectResponse("/admin#posts", status_code=303)


@router.post("/admin/posts/{post_id}/update")
async def update_post(
    request: Request,
    post_id: int,
    category: Annotated[str, Form()],
    title: Annotated[str, Form()],
    body: Annotated[str, Form()],
    summary: Annotated[str, Form()] = "",
    image: Annotated[UploadFile | None, File()] = None,
):
    require_admin(request)
    validate_post(category, title, body)
    if len(summary.strip()) > 500:
        raise HTTPException(status_code=400, detail="Хулоса набояд аз 500 аломат зиёд бошад")
    image_result = await save_post_image(image)
    with connect_db() as db:
        if image_result:
            db.execute(
                """
                UPDATE posts
                SET category=?, title=?, summary=?, body=?,
                    image_data=?, image_type=?
                WHERE id=?
                """,
                (
                    category,
                    title,
                    summary.strip(),
                    body,
                    image_result[0],
                    image_result[1],
                    post_id,
                ),
            )
        else:
            db.execute(
                "UPDATE posts SET category=?, title=?, summary=?, body=? WHERE id=?",
                (category, title, summary.strip(), body, post_id),
            )
    return RedirectResponse("/admin#posts", status_code=303)


@router.post("/admin/posts/{post_id}/delete")
def delete_post(request: Request, post_id: int):
    require_admin(request)
    with connect_db() as db:
        db.execute("DELETE FROM posts WHERE id = ?", (post_id,))
    return RedirectResponse("/admin#posts", status_code=303)
