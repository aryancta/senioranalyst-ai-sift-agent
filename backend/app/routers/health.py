"""Health check router."""
import time
from fastapi import APIRouter
from pydantic import BaseModel

router = APIRouter(prefix="/api", tags=["health"])

start_time = time.time()

class HealthResponse(BaseModel):
    status: str
    version: str
    uptime_seconds: int

@router.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint."""
    return HealthResponse(
        status="ok",
        version="1.0.0",
        uptime_seconds=int(time.time() - start_time)
    )