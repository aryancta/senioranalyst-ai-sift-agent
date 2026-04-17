"""Logs router."""
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlmodel import Session, select
from app.database import get_session
from app.models import LogEntry
from app.schemas.log_entry import LogEntryResponse, LogListResponse

router = APIRouter(prefix="/api/cases/{case_id}/logs", tags=["logs"])

@router.get("", response_model=LogListResponse)
async def list_logs(
    case_id: str,
    level: Optional[str] = Query(None),
    limit: int = Query(100, le=1000),
    session: Session = Depends(get_session)
):
    """List logs for a case."""
    query = select(LogEntry).where(LogEntry.case_id == case_id)
    
    if level:
        query = query.where(LogEntry.level == level)
    
    query = query.order_by(LogEntry.timestamp.desc()).limit(limit)
    logs = session.exec(query).all()
    
    log_responses = [
        LogEntryResponse(
            id=log.id,
            case_id=log.case_id,
            timestamp=log.timestamp,
            level=log.level.value,
            message=log.message,
            context=log.context_json
        )
        for log in logs
    ]
    
    return LogListResponse(logs=log_responses)