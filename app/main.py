
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1.router import api_router
from app.core.config import settings
from app.vector.qdrant import create_student_faces_collection
from app.vision.pipeline import VisionPipeline


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Initialize Qdrant collection.
    create_student_faces_collection()

    # Load biometric models once at startup.
    app.state.vision_pipeline = VisionPipeline()

    yield

    # Release application reference during shutdown.
    app.state.vision_pipeline = None


app = FastAPI(
    title=settings.APP_NAME,
    version="1.0.0",
    lifespan=lifespan,
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


app.include_router(
    api_router,
    prefix=settings.API_V1_PREFIX,
)


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": "timely-api",
    }
