# app/models/course_teacher.py

import uuid

from sqlalchemy import ForeignKey, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, UUIDMixin, TimestampMixin


class CourseTeacher(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "course_teachers"

    __table_args__ = (
        UniqueConstraint(
            "course_id",
            "teacher_id",
            name="uq_course_teacher",
        ),
    )

    course_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("courses.id", ondelete="CASCADE"),
        nullable=False,
    )

    teacher_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("profiles.id", ondelete="CASCADE"),
        nullable=False,
    )

    course: Mapped["Course"] = relationship(
        back_populates="teachers",
    )

    teacher: Mapped["Profile"] = relationship(
        back_populates="course_assignments",
    )