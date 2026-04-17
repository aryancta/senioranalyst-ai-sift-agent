"""Cases router for case management."""
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlmodel import Session, select
from app.database import get_session
from app.models import Case, InvestigationPhase, Finding, Report
from app.schemas.case import (
    CaseCreateRequest, 
    CaseResponse, 
    CaseListResponse,
    CaseListItemResponse,
    PhaseResponse,
    CaseStatsResponse
)
from app.services.case_service import CaseService
from app.utils.ids import generate_uuid

router = APIRouter(prefix="/api/cases", tags=["cases"])

@router.get("", response_model=CaseListResponse)
async def list_cases(
    status: Optional[str] = Query(None),
    search: Optional[str] = Query(None),
    limit: int = Query(50, le=100),
    offset: int = Query(0),
    session: Session = Depends(get_session)
):
    """List all cases with filtering."""
    query = select(Case)
    
    if status:
        query = query.where(Case.status == status)
    if search:
        query = query.where(Case.name.contains(search))
    
    query = query.offset(offset).limit(limit).order_by(Case.created_at.desc())
    cases = session.exec(query).all()
    
    # Get additional stats for each case
    case_items = []
    for case in cases:
        findings_count = len(case.findings)
        has_report = case.report is not None
        
        case_items.append(CaseListItemResponse(
            id=case.id,
            name=case.name,
            mode=case.mode.value,
            status=case.status.value,
            created_at=case.created_at,
            updated_at=case.updated_at,
            findings_count=findings_count,
            has_report=has_report
        ))
    
    return CaseListResponse(cases=case_items)

@router.post("", response_model=CaseResponse)
async def create_case(
    request: CaseCreateRequest,
    session: Session = Depends(get_session)
):
    """Create a new case and optionally start investigation."""
    case_service = CaseService(session)
    case = await case_service.create_case(request)
    
    if request.auto_start:
        await case_service.start_investigation(case.id)
    
    return await _build_case_response(case, session)

@router.get("/{case_id}", response_model=CaseResponse)
async def get_case(
    case_id: str,
    session: Session = Depends(get_session)
):
    """Get detailed case information."""
    case = session.get(Case, case_id)
    if not case:
        raise HTTPException(status_code=404, detail="Case not found")
    
    return await _build_case_response(case, session)

@router.post("/{case_id}/start")
async def start_case(
    case_id: str,
    session: Session = Depends(get_session)
):
    """Start the autonomous investigation for a case."""
    case = session.get(Case, case_id)
    if not case:
        raise HTTPException(status_code=404, detail="Case not found")
    
    case_service = CaseService(session)
    await case_service.start_investigation(case_id)
    
    return {"id": case_id, "status": "running"}

async def _build_case_response(case: Case, session: Session) -> CaseResponse:
    """Build complete case response with phases and stats."""
    # Get phases
    phases_query = select(InvestigationPhase).where(InvestigationPhase.case_id == case.id)
    phases = session.exec(phases_query).all()
    
    phase_responses = [
        PhaseResponse(
            name=phase.name.value,
            status=phase.status.value,
            started_at=phase.started_at,
            completed_at=phase.completed_at
        )
        for phase in phases
    ]
    
    # Calculate stats
    findings_query = select(Finding).where(Finding.case_id == case.id)
    findings = session.exec(findings_query).all()
    
    findings_confirmed = sum(1 for f in findings if f.status.value == "confirmed")
    findings_inferred = sum(1 for f in findings if f.status.value == "inferred")
    
    self_checks_count = len(case.self_checks)
    
    stats = CaseStatsResponse(
        findings_total=len(findings),
        findings_confirmed=findings_confirmed,
        findings_inferred=findings_inferred,
        self_checks=self_checks_count
    )
    
    # Build time range
    time_range = None
    if case.time_start or case.time_end:
        time_range = {
            "start": case.time_start.isoformat() if case.time_start else None,
            "end": case.time_end.isoformat() if case.time_end else None
        }
    
    return CaseResponse(
        id=case.id,
        name=case.name,
        mode=case.mode.value,
        status=case.status.value,
        created_at=case.created_at,
        updated_at=case.updated_at,
        host_role=case.host_role.value,
        time_range=time_range,
        current_phase=case.current_phase.value,
        phases=phase_responses,
        stats=stats
    )