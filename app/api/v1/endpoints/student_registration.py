
import logging
import uuid

import cv2
import numpy as np

from fastapi import (
    APIRouter,
    Depends,
    File,
    Form,
    HTTPException,
    Request,
    UploadFile,
    status,
)
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.dependencies import get_db
from app.models.student import Student
from app.models.student_face import StudentFace

from app.schemas.student_registration import (
    StudentRegistrationCheck,
    StudentRegistrationCheckResponse,
    StudentEnrollmentResponse,
)

from app.vector.qdrant import (
    search_duplicate_face,
    save_face_embedding,
    delete_face_embedding,
)

from app.vision.config import vision_config


logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/student-registration",
    tags=["Student Registration"],
)

MAX_IMAGE_SIZE = 5 * 1024 * 1024


def normalize_name(name: str) -> str:
    return " ".join(name.split()).casefold()


@router.post(
    "/check",
    response_model=StudentRegistrationCheckResponse,
)
def check_student_registration(
    payload: StudentRegistrationCheck,
    db: Session = Depends(get_db),
):
    student = db.scalar(
        select(Student).where(
            Student.matric_number == payload.matric_number.strip()
        )
    )

    if (
        student is None
        or normalize_name(student.full_name)
        != normalize_name(payload.full_name)
        or student.status != "active"
    ):
        return StudentRegistrationCheckResponse(
            eligible=False,
            registration_status="not_eligible",
            message="The supplied student details could not be verified.",
        )

    active_face = db.scalar(
        select(StudentFace.id).where(
            StudentFace.student_id == student.id,
            StudentFace.revoked_at.is_(None),
        ).limit(1)
    )

    if active_face:
        return StudentRegistrationCheckResponse(
            eligible=False,
            registration_status="already_registered",
            message="This student already has an active face registration.",
        )

    return StudentRegistrationCheckResponse(
        eligible=True,
        registration_status="eligible",
        message="Student details verified.",
    )


@router.post(
    "/enroll",
    response_model=StudentEnrollmentResponse,
    status_code=status.HTTP_201_CREATED,
)
def enroll_student(
    request: Request,
    matric_number: str = Form(..., min_length=3, max_length=50),
    full_name: str = Form(..., min_length=2, max_length=150),
    image: UploadFile = File(...),
    db: Session = Depends(get_db),
):
    # 1. Validate the uploaded file.

    allowed_types = {
        "image/jpeg",
        "image/png",
        "image/webp",
    }

    if image.content_type not in allowed_types:
        raise HTTPException(
            status_code=415,
            detail="Upload a JPEG, PNG or WEBP image.",
        )

    image_bytes = image.file.read(MAX_IMAGE_SIZE + 1)

    if not image_bytes:
        raise HTTPException(
            status_code=400,
            detail="The uploaded image is empty.",
        )

    if len(image_bytes) > MAX_IMAGE_SIZE:
        raise HTTPException(
            status_code=413,
            detail="Image must not exceed 5 MB.",
        )

    # 2. Verify the student against the university registry.

    student = db.scalar(
        select(Student).where(
            Student.matric_number == matric_number.strip()
        )
    )

    if (
        student is None
        or normalize_name(student.full_name)
        != normalize_name(full_name)
        or student.status != "active"
    ):
        raise HTTPException(
            status_code=403,
            detail="Student details could not be verified.",
        )

    # 3. Check whether the student already has an active template.

    existing_face = db.scalar(
        select(StudentFace.id).where(
            StudentFace.student_id == student.id,
            StudentFace.revoked_at.is_(None),
        ).limit(1)
    )

    if existing_face:
        raise HTTPException(
            status_code=409,
            detail="This student already has an active face registration.",
        )

    # 4. Decode the image.

    encoded_image = np.frombuffer(
        image_bytes,
        dtype=np.uint8,
    )

    decoded_image = cv2.imdecode(
        encoded_image,
        cv2.IMREAD_COLOR,
    )

    if decoded_image is None:
        raise HTTPException(
            status_code=400,
            detail="The uploaded file is not a valid image.",
        )

    # 5. Run face detection, anti-spoofing and embedding extraction.

    vision_pipeline = getattr(
        request.app.state,
        "vision_pipeline",
        None,
    )

    if vision_pipeline is None:
        raise HTTPException(
            status_code=503,
            detail="The biometric service is not available.",
        )

    vision_result = vision_pipeline.process(decoded_image)

    if not vision_result.success or vision_result.embedding is None:
        raise HTTPException(
            status_code=422,
            detail=vision_result.message,
        )

    embedding = np.asarray(
        vision_result.embedding,
        dtype=np.float32,
    ).flatten()

    if (
        embedding.size != vision_config.embedding_dimension
        or not np.all(np.isfinite(embedding))
    ):
        raise HTTPException(
            status_code=500,
            detail="The biometric model returned an invalid embedding.",
        )

    # 6. Search Qdrant for a possible duplicate identity.

    try:
        duplicate_faces = search_duplicate_face(
            embedding=embedding,
            threshold=vision_config.recognition_threshold,
        )
    except Exception:
        logger.exception("Qdrant duplicate search failed")
        raise HTTPException(
            status_code=503,
            detail="Biometric identity search is temporarily unavailable.",
        )

    if duplicate_faces:
        raise HTTPException(
            status_code=409,
            detail="This face may already be registered. Please contact the administrator.",
        )

    # 7. Save the vector to Qdrant.

    point_id = uuid.uuid4()

    try:
        save_face_embedding(
            point_id=point_id,
            student_id=student.id,
            embedding=embedding,
            model_version=vision_config.face_model_name,
        )
    except Exception:
        logger.exception("Failed to save face embedding in Qdrant")
        raise HTTPException(
            status_code=503,
            detail="Could not save the biometric template.",
        )

    # 8. Save the Qdrant reference in PostgreSQL.

    face_record = StudentFace(
        student_id=student.id,
        vector_point_id=str(point_id),
        model_version=vision_config.face_model_name,
    )

    try:
        db.add(face_record)
        db.commit()
        db.refresh(face_record)

    except Exception:
        db.rollback()

        # Compensate for the Qdrant insertion if SQL fails.
        try:
            delete_face_embedding(point_id)
        except Exception:
            logger.exception(
                "CRITICAL: Failed to compensate for Qdrant insertion. "
                "Point ID: %s",
                point_id,
            )

        raise HTTPException(
            status_code=500,
            detail="Biometric registration could not be completed.",
        )

    return StudentEnrollmentResponse(
        success=True,
        student_id=student.id,
        template_id=face_record.id,
        message="Biometric registration completed successfully.",
    )
