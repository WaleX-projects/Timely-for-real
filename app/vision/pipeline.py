from dataclasses import dataclass

import numpy as np

from app.vision.face_recognition.detector import (
    FaceDetector,
)
from app.vision.face_recognition.recognizer import (
    FaceRecognizer,
)
from app.vision.anti_spoofing.detector import (
    AntiSpoofDetector,
    AntiSpoofResult,
)


@dataclass
class VisionResult:
    success: bool
    message: str
    embedding: np.ndarray | None = None
    face_bbox: list[float] | None = None
    detection_confidence: float | None = None
    liveness: AntiSpoofResult | None = None


class VisionPipeline:
    def __init__(self):
        # Load models once when the application starts.
        self.face_detector = FaceDetector()
        self.face_recognizer = FaceRecognizer()
        self.anti_spoof_detector = AntiSpoofDetector()

    def process(self, image: np.ndarray) -> VisionResult:

        try:
            detection = self.face_detector.detect_one(image)

            liveness = self.anti_spoof_detector.predict(
                image=image,
                bbox=detection.bbox,
            )

            if not liveness.is_live:
                return VisionResult(
                    success=False,
                    message="Liveness verification failed",
                    face_bbox=detection.bbox.tolist(),
                    detection_confidence=detection.confidence,
                    liveness=liveness,
                )

            embedding = self.face_recognizer.extract_embedding(
                detection
            )

            return VisionResult(
                success=True,
                message="Face passed vision checks",
                embedding=embedding,
                face_bbox=detection.bbox.tolist(),
                detection_confidence=detection.confidence,
                liveness=liveness,
            )

        except ValueError as exc:
            return VisionResult(
                success=False,
                message=str(exc),
            )