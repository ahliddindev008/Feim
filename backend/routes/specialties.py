from fastapi import APIRouter, HTTPException, Request

from ..faculty_data import DEPARTMENTS
from ..services import find_department, render


router = APIRouter()


@router.get("/specialties")
def specialties(request: Request):
    return render(request, "departments.html", departments=DEPARTMENTS, page_title="Рӯйхати ихтисосҳо")


@router.get("/departments")
def departments(request: Request):
    return render(request, "departments.html", departments=DEPARTMENTS, page_title="Рӯйхати кафедраҳо")


@router.get("/api/specialties")
def specialties_api():
    return {"departments": DEPARTMENTS}


@router.get("/specialties/{department_slug}")
def department_specialties(request: Request, department_slug: str):
    return render(request, "specialties.html", department=find_department(department_slug))


@router.get("/specialty/{specialty_slug}")
def specialty_detail(request: Request, specialty_slug: str):
    match = next(
        (
            (department, specialty)
            for department in DEPARTMENTS
            for specialty in department["specialties"]
            if specialty["slug"] == specialty_slug
        ),
        None,
    )
    if match is None:
        raise HTTPException(status_code=404, detail="Ихтисос ёфт нашуд")
    department, specialty = match
    return render(request, "specialty.html", department=department, specialty=specialty)
