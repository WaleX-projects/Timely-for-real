import uuid
from collections.abc import Generator
from typing import Annotated

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jwt.exceptions import InvalidTokenError
from sqlalchemy.orm import Session

from app.core.security import verify_supabase_token
from app.db.session import SessionLocal
from app.models.profile import Profile


bearer_scheme = HTTPBearer(auto_error=False)


def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()


def get_current_staff(
    credentials: Annotated[
        HTTPAuthorizationCredentials | None,
        Depends(bearer_scheme),
    ],
    db: Annotated[Session, Depends(get_db)],
) -> Profile:

    unauthorized = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Authentication required",
        headers={"WWW-Authenticate": "Bearer"},
    )

    if credentials is None:
        raise unauthorized

    try:
        claims = verify_supabase_token(credentials.credentials)
        user_id = uuid.UUID(claims["sub"])
    except (InvalidTokenError, ValueError, KeyError):
        raise unauthorized

    profile = (
        db.query(Profile)
        .filter(Profile.id == user_id)
        .first()
    )

    if profile is None or profile.role not in {"teacher", "admin"}:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Staff access only",
        )

    return profile


def require_roles(*allowed_roles: str):
    def role_checker(
        staff: Annotated[Profile, Depends(get_current_staff)],
    ) -> Profile:

        if staff.role not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You do not have permission to perform this action",
            )

        return staff

    return role_checker


CurrentStaff = Annotated[Profile, Depends(get_current_staff)]
CurrentAdmin = Annotated[
    Profile,
    Depends(require_roles("admin")),
]
CurrentTeacher = Annotated[
    Profile,
    Depends(require_roles("teacher")),
]