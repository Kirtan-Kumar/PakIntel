from fastapi import APIRouter
from app.core.config import settings

router = APIRouter()


@router.get("/health", tags=["System"])
def health_check():
    return {
        "status": "healthy",
        "application": settings.APP_NAME,
        "version": "v1"
    }


@router.get("/", tags=["System"])
def home():
    return {
        "message": "Welcome to PakIntel API",
        "version": "v1"
    }
