
import uuid
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


StudentStatus = Literal[
    "active",
    "inactive",
    "suspended",
    "graduated",
]


class StudentCreate(BaseModel):
    matric_number: str = Field(min_length=3, max_length=50)
    full_name: str = Field(min_length=2, max_length=150)
    department_id: uuid.UUID
    level: str = Field(min_length=1, max_length=20)
    status: StudentStatus = "active"


class StudentUpdate(BaseModel):
    full_name: str | None = Field(default=None, min_length=2, max_length=150)
    department_id: uuid.UUID | None = None
    level: str | None = Field(default=None, min_length=1, max_length=20)
    status: StudentStatus | None = None


class StudentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    matric_number: str
    full_name: str
    department_id: uuid.UUID
    level: str
    status: str
