# app/models/__init__.py

from app.models.base import Base

from app.models.profile import Profile
from app.models.department import Department
from app.models.student import Student
from app.models.course import Course
from app.models.course_teacher import CourseTeacher
from app.models.enrollment import Enrollment
from app.models.classroom import Classroom
from app.models.class_schedule import ClassSchedule
from app.models.attendance_session import AttendanceSession
from app.models.attendance_record import AttendanceRecord
from app.models.student_face import StudentFace

__all__ = [
    "Base",
    "Profile",
    "Department",
    "Student",
    "Course",
    "CourseTeacher",
    "Enrollment",
    "Classroom",
    "ClassSchedule",
    "AttendanceSession",
    "AttendanceRecord",
    "StudentFace",
]