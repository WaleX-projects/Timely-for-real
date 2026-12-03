# app/models/classroom.py

from sqlalchemy import Float, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, UUIDMixin, TimestampMixin


class Classroom(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "classrooms"

    name: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    building: Mapped[str | None] = mapped_column(
        String(150),
        nullable=True,
    )

    latitude: Mapped[float] = mapped_column(
        Float,
        nullable=False,
    )

    longitude: Mapped[float] = mapped_column(
        Float,
        nullable=False,
    )

    radius_meters: Mapped[float] = mapped_column(
        Float,
        nullable=False,
        default=50.0,
    )

    schedules: Mapped[list["ClassSchedule"]] = relationship(
        back_populates="classroom",
    )