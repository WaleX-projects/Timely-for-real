import numpy as np


def normalize_embedding(embedding: np.ndarray) -> np.ndarray:
    vector = np.asarray(embedding, dtype=np.float32)

    if vector.ndim != 1:
        raise ValueError("Embedding must be one-dimensional")

    norm = np.linalg.norm(vector)

    if norm == 0:
        raise ValueError("Cannot normalize zero-length embedding")

    return vector / norm


def cosine_similarity(
    first: np.ndarray,
    second: np.ndarray,
) -> float:

    first = normalize_embedding(first)
    second = normalize_embedding(second)

    if first.shape != second.shape:
        raise ValueError("Embedding dimensions do not match")

    return float(np.dot(first, second))


def is_match(
    first: np.ndarray,
    second: np.ndarray,
    threshold: float = 0.45,
) -> bool:

    return cosine_similarity(first, second) >= threshold