# app/models/class_schedule.py

import uuid
from datetime import datetime

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    String,
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, UUIDMixin, TimestampMixin


class ClassSchedule(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "class_schedules"

    __table_args__ = (
        CheckConstraint(
            "ends_at > starts_at",
            name="ck_class_schedule_valid_time",
        ),
    )

    course_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("courses.id", ondelete="CASCADE"),
        nullable=False,
    )

    teacher_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("profiles.id", ondelete="RESTRICT"),
        nullable=False,
    )

    classroom_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("classrooms.id", ondelete="RESTRICT"),
        nullable=False,
    )

    starts_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
    )

    ends_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
    )

    status: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        default="scheduled",
    )

    course: Mapped["Course"] = relationship(
        back_populates="schedules",
    )

    teacher: Mapped["Profile"] = relationship(
        back_populates="class_schedules",
    )

    classroom: Mapped["Classroom"] = relationship(
        back_populates="schedules",
    )

    attendance_sessions: Mapped[list["AttendanceSession"]] = relationship(
        back_populates="schedule",
        cascade="all, delete-orphan",
    )