
from typing import Literal
import uuid

from pydantic import BaseModel, Field


class StudentRegistrationCheck(BaseModel):
    matric_number: str = Field(min_length=3, max_length=50)
    full_name: str = Field(min_length=2, max_length=150)


class StudentRegistrationCheckResponse(BaseModel):
    eligible: bool
    registration_status: Literal[
        "eligible",
        "already_registered",
        "not_eligible",
    ]
    message: str


class StudentEnrollmentResponse(BaseModel):
    success: bool
    student_id: uuid.UUID
    template_id: uuid.UUID
    message: str
