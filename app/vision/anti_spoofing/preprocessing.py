import cv2
import numpy as np

from app.vision.config import vision_config


def crop_face(
    image: np.ndarray,
    bbox: np.ndarray,
    scale: float | None = None,
) -> np.ndarray:

    if image is None or image.size == 0:
        raise ValueError("Input image is empty")

    height, width = image.shape[:2]

    x1, y1, x2, y2 = map(float, bbox)

    face_width = x2 - x1
    face_height = y2 - y1

    if face_width <= 0 or face_height <= 0:
        raise ValueError("Invalid face bounding box")

    scale = scale or vision_config.anti_spoof_crop_scale

    center_x = (x1 + x2) / 2
    center_y = (y1 + y2) / 2

    crop_size = max(face_width, face_height) * scale

    half_size = crop_size / 2

    left = max(0, int(center_x - half_size))
    top = max(0, int(center_y - half_size))
    right = min(width, int(center_x + half_size))
    bottom = min(height, int(center_y + half_size))

    if right <= left or bottom <= top:
        raise ValueError("Face crop is outside image boundaries")

    crop = image[top:bottom, left:right]

    if crop.size == 0:
        raise ValueError("Failed to crop face")

    return crop


def preprocess_face(crop: np.ndarray) -> np.ndarray:
    if crop is None or crop.size == 0:
        raise ValueError("Face crop is empty")

    target_size = vision_config.anti_spoof_input_size

    resized = cv2.resize(
        crop,
        target_size,
        interpolation=cv2.INTER_LINEAR,
    )

    # Model expects BGR, float32, values between 0 and 1.
    normalized = resized.astype(np.float32) / 255.0

    # HWC -> CHW -> NCHW
    tensor = np.transpose(normalized, (2, 0, 1))
    tensor = np.expand_dims(tensor, axis=0)

    return np.ascontiguousarray(tensor, dtype=np.float32)