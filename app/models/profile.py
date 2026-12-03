# app/models/profile.py

import uuid

from sqlalchemy import CheckConstraint, ForeignKey, String
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin


class Profile(Base, TimestampMixin):
    __tablename__ = "profiles"

    __table_args__ = (
        CheckConstraint(
            "role IN ('teacher', 'admin')",
            name="ck_profiles_role",
        ),
    )

    # Same UUID as the user's Supabase Auth account.
    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("auth.users.id", ondelete="CASCADE"),
        primary_key=True,
    )

    full_name: Mapped[str] = mapped_column(String(150), nullable=False)
    email: Mapped[str] = mapped_column(
        String(255),
        unique=True,
        nullable=False,
        index=True,
    )
    role: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        default="teacher",
    )

    course_assignments: Mapped[list["CourseTeacher"]] = relationship(
        back_populates="teacher",
        cascade="all, delete-orphan",
    )

    class_schedules: Mapped[list["ClassSchedule"]] = relationship(
        back_populates="teacher",
    )