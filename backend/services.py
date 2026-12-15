from datetime import time
from pathlib import Path

from fastapi import HTTPException, Request, UploadFile
from fastapi.templating import Jinja2Templates

from .config import ALLOWED_IMAGE_TYPES, DAYS, FRONTEND_ROOT, WEEK_LABELS
from .database import connect_db
from .faculty_data import DEPARTMENTS


templates = Jinja2Templates(directory=FRONTEND_ROOT)


def render(request: Request, page: str, **context):
    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={"request": request, "page": page, **context},
    )


def find_department(slug: str) -> dict:
    department = next((item for item in DEPARTMENTS if item["slug"] == slug), None)
    if department is None:
        raise HTTPException(status_code=404, detail="Кафедра ёфт нашуд")
    return department


def find_specialty(department: dict, slug: str) -> dict:
    specialty = next(
        (item for item in department["specialties"] if item["slug"] == slug), None
    )
    if specialty is None:
        raise HTTPException(status_code=404, detail="Ихтисос ёфт нашуд")
    return specialty


def get_schedule_specialty(department_slug: str, specialty_slug: str):
    find_department(department_slug)
    with connect_db() as db:
        specialty = db.execute(
            """
            SELECT specialty_slug AS slug, * FROM schedule_specialties
            WHERE department_slug = ? AND specialty_slug = ?
            """,
            (department_slug, specialty_slug),
        ).fetchone()
    if specialty is None:
        raise HTTPException(status_code=404, detail="Ихтисоси ҷадвал ёфт нашуд")
    return specialty


def require_admin(request: Request) -> None:
    if not request.session.get("is_admin"):
        raise HTTPException(status_code=401, detail="Аввал ворид шавед")


def get_post(post_id: int):
    with connect_db() as db:
        post = db.execute(
            """
            SELECT p.*, t.full_name AS author_name,
                   CASE WHEN t.profile_image_data IS NOT NULL
                       THEN '/teachers/' || t.id || '/image' ELSE NULL END AS author_image_url
            FROM posts p
            LEFT JOIN teacher_accounts t ON t.id = p.author_id
            WHERE p.id = ?
            """,
            (post_id,),
        ).fetchone()
    if post is None:
        raise HTTPException(status_code=404, detail="Мавод ёфт нашуд")
    post["image_url"] = f"/posts/{post['id']}/image" if post.get("image_data") else None
    return post


async def save_post_image(image: UploadFile | None) -> tuple[bytes, str] | None:
    if image is None or not image.filename:
        return None
    extension = Path(image.filename).suffix.lower()
    if extension not in ALLOWED_IMAGE_TYPES or image.content_type != ALLOWED_IMAGE_TYPES[extension]:
        raise HTTPException(status_code=400, detail="Танҳо JPG, PNG ё WEBP иҷозат аст")
    content = await image.read(5 * 1024 * 1024 + 1)
    if len(content) > 5 * 1024 * 1024:
        raise HTTPException(status_code=413, detail="Андозаи расм бояд то 5 МБ бошад")
    valid_signature = (
        content.startswith(b"\xff\xd8\xff")
        if extension in {".jpg", ".jpeg"}
        else content.startswith(b"\x89PNG\r\n\x1a\n")
        if extension == ".png"
        else len(content) >= 12 and content[:4] == b"RIFF" and content[8:12] == b"WEBP"
    )
    if not valid_signature:
        raise HTTPException(status_code=400, detail="Файли интихобшуда тасвири дуруст нест")
    return content, ALLOWED_IMAGE_TYPES[extension]

def validate_schedule(
    department_slug: str,
    specialty_slug: str,
    group_name: str,
    week_type: str,
    day: str,
    start_time: str,
    end_time: str,
    subject: str,
    room: str,
    teacher: str,
) -> None:
    specialty = get_schedule_specialty(department_slug, specialty_slug)
    validate_schedule_values(
        group_name,
        specialty["group_mode"],
        week_type,
        day,
        start_time,
        end_time,
        subject,
        room,
        teacher,
    )


def validate_schedule_values(
    group_name: str,
    group_mode: str,
    week_type: str,
    day: str,
    start_time: str,
    end_time: str,
    subject: str,
    room: str,
    teacher: str,
) -> None:
    allowed_groups = {"all"} if group_mode == "single" else {"А", "Б"}
    if group_name not in allowed_groups or week_type not in WEEK_LABELS or day not in DAYS:
        raise HTTPException(status_code=400, detail="Маълумоти ҷадвал нодуруст аст")
    if not all(value.strip() for value in (subject, room, teacher)):
        raise HTTPException(status_code=400, detail="Фан, аудитория ва омӯзгорро пур кунед")
    try:
        start = time.fromisoformat(start_time)
        end = time.fromisoformat(end_time)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail="Вақти дарс нодуруст аст") from exc
    if end <= start:
        raise HTTPException(status_code=400, detail="Вақти анҷом бояд баъд аз вақти оғоз бошад")


def validate_post(category: str, title: str, body: str) -> None:
    if category not in {"news", "announcements"}:
        raise HTTPException(status_code=400, detail="Навъи мавод нодуруст аст")
    if not title.strip() or not body.strip():
        raise HTTPException(status_code=400, detail="Сарлавҳа ва матни маводро пур кунед")
