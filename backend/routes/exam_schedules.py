from datetime import date, time
from typing import Annotated

from fastapi import APIRouter, Form, HTTPException, Request
from fastapi.responses import RedirectResponse

from ..database import connect_db
from ..services import render, require_admin


router = APIRouter()
SCHEDULE_TYPES = {"exams": "exam", "ratings": "rating"}


def _schedule_type(section: str) -> str:
    schedule_type = SCHEDULE_TYPES.get(section)
    if schedule_type is None:
        raise HTTPException(status_code=404, detail="Навъи ҷадвал ёфт нашуд")
    return schedule_type


def _validate_entry(
    exam_date: str,
    start_time: str,
    end_time: str,
    specialty: str,
    specialty_code: str,
    location: str,
    subject: str,
    examiner: str,
) -> tuple[date, str, str, str, str, str, str, str]:
    try:
        parsed_date = date.fromisoformat(exam_date)
        parsed_start = time.fromisoformat(start_time)
        parsed_end = time.fromisoformat(end_time)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail="Сана ё вақти ҷадвал нодуруст аст") from exc
    if parsed_end <= parsed_start:
        raise HTTPException(status_code=400, detail="Вақти анҷом бояд баъд аз вақти оғоз бошад")

    values: tuple[str, str, str, str, str, str, str] = (
        specialty.strip(),
        specialty_code.strip(),
        start_time.strip(),
        end_time.strip(),
        location.strip(),
        subject.strip(),
        examiner.strip(),
    )
    if not all(values):
        raise HTTPException(status_code=400, detail="Ҳамаи майдонҳои ҷадвалро пур кунед")
    if any(len(value) > 200 for value in values):
        raise HTTPException(status_code=400, detail="Матни майдон набояд аз 200 аломат зиёд бошад")
    return (parsed_date, *values)


def _get_specialties(schedule_type: str):
    with connect_db() as db:
        return db.execute(
            """
            SELECT MIN(id) AS id, specialty, specialty_code
            FROM exam_rating_schedules
            WHERE schedule_type = ?
            GROUP BY specialty, specialty_code
            ORDER BY specialty, specialty_code
            """,
            (schedule_type,),
        ).fetchall()


def _get_specialty_schedule(schedule_type: str, specialty_id: int):
    with connect_db() as db:
        specialty = db.execute(
            """
            SELECT specialty, specialty_code
            FROM exam_rating_schedules
            WHERE id = ? AND schedule_type = ?
            """,
            (specialty_id, schedule_type),
        ).fetchone()
        if specialty is None:
            raise HTTPException(status_code=404, detail="Ихтисос дар ҷадвал ёфт нашуд")
        entries = db.execute(
            """
            SELECT * FROM exam_rating_schedules
            WHERE schedule_type = ? AND specialty = ? AND specialty_code = ?
            ORDER BY exam_date, start_time, id
            """,
            (schedule_type, specialty["specialty"], specialty["specialty_code"]),
        ).fetchall()
    return specialty, entries


def _redirect_to_section(section: str) -> RedirectResponse:
    return RedirectResponse(f"/admin#{section}", status_code=303)


@router.get("/exams")
def exams_page(request: Request):
    return render(
        request,
        "exam_specialties.html",
        page_title="Ҷадвали имтиҳонҳо",
        schedule_type="exams",
        specialties=_get_specialties("exam"),
    )


@router.get("/ratings")
def ratings_page(request: Request):
    return render(
        request,
        "exam_specialties.html",
        page_title="Ҷадвали рейтинг",
        schedule_type="ratings",
        specialties=_get_specialties("rating"),
    )


@router.get("/exams/specialty/{specialty_id}")
def exam_specialty_page(request: Request, specialty_id: int):
    specialty, entries = _get_specialty_schedule("exam", specialty_id)
    return render(
        request,
        "exam_schedules.html",
        page_title="Ҷадвали имтиҳонҳо",
        schedule_type="exams",
        specialty=specialty,
        entries=entries,
    )


@router.get("/ratings/specialty/{specialty_id}")
def rating_specialty_page(request: Request, specialty_id: int):
    specialty, entries = _get_specialty_schedule("rating", specialty_id)
    return render(
        request,
        "exam_schedules.html",
        page_title="Ҷадвали рейтинг",
        schedule_type="ratings",
        specialty=specialty,
        entries=entries,
    )


@router.post("/admin/schedules/{section}/create")
def create_exam_or_rating(
    request: Request,
    section: str,
    exam_date: Annotated[str, Form()],
    start_time: Annotated[str, Form()],
    end_time: Annotated[str, Form()],
    specialty: Annotated[str, Form()],
    specialty_code: Annotated[str, Form()],
    location: Annotated[str, Form()],
    subject: Annotated[str, Form()],
    examiner: Annotated[str, Form()],
):
    require_admin(request)
    schedule_type = _schedule_type(section)
    values = _validate_entry(
        exam_date, start_time, end_time, specialty, specialty_code,
        location, subject, examiner,
    )
    with connect_db() as db:
        db.execute(
            """
            INSERT INTO exam_rating_schedules
                (schedule_type, exam_date, specialty, specialty_code,
                 start_time, end_time, location, subject, examiner)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (schedule_type, *values),
        )
    return _redirect_to_section(section)


@router.post("/admin/schedules/{section}/{entry_id}/update")
def update_exam_or_rating(
    request: Request,
    section: str,
    entry_id: int,
    exam_date: Annotated[str, Form()],
    start_time: Annotated[str, Form()],
    end_time: Annotated[str, Form()],
    specialty: Annotated[str, Form()],
    specialty_code: Annotated[str, Form()],
    location: Annotated[str, Form()],
    subject: Annotated[str, Form()],
    examiner: Annotated[str, Form()],
):
    require_admin(request)
    schedule_type = _schedule_type(section)
    values = _validate_entry(
        exam_date, start_time, end_time, specialty, specialty_code,
        location, subject, examiner,
    )
    with connect_db() as db:
        result = db.execute(
            """
            UPDATE exam_rating_schedules
            SET exam_date = ?, specialty = ?, specialty_code = ?,
                start_time = ?, end_time = ?, location = ?, subject = ?, examiner = ?
            WHERE id = ? AND schedule_type = ?
            """,
            (*values, entry_id, schedule_type),
        )
        if result.rowcount == 0:
            raise HTTPException(status_code=404, detail="Сабти ҷадвал ёфт нашуд")
    return _redirect_to_section(section)


@router.post("/admin/schedules/{section}/{entry_id}/delete")
def delete_exam_or_rating(request: Request, section: str, entry_id: int):
    require_admin(request)
    schedule_type = _schedule_type(section)
    with connect_db() as db:
        result = db.execute(
            "DELETE FROM exam_rating_schedules WHERE id = ? AND schedule_type = ?",
            (entry_id, schedule_type),
        )
        if result.rowcount == 0:
            raise HTTPException(status_code=404, detail="Сабти ҷадвал ёфт нашуд")
    return _redirect_to_section(section)
