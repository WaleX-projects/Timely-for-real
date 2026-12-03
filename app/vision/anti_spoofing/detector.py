from dataclasses import dataclass

from pathlib import Path

import numpy as np
import onnxruntime as ort

from app.vision.config import vision_config
from app.vision.anti_spoofing.preprocessing import (
    crop_face,
    preprocess_face,
)


@dataclass
class AntiSpoofResult:
    is_live: bool
    score: float
    print_attack_score: float
    replay_attack_score: float
    predicted_class: str


class AntiSpoofDetector:
    CLASSES = ("live", "print-attack", "replay-attack")

    def __init__(self, model_path: Path | None = None):
        self.model_path = Path(
            model_path or vision_config.anti_spoof_model_path
        )

        if not self.model_path.exists():
            raise FileNotFoundError(
                f"Anti-spoofing model not found: {self.model_path}"
            )

        self.session = ort.InferenceSession(
            str(self.model_path),
            providers=list(vision_config.providers),
        )

        self.input_name = self.session.get_inputs()[0].name
        self.output_name = self.session.get_outputs()[0].name

    @staticmethod
    def _softmax(logits: np.ndarray) -> np.ndarray:
        logits = logits.astype(np.float32)
        logits = logits - np.max(logits, axis=1, keepdims=True)

        exp_values = np.exp(logits)

        return exp_values / np.sum(
            exp_values,
            axis=1,
            keepdims=True,
        )

    def predict(
        self,
        image: np.ndarray,
        bbox: np.ndarray,
    ) -> AntiSpoofResult:

        face_crop = crop_face(image, bbox)
        tensor = preprocess_face(face_crop)

        outputs = self.session.run(
            [self.output_name],
            {self.input_name: tensor},
        )

        probabilities = self._softmax(outputs[0])

        if probabilities.shape != (1, 3):
            raise ValueError(
                f"Unexpected anti-spoof output shape: {probabilities.shape}"
            )

        probabilities = probabilities[0]

        live_score = float(probabilities[0])
        print_score = float(probabilities[1])
        replay_score = float(probabilities[2])

        predicted_index = int(np.argmax(probabilities))

        is_live = (
            predicted_index == 0
            and live_score >= vision_config.liveness_threshold
        )

        return AntiSpoofResult(
            is_live=is_live,
            score=live_score,
            print_attack_score=print_score,
            replay_attack_score=replay_score,
            predicted_class=self.CLASSES[predicted_index],
        )