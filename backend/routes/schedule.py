from fastapi import APIRouter, HTTPException, Request

from ..config import DAYS, WEEK_LABELS
from ..database import connect_db
from ..faculty_data import DEPARTMENTS
from ..services import find_department, get_schedule_specialty, render


router = APIRouter()


@router.get("/api/schedule")
def schedule_api():
    with connect_db() as db:
        counts = {
            row["department_slug"]: row["specialty_count"]
            for row in db.execute(
                """
                SELECT department_slug, COUNT(*) AS specialty_count
                FROM schedule_specialties
                GROUP BY department_slug
                """
            ).fetchall()
        }
        specialties = db.execute(
            "SELECT * FROM schedule_specialties ORDER BY department_slug, name"
        ).fetchall()
    departments = [
        {
            **department,
            "specialty_count": counts.get(department["slug"], 0),
        }
        for department in DEPARTMENTS
    ]
    return {"departments": departments, "specialties": specialties}


@router.get("/schedule")
def schedule_departments(request: Request):
    with connect_db() as db:
        counts = {
            row["department_slug"]: row["specialty_count"]
            for row in db.execute(
                """
                SELECT department_slug, COUNT(*) AS specialty_count
                FROM schedule_specialties
                GROUP BY department_slug
                """
            ).fetchall()
        }
    departments = [
        {**department, "specialty_count": counts.get(department["slug"], 0)}
        for department in DEPARTMENTS
    ]
    return render(request, "departments.html", departments=departments, page_title="Ҷадвали дарсҳо", schedule_mode=True)


@router.get("/schedule/{department_slug}")
def schedule_specialties(request: Request, department_slug: str):
    department = find_department(department_slug)
    with connect_db() as db:
        specialties = db.execute(
            """
            SELECT specialty_slug AS slug, name, study_language
            FROM schedule_specialties
            WHERE department_slug = ?
            ORDER BY name
            """,
            (department_slug,),
        ).fetchall()
    department = {**department, "specialties": specialties}
    return render(request, "specialties.html", department=department, schedule_mode=True)


@router.get("/schedule/{department_slug}/{specialty_slug}")
def schedule_groups(request: Request, department_slug: str, specialty_slug: str):
    department = find_department(department_slug)
    specialty = get_schedule_specialty(department_slug, specialty_slug)
    groups = ["all"] if specialty["group_mode"] == "single" else ["А", "Б"]
    return render(
        request,
        "specialty.html",
        department=department,
        specialty=specialty,
        groups=groups,
        schedule_mode=True,
    )


@router.get("/schedule/{department_slug}/{specialty_slug}/{group_name}")
def schedule_weeks(request: Request, department_slug: str, specialty_slug: str, group_name: str):
    department = find_department(department_slug)
    specialty = get_schedule_specialty(department_slug, specialty_slug)
    groups = {"all"} if specialty["group_mode"] == "single" else {"А", "Б"}
    if group_name not in groups:
        raise HTTPException(status_code=404, detail="Гурӯҳ ёфт нашуд")
    group_label = "Як гурӯҳ" if group_name == "all" else f"Гурӯҳи {group_name}"
    return render(
        request,
        "weeks.html",
        department=department,
        specialty=specialty,
        group_name=group_name,
        group_label=group_label,
        weeks=WEEK_LABELS,
    )


@router.get("/schedule/{department_slug}/{specialty_slug}/{group_name}/{week_type}")
def schedule_detail(request: Request, department_slug: str, specialty_slug: str, group_name: str, week_type: str):
    department = find_department(department_slug)
    specialty = get_schedule_specialty(department_slug, specialty_slug)
    groups = {"all"} if specialty["group_mode"] == "single" else {"А", "Б"}
    if group_name not in groups or week_type not in WEEK_LABELS:
        raise HTTPException(status_code=404, detail="Ҷадвал ёфт нашуд")
    with connect_db() as db:
        rows = db.execute(
            """
            SELECT * FROM schedule
            WHERE department_slug = ? AND specialty_slug = ?
              AND group_name = ? AND week_type = ?
            ORDER BY CASE day
                WHEN 'Душанбе' THEN 1 WHEN 'Сешанбе' THEN 2
                WHEN 'Чоршанбе' THEN 3 WHEN 'Панҷшанбе' THEN 4
                WHEN 'Ҷумъа' THEN 5 WHEN 'Шанбе' THEN 6 ELSE 7 END,
                start_time
            """,
            (department_slug, specialty_slug, group_name, week_type),
        ).fetchall()
    return render(
        request,
        "schedule_detail.html",
        department=department,
        specialty=specialty,
        group_name=group_name,
        group_label="Як гурӯҳ" if group_name == "all" else f"Гурӯҳи {group_name}",
        week_type=week_type,
        week_title=WEEK_LABELS[week_type],
        days=DAYS,
        rows=rows,
    )
