import numpy as np

from app.vision.config import vision_config
from app.vision.face_recognition.detector import FaceDetection


class FaceRecognizer:
    def extract_embedding(
        self,
        detection: FaceDetection,
    ) -> np.ndarray:

        embedding = getattr(
            detection.raw_face,
            "normed_embedding",
            None,
        )

        if embedding is None:
            raise ValueError("Face embedding was not generated")

        embedding = np.asarray(embedding, dtype=np.float32)

        if embedding.shape != (vision_config.embedding_dimension,):
            raise ValueError(
                f"Unexpected embedding shape: {embedding.shape}"
            )

        norm = np.linalg.norm(embedding)

        if norm == 0:
            raise ValueError("Invalid zero-length embedding")

        return embedding / norm