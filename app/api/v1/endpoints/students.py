
import uuid

from fastapi import APIRouter, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from app.core.dependencies import CurrentAdmin, get_db
from app.models.student import Student
from app.schemas.student import (
    StudentCreate,
    StudentUpdate,
    StudentResponse,
)

from fastapi import Depends
from sqlalchemy.orm import Session
from typing import Annotated


router = APIRouter(
    prefix="/students",
    tags=["Students"],
)

DbSession = Annotated[Session, Depends(get_db)]


@router.post(
    "",
    response_model=StudentResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_student(
    payload: StudentCreate,
    db: DbSession,
    admin: CurrentAdmin,
):
    existing = db.scalar(
        select(Student).where(
            Student.matric_number == payload.matric_number
        )
    )

    if existing:
        raise HTTPException(
            status_code=409,
            detail="A student with this matric number already exists",
        )

    student = Student(**payload.model_dump())

    try:
        db.add(student)
        db.commit()
        db.refresh(student)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=400,
            detail="Could not create student. Check the supplied department and student data.",
        )

    return student


@router.get(
    "",
    response_model=list[StudentResponse],
)
def list_students(
    db: DbSession,
    admin: CurrentAdmin,
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=20, ge=1, le=100),
    search: str | None = None,
    student_status: str | None = Query(default=None, alias="status"),
):
    query = select(Student)

    if search:
        query = query.where(
            Student.full_name.ilike(f"%{search}%")
            | Student.matric_number.ilike(f"%{search}%")
        )

    if student_status:
        query = query.where(Student.status == student_status)

    query = (
        query
        .order_by(Student.full_name.asc())
        .offset((page - 1) * limit)
        .limit(limit)
    )

    return list(db.scalars(query).all())


@router.get(
    "/matric/{matric_number}",
    response_model=StudentResponse,
)
def get_student_by_matric(
    matric_number: str,
    db: DbSession,
    admin: CurrentAdmin,
):
    student = db.scalar(
        select(Student).where(
            Student.matric_number == matric_number
        )
    )

    if not student:
        raise HTTPException(
            status_code=404,
            detail="Student not found",
        )

    return student


@router.get(
    "/{student_id}",
    response_model=StudentResponse,
)
def get_student(
    student_id: uuid.UUID,
    db: DbSession,
    admin: CurrentAdmin,
):
    student = db.get(Student, student_id)

    if not student:
        raise HTTPException(
            status_code=404,
            detail="Student not found",
        )

    return student


@router.patch(
    "/{student_id}",
    response_model=StudentResponse,
)
def update_student(
    student_id: uuid.UUID,
    payload: StudentUpdate,
    db: DbSession,
    admin: CurrentAdmin,
):
    student = db.get(Student, student_id)

    if not student:
        raise HTTPException(
            status_code=404,
            detail="Student not found",
        )

    updates = payload.model_dump(exclude_unset=True)

    if "status" in updates and updates["status"] is None:
        raise HTTPException(
            status_code=422,
            detail="Status cannot be null",
        )

    if "level" in updates and updates["level"] is None:
        raise HTTPException(
            status_code=422,
            detail="Level cannot be null",
        )

    if "department_id" in updates and updates["department_id"] is None:
        raise HTTPException(
            status_code=422,
            detail="Department cannot be null",
        )

    for field, value in updates.items():
        setattr(student, field, value)

    try:
        db.commit()
        db.refresh(student)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=400,
            detail="Could not update student. Check the supplied data.",
        )

    return student


@router.patch(
    "/{student_id}/status",
    response_model=StudentResponse,
)
def update_student_status(
    student_id: uuid.UUID,
    payload: StudentUpdate,
    db: DbSession,
    admin: CurrentAdmin,
):
    if payload.status is None:
        raise HTTPException(
            status_code=422,
            detail="A valid status is required",
        )

    student = db.get(Student, student_id)

    if not student:
        raise HTTPException(
            status_code=404,
            detail="Student not found",
        )

    student.status = payload.status

    db.commit()
    db.refresh(student)

    return student
