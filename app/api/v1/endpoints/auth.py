from fastapi import APIRouter

from app.core.dependencies import CurrentStaff


router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.get("/me")
def get_current_profile(staff: CurrentStaff):
    return {
        "id": str(staff.id),
        "full_name": staff.full_name,
        "email": staff.email,
        "role": staff.role,
    }