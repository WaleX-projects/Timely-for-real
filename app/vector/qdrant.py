
import uuid

import numpy as np
from qdrant_client import QdrantClient, models

from app.core.config import settings


COLLECTION_NAME = "student_faces"
VECTOR_SIZE = settings.FACE_VECTOR_SIZE

client = QdrantClient(
    url=settings.QDRANT_URL,
    api_key=settings.QDRANT_API_KEY,
)


def create_student_faces_collection() -> None:
    """Create the global student face collection if it doesn't exist."""

    if not client.collection_exists(COLLECTION_NAME):
        client.create_collection(
            collection_name=COLLECTION_NAME,
            vectors_config=models.VectorParams(
                size=VECTOR_SIZE,
                distance=models.Distance.COSINE,
            ),
        )

    client.create_payload_index(
        collection_name=COLLECTION_NAME,
        field_name="student_id",
        field_schema=models.PayloadSchemaType.KEYWORD,
    )

    client.create_payload_index(
        collection_name=COLLECTION_NAME,
        field_name="template_status",
        field_schema=models.PayloadSchemaType.KEYWORD,
    )


def search_duplicate_face(
    embedding: np.ndarray,
    threshold: float,
    limit: int = 5,
):
    """Search active face templates for a possible duplicate identity."""

    vector = np.asarray(embedding, dtype=np.float32).flatten()

    if vector.size != VECTOR_SIZE:
        raise ValueError(
            f"Expected {VECTOR_SIZE} dimensions, received {vector.size}"
        )

    results = client.search(
        collection_name=COLLECTION_NAME,
        query_vector=vector.tolist(),
        query_filter=models.Filter(
            must=[
                models.FieldCondition(
                    key="template_status",
                    match=models.MatchValue(value="active"),
                )
            ]
        ),
        limit=limit,
        with_payload=True,
        score_threshold=threshold,
    )

    return results


def save_face_embedding(
    point_id: uuid.UUID,
    student_id: uuid.UUID,
    embedding: np.ndarray,
    model_version: str,
) -> None:
    """Save a face embedding and its identifying metadata."""

    vector = np.asarray(embedding, dtype=np.float32).flatten()

    if vector.size != VECTOR_SIZE:
        raise ValueError(
            f"Expected {VECTOR_SIZE} dimensions, received {vector.size}"
        )

    client.upsert(
        collection_name=COLLECTION_NAME,
        points=[
            models.PointStruct(
                id=str(point_id),
                vector=vector.tolist(),
                payload={
                    "student_id": str(student_id),
                    "model_version": model_version,
                    "template_status": "active",
                },
            )
        ],
        wait=True,
    )


def delete_face_embedding(point_id: uuid.UUID) -> None:
    """Delete a face vector by its Qdrant point ID."""

    client.delete(
        collection_name=COLLECTION_NAME,
        points_selector=models.PointIdsList(
            points=[str(point_id)]
        ),
        wait=True,
    )


def revoke_face_embedding(point_id: uuid.UUID) -> None:
    """Mark a vector as revoked without immediately deleting it."""

    client.set_payload(
        collection_name=COLLECTION_NAME,
        payload={"template_status": "revoked"},
        points=[str(point_id)],
        wait=True,
    )
