"""Findings router."""
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlmodel import Session, select
from app.database import get_session
from app.models import Finding
from app.schemas.finding import FindingResponse, FindingListResponse

router = APIRouter(prefix="/api/cases/{case_id}/findings", tags=["findings"])

@router.get("", response_model=FindingListResponse)
async def list_findings(
    case_id: str,
    status: Optional[str] = Query(None),
    min_confidence: Optional[float] = Query(None, ge=0.0, le=1.0),
    category: Optional[str] = Query(None),
    session: Session = Depends(get_session)
):
    """List findings for a case."""
    query = select(Finding).where(Finding.case_id == case_id)
    
    if status:
        query = query.where(Finding.status == status)
    if min_confidence is not None:
        query = query.where(Finding.confidence >= min_confidence)
    if category:
        query = query.where(Finding.category == category)
    
    query = query.order_by(Finding.confidence.desc(), Finding.created_at.desc())
    findings = session.exec(query).all()
    
    finding_responses = [
        FindingResponse(
            id=finding.id,
            case_id=finding.case_id,
            title=finding.title,
            description=finding.description,
            status=finding.status.value,
            confidence=finding.confidence,
            category=finding.category.value,
            created_at=finding.created_at,
            updated_at=finding.updated_at,
            evidence_ids=finding.evidence_ids_json,
            tool_run_ids=finding.tool_run_ids_json
        )
        for finding in findings
    ]
    
    return FindingListResponse(findings=finding_responses)