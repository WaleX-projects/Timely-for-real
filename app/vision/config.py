from dataclasses import dataclass
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]


@dataclass(frozen=True)
class VisionConfig:
    # InsightFace
    face_model_name: str = "buffalo_l"
    detection_size: tuple[int, int] = (640, 640)
    minimum_face_size: int = 80

    # ArcFace
    embedding_dimension: int = 512
    recognition_threshold: float = 0.45

    # MiniFASNet ONNX
    anti_spoof_model_path: Path = (
        PROJECT_ROOT / "app" / "vision" / "weights" / "minifasnet_v2.onnx"
    )
    liveness_threshold: float = 0.90

    # Anti-spoof preprocessing
    anti_spoof_input_size: tuple[int, int] = (80, 80)
    anti_spoof_crop_scale: float = 2.7

    # Runtime
    providers: tuple[str, ...] = ("CPUExecutionProvider",)


vision_config = VisionConfig()