from dataclasses import dataclass

import numpy as np
from insightface.app import FaceAnalysis

from app.vision.config import vision_config


@dataclass
class FaceDetection:
    bbox: np.ndarray
    confidence: float
    raw_face: object


class FaceDetector:
    def __init__(self):
        self.model = FaceAnalysis(
            name=vision_config.face_model_name,
            providers=list(vision_config.providers),
            allowed_modules=["detection", "recognition"],
        )

        self.model.prepare(
            ctx_id=-1,
            det_size=vision_config.detection_size,
        )

    def detect_all(self, image: np.ndarray) -> list[FaceDetection]:
        if image is None or image.size == 0:
            raise ValueError("Input image is empty")

        faces = self.model.get(image)

        results = []

        for face in faces:
            bbox = np.asarray(face.bbox, dtype=np.float32)

            width = bbox[2] - bbox[0]
            height = bbox[3] - bbox[1]

            if (
                width < vision_config.minimum_face_size
                or height < vision_config.minimum_face_size
            ):
                continue

            results.append(
                FaceDetection(
                    bbox=bbox,
                    confidence=float(face.det_score),
                    raw_face=face,
                )
            )

        return results

    def detect_one(self, image: np.ndarray) -> FaceDetection:
        faces = self.detect_all(image)

        if len(faces) == 0:
            raise ValueError("No valid face detected")

        if len(faces) > 1:
            raise ValueError("Multiple faces detected")

        return faces[0]