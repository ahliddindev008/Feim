import re
from typing import Annotated

from fastapi import APIRouter, File, Form, HTTPException, Request, UploadFile
from fastapi.responses import RedirectResponse
from psycopg.errors import UniqueViolation

from ..database import connect_db
from ..services import require_admin, save_post_image
from ..teacher_auth import hash_password


router = APIRouter()
USERNAME_PATTERN = re.compile(r"[A-Za-z0-9._-]{3,50}\Z")


def _validate_account(full_name: str, username: str, password: str | None = None) -> tuple[str, str]:
    full_name = full_name.strip()
    username = username.strip().lower()
    if not full_name or len(full_name) > 180:
        raise HTTPException(status_code=400, detail="Ному насаби омӯзгорро пур кунед")
    if not USERNAME_PATTERN.fullmatch(username):
        raise HTTPException(
            status_code=400,
            detail="Логин бояд 3–50 аломати лотинӣ, рақам, нуқта, хат ё тире дошта бошад",
        )
    if password is not None and not 12 <= len(password) <= 256:
        raise HTTPException(status_code=400, detail="Рамз бояд аз 12 то 256 аломат бошад")
    return full_name, username


@router.post("/admin/teachers/create")
async def create_teacher(
    request: Request,
    full_name: Annotated[str, Form()],
    username: Annotated[str, Form()],
    password: Annotated[str, Form()],
    image: Annotated[UploadFile, File()],
):
    require_admin(request)
    full_name, username = _validate_account(full_name, username, password)
    image_result = await save_post_image(image)
    if image_result is None:
        raise HTTPException(status_code=400, detail="Акси омӯзгорро интихоб кунед")
    try:
        with connect_db() as db:
            db.execute(
                """
                INSERT INTO teacher_accounts
                    (full_name, username, password_hash,
                     profile_image_data, profile_image_type)
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    full_name,
                    username,
                    hash_password(password),
                    image_result[0],
                    image_result[1],
                ),
            )
    except UniqueViolation as exc:
        raise HTTPException(status_code=409, detail="Ин логин аллакай истифода шудааст") from exc
    return RedirectResponse("/admin#teachers", status_code=303)


@router.post("/admin/teachers/{teacher_id}/update")
async def update_teacher(
    request: Request,
    teacher_id: int,
    full_name: Annotated[str, Form()],
    username: Annotated[str, Form()],
    password: Annotated[str, Form()] = "",
    image: Annotated[UploadFile | None, File()] = None,
):
    require_admin(request)
    full_name, username = _validate_account(full_name, username, password or None)
    image_result = await save_post_image(image)
    password_hash = hash_password(password) if password else None
    image_data = image_result[0] if image_result else None
    image_type = image_result[1] if image_result else None
    try:
        with connect_db() as db:
            result = db.execute(
                """
                UPDATE teacher_accounts
                SET full_name = ?, username = ?,
                    password_hash = COALESCE(?, password_hash),
                    profile_image_data = COALESCE(?, profile_image_data),
                    profile_image_type = COALESCE(?, profile_image_type)
                WHERE id = ?
                """,
                (full_name, username, password_hash, image_data, image_type, teacher_id),
            )
            if result.rowcount == 0:
                raise HTTPException(status_code=404, detail="Омӯзгор ёфт нашуд")
    except UniqueViolation as exc:
        raise HTTPException(status_code=409, detail="Ин логин аллакай истифода шудааст") from exc
    return RedirectResponse("/admin#teachers", status_code=303)


@router.post("/admin/teachers/{teacher_id}/activate")
def activate_teacher(request: Request, teacher_id: int):
    require_admin(request)
    with connect_db() as db:
        result = db.execute(
            "UPDATE teacher_accounts SET is_active = TRUE WHERE id = ?",
            (teacher_id,),
        )
        if result.rowcount == 0:
            raise HTTPException(status_code=404, detail="Омӯзгор ёфт нашуд")
    return RedirectResponse("/admin#teachers", status_code=303)


@router.post("/admin/teachers/{teacher_id}/deactivate")
def deactivate_teacher(request: Request, teacher_id: int):
    require_admin(request)
    with connect_db() as db:
        result = db.execute(
            "UPDATE teacher_accounts SET is_active = FALSE WHERE id = ?",
            (teacher_id,),
        )
        if result.rowcount == 0:
            raise HTTPException(status_code=404, detail="Омӯзгор ёфт нашуд")
    return RedirectResponse("/admin#teachers", status_code=303)
