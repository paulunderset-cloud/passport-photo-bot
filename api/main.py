"""FastAPI application for Passport Photo Bot."""
import logging
import os
from contextlib import asynccontextmanager
from datetime import datetime
from typing import Dict, Optional

from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from config.settings import get_settings
from core.storage import Storage
from core.analytics import Analytics
from core.limits import LimitManager

logger = logging.getLogger(__name__)

# Global instances
storage: Optional[Storage] = None
analytics: Optional[Analytics] = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager."""
    global storage, analytics
    
    settings = get_settings()
    storage = Storage(base_dir=settings.storage_dir)
    analytics = Analytics(storage)
    
    logger.info("Passport Photo Bot API started")
    yield
    
    logger.info("Passport Photo Bot API shutting down")


app = FastAPI(
    title="Passport Photo Bot API",
    description="Backend API for Telegram passport photo bots",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
async def health_check() -> Dict:
    """Health check endpoint.
    
    Returns:
        Status object with API and storage health.
    """
    global storage
    
    healthy = storage is not None
    
    return {
        "status": "healthy" if healthy else "unhealthy",
        "timestamp": datetime.utcnow().isoformat(),
        "version": "1.0.0",
    }


@app.get("/stats")
async def get_stats(period_hours: Optional[int] = None) -> Dict:
    """Get analytics statistics.
    
    Args:
        period_hours: Filter by last N hours.
        
    Returns:
        Statistics dictionary.
    """
    global analytics
    
    if analytics is None:
        raise HTTPException(status_code=503, detail="Analytics not initialized")
    
    return analytics.get_stats(period_hours)


@app.post("/cleanup")
async def cleanup_files() -> Dict:
    """Trigger cleanup of old files.
    
    Returns:
        Cleanup result with deleted count.
    """
    global storage
    
    if storage is None:
        raise HTTPException(status_code=503, detail="Storage not initialized")
    
    settings = get_settings()
    deleted = storage.delete_old_files(settings.max_file_age_hours)
    
    return {
        "deleted_files": deleted,
        "max_age_hours": settings.max_file_age_hours,
        "timestamp": datetime.utcnow().isoformat(),
    }


@app.get("/")
async def root() -> Dict:
    """Root endpoint."""
    return {
        "name": "Passport Photo Bot API",
        "version": "1.0.0",
        "docs": "/docs",
    }
