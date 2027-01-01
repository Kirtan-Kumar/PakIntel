
import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.core.logging_config import setup_logging


# Initialize logging
setup_logging()

logger = logging.getLogger("pakintel")


# Initialize application
app = FastAPI(
    title=settings.APP_NAME,
    description="Intelligence and Cybersecurity Platform",
    version="0.1.0",
    debug=settings.APP_DEBUG,
)


# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def home():
    logger.info("Home endpoint accessed")

    return {
        "message": "Welcome to PakIntel",
        "status": "running",
    }


@app.get("/health")
def health_check():
    logger.info("Health check requested")

    return {
        "status": "healthy",
        "application": settings.APP_NAME,
    }
